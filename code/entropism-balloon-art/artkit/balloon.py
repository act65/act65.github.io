"""Hot-air balloons.

The envelope is shaded analytically per pixel: a surface of revolution with
gores (vertical panels) that foreshorten towards the limb, patterned fabric,
and a lantern glow from the burner inside (bright at the mouth, fading to the
crown, tinted by the fabric it shines through). Basket, ropes, burner flame
and a slung bundle of logs are drawn on a Tile underneath.

    spr = balloon(120, Style(...), rng)          # one balloon, 120 px across
    fleet = Fleet(rng); spr = fleet.get(i, 14)   # cached variants for swarms
"""
import math
from dataclasses import dataclass, field
import numpy as np
from .core import Tile, Sprite, from_hi, lin, F32, smoothstep, fbm
from . import lumber
from .fire import fire_ramp

ENV_H = 1.2          # envelope height in diameters
MOUTH_R = 0.11
WARM = np.array([1.0, .56, .24], F32)       # colour of burner light

PALETTES = [
    [(196, 40, 32), (240, 190, 60)],                       # red / gold
    [(214, 96, 30), (246, 222, 170), (150, 30, 30)],       # orange / cream / maroon
    [(230, 170, 40), (200, 60, 30)],                       # amber / vermilion
    [(36, 110, 120), (240, 200, 120), (190, 60, 40)],      # teal / sand / brick
    [(120, 40, 110), (230, 120, 50), (245, 210, 120)],     # plum / orange / straw
    [(40, 70, 150), (220, 220, 200), (200, 50, 40)],       # blue / white / red
    [(60, 130, 70), (235, 200, 80)],                       # green / yellow
    [(235, 215, 170), (180, 80, 40)],                      # canvas / rust
    [(170, 30, 60), (250, 160, 60), (90, 30, 90)],         # crimson / peach / violet
    [(245, 200, 90), (245, 235, 200)],                     # yellow / ivory
    [(200, 80, 40), (60, 50, 90), (240, 190, 100)],        # rust / indigo / gold
]
CANVAS = [(206, 186, 148), (186, 160, 120), (160, 132, 98), (214, 200, 170),
          (170, 120, 84), (140, 100, 76), (196, 150, 100)]     # patched sailcloth
PATTERNS = ['gores', 'gores', 'bands', 'spiral', 'zigzag', 'checker', 'belt', 'diamonds']


@dataclass
class Style:
    palette: list = field(default_factory=lambda: PALETTES[0])
    pattern: str = 'gores'
    gores: int = 10            # visible gores across the front
    bands: int = 6
    glow: float = 1.0          # 0 burner off .. 1 full burn
    basket: bool = True
    payload: str = 'logs'      # 'logs' | 'none'
    twist: float = 2.0         # spiral pitch
    phase: float = 0.0
    wear: float = 0.0          # 0 clean .. 1 stained/patched

    @staticmethod
    def random(rng, glow=None, payload=None):
        return Style(palette=PALETTES[rng.integers(len(PALETTES))],
                     pattern=PATTERNS[rng.integers(len(PATTERNS))],
                     gores=int(rng.integers(7, 13)), bands=int(rng.integers(4, 9)),
                     glow=float(rng.choice([1, .9, .75, .5, .25, .04],
                                           p=[.3, .2, .15, .13, .1, .12])) if glow is None else glow,
                     payload=(rng.choice(['logs', 'none'], p=[.7, .3]) if payload is None else payload),
                     twist=float(rng.uniform(1.5, 4) * rng.choice([-1, 1])),
                     phase=float(rng.random()))


def profile(y):
    """Envelope radius (in diameters) at height y (0 crown .. ENV_H mouth)."""
    y = np.asarray(y, F32)
    y0 = 0.62
    r_top = np.sqrt(np.clip(.25 - (y - .5) ** 2, 0, None))
    r0, m0 = math.sqrt(.25 - (y0 - .5) ** 2), -(y0 - .5) / math.sqrt(.25 - (y0 - .5) ** 2)
    L = ENV_H - y0
    s = np.clip((y - y0) / L, 0, 1)
    m1 = -0.95
    h00, h10 = 2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s
    h01, h11 = -2 * s ** 3 + 3 * s ** 2, s ** 3 - s ** 2
    r_low = h00 * r0 + h10 * L * m0 + h01 * MOUTH_R + h11 * L * m1
    return np.where(y <= y0, r_top, r_low)


def envelope(D, style, rng, light_from=0.0):
    """Shade an envelope D px across. Returns (rgb_premult, a, emit) arrays of
    shape (ceil(1.2 D), D)."""
    D = int(D)
    H = int(math.ceil(ENV_H * D))
    yy, xx = np.mgrid[0:H, 0:D].astype(F32)
    y = (yy + .5) / D
    x = (xx + .5) / D - .5
    r = profile(y) + 1e-6
    u = x / r
    edge = np.clip((1 - np.abs(u)) * r * D + .5, 0, 1)       # 1px soft silhouette
    a = (edge * (y < ENV_H)).astype(F32)
    u = np.clip(u, -1, 1)
    v = y / ENV_H
    phi = np.arcsin(u)
    g = (phi / math.pi + .5) * style.gores + style.phase
    gi, gf = np.floor(g), g - np.floor(g)
    pal = np.array([lin(c) for c in style.palette], F32)
    n = len(pal)
    nb = style.bands
    pat = style.pattern
    if pat == 'gores':
        idx = gi
    elif pat == 'bands':
        idx = np.floor(v * nb)
    elif pat == 'spiral':
        idx = np.floor(g + v * style.twist * style.gores * .5)
    elif pat == 'zigzag':
        idx = np.floor(v * nb + np.abs(gf - .5) * 1.2)
    elif pat == 'checker':
        idx = gi + np.floor(v * nb)
    elif pat == 'diamonds':
        idx = np.floor(g * .5 + v * nb * .5) + np.floor(g * .5 - v * nb * .5)
    elif pat == 'belt':
        idx = ((v > .34) & (v < .47)).astype(F32) + 2 * ((v > .62) & (v < .66))
    elif pat == 'patch':                                     # patchwork sailcloth
        table = rng.integers(0, n, (64, 64))
        rows = np.floor(v * nb * 2 + (gi % 2) * .5).astype(int)
        idx = table[rows % 64, gi.astype(int) % 64].astype(F32)
    else:
        idx = np.zeros_like(g)
    col = pal[idx.astype(int) % n]
    if style.wear > 0:
        st = fbm(H, D, max(2, D * .18), rng, 4, aspect=2.5)
        col = col * (1 - style.wear * .55 * smoothstep(.45, .8, st))[..., None]
        if pat == 'patch':
            rowf = (v * nb * 2 + (gi % 2) * .5) % 1.0
            col = col * (1 - .3 * np.exp(-(np.minimum(rowf, 1 - rowf) / .06) ** 2))[..., None]

    seam = 1 - .30 * np.exp(-(np.minimum(gf, 1 - gf) / .07) ** 2)
    bulge = .84 + .16 * np.sin(math.pi * gf)
    limb = np.sqrt(np.clip(1 - u * u, 0, 1))
    crown = 1 - .45 * smoothstep(.07, .0, v)
    skirt = 1 - .55 * smoothstep(.925, .95, v)
    side = 1 + .35 * light_from * u
    tex = seam * bulge * crown * skirt
    albedo = col * (tex * (.30 + .70 * limb ** .7) * side)[..., None]
    # lantern glow: strongest low (near the flame), soft hot spot above the mouth
    gl = (.14 + .86 * v ** 1.5) * (.45 + .55 * limb ** .6)
    hot = np.exp(-((v - .86) / .2) ** 2 - (u / .75) ** 2) * .9
    trans = np.maximum(col, .012) ** .8                      # fabric transmittance
    emit = trans * WARM * ((gl + hot) * tex * style.glow * 1.15)[..., None]
    return albedo * a[..., None], a, emit * a[..., None]


def balloon(D, style, rng, ss=None, light_from=0.0):
    """Complete balloon sprite, envelope D px across. Anchor = envelope centre
    (D/2 below the crown)."""
    D = max(4, int(round(D)))
    if ss is None:
        ss = 4 if D < 40 else (3 if D < 160 else 2)
    pay = style.payload == 'logs'
    Wd, Hd = 1.3, ENV_H + (.34 if style.basket else .02) + (.36 if pay else 0)
    t = Tile(D * Wd, D * Hd, ss, emit_gain=6.0)
    k = float(D)
    cx = t.w / 2
    mouth_y = ENV_H * k
    b_top, b_bot, b_hw = mouth_y + .17 * k, mouth_y + .29 * k, .078 * k
    if style.basket:
        rope = (58, 46, 36)
        for f in (-1, -.35, .35, 1):                           # load ropes
            t.line([(cx + f * MOUTH_R * k, mouth_y - .01 * k), (cx + f * b_hw, b_top)],
                   rope, max(.4, .006 * k))
    if pay:
        r = .036 * k
        by = b_bot + .15 * k if style.basket else mouth_y + .2 * k
        L = rng.uniform(.62, .95) * k
        for sx in (cx - L * .28, cx + L * .28):                # slings
            for bx in (cx - b_hw * .8, cx + b_hw * .8):
                t.line([(bx, b_bot - .02 * k), (sx, by - r * 2.2)], (40, 34, 30), max(.4, .006 * k))
        lumber.log_bundle(t, cx, by, L, r, rng, n=int(rng.choice([3, 5, 5])))
    if style.basket:
        wick = (112, 78, 46)
        lumber.planked_quad(t, (cx - b_hw, b_top), (cx + b_hw, b_top),
                            (cx + b_hw * .9, b_bot), (cx - b_hw * .9, b_bot), wick, rng, n=7, var=.2)
        for j in range(1, 4):
            yy = b_top + (b_bot - b_top) * j / 4
            t.line([(cx - b_hw, yy), (cx + b_hw, yy)], (80, 54, 32, 150), max(.4, .005 * k))
        t.line([(cx - b_hw * 1.08, b_top), (cx + b_hw * 1.08, b_top)], (150, 110, 66), max(.6, .014 * k))
        for f in (-1, 1):                                      # burner frame
            t.line([(cx + f * b_hw * .8, b_top), (cx + f * b_hw * .45, b_top - .07 * k)],
                   (50, 50, 54), max(.4, .008 * k))
        t.rect(cx - b_hw * .5, b_top - .085 * k, cx + b_hw * .5, b_top - .06 * k, (70, 70, 76))
        # crew: a head or two over the rim
        for f in ([-.45, .4] if rng.random() < .6 else [.1]):
            t.ellipse(cx + f * b_hw, b_top - .018 * k, .014 * k, .017 * k, (30, 24, 22))
    rgb, a, em = t.hi()
    s = ss
    # burner flame (behind envelope skirt, in front of ropes)
    if style.glow > .2 and style.basket:
        fh, fw = int(.26 * k * s * (.6 + .4 * style.glow)), int(.11 * k * s)
        if fh > 3 and fw > 3:
            from .fire import jet
            fl = jet(fw, fh, rng, heat=.8 + .4 * style.glow)
            y1 = int((b_top - .085 * k) * s)
            x0 = int(cx * s - fw / 2)
            em[y1 - fh:y1, x0:x0 + fw] += fl.emit[:fh, :fw] * 1.3
    # envelope on top
    Dh = D * s
    ergb, ea, eem = envelope(Dh, style, rng, light_from)
    x0 = int(cx * s - Dh / 2)
    H = ergb.shape[0]
    ia = 1 - ea
    rgb[:H, x0:x0 + Dh] = rgb[:H, x0:x0 + Dh] * ia[..., None] + ergb
    em[:H, x0:x0 + Dh] = em[:H, x0:x0 + Dh] * ia[..., None] + eem
    a[:H, x0:x0 + Dh] = a[:H, x0:x0 + Dh] * ia + ea
    return from_hi(rgb, a, em, s, ax=t.w / 2, ay=D / 2)


class Fleet:
    """A cache of balloon variants, pre-rendered once and rescaled on demand.
    Use for swarms: fleet.get(i, D) -> Sprite with envelope ~D px across."""

    def __init__(self, rng, n=48, master=128, tiny_master=28, styles=None):
        self.master, self.tiny_master = master, tiny_master
        self.styles = styles or [Style.random(rng) for _ in range(n)]
        self.big = [balloon(master, st, rng, ss=2) for st in self.styles]
        self.small = [b.scaled(tiny_master / master) for b in self.big]
        self.glow = np.array([st.glow for st in self.styles])
        self._cache = {}

    def __len__(self):
        return len(self.big)

    def get(self, i, D):
        i %= len(self.big)
        q = round(D * 2) / 2 if D < 12 else (round(D) if D < 40 else round(D / 2) * 2)
        q = max(1.5, q)
        key = (i, q)
        if key not in self._cache:
            src, m = (self.small[i], self.tiny_master) if q <= self.tiny_master else (self.big[i], self.master)
            self._cache[key] = src.scaled(q / m)
        return self._cache[key]


def envelope_sprite(D, style, rng, ss=2, light_from=0.0):
    """Just the envelope (no rig) as a Sprite; anchor = centre of the sphere."""
    D = max(4, int(round(D)))
    rgb, a, em = envelope(D * ss, style, rng, light_from)
    H = (rgb.shape[0] // ss) * ss
    return from_hi(rgb[:H], a[:H], em[:H], ss, ax=D / 2, ay=D / 2)
