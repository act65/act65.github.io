"""Cover art for "The Treaty of Wai-terra" (portrait, book-cover proportions).

One world, said twice: the right half is drawn by hand on paper, the left half is the
same picture in blocks of light. The world is a disc with a koru unfurling
inside it. Both halves carry the same two signatures.

    python3 code/alien-treaty-cover/render.py [--out assets/alien-treaty/cover.jpg] [--width 1600]

Needs numpy, Pillow, scipy and the EB Garamond fonts.
"""
import argparse, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates, sobel

FONT_DIR = "/usr/share/fonts/truetype/ebgaramond/"
W, H = 1600, 2400
MID = W // 2
CX, CY, RD = MID, 1160, 520          # the world

PAPER = np.array([236, 222, 192.0])
INK = np.array([34, 30, 30.0])
SEA = np.array([27, 52, 78.0])       # indigo ink for the world
TEAL = np.array([90, 240, 215.0])
CREAM = np.array([246, 236, 212.0])
AMBER = np.array([255, 190, 110.0])
BYLINE = "Alexander Telfar"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def noise(shape, sigma, rng):
    n = gaussian_filter(rng.standard_normal(shape), sigma)
    n -= n.mean()
    return n / (np.abs(n).max() + 1e-9)


def new_mask():
    m = Image.new("L", (W, H), 0)
    return m, ImageDraw.Draw(m)


def arr(mask):
    return np.asarray(mask).astype(float) / 255


# ------------------------------------------------------------ the pieces
def world_mask():
    """A disc with a koru cut out of it: a channel that enters at the rim and curls to a bulb."""
    m, d = new_mask()
    d.ellipse([CX - RD, CY - RD, CX + RD, CY + RD], fill=255)
    turns, th0 = 700 / 360, math.radians(200)
    th_max = turns * 2 * math.pi
    for f in np.linspace(-0.04, 1, 1400):
        th = th0 + f * th_max
        r = RD * (1.02 - 0.78 * max(f, 0) ** 0.85) if f > 0 else RD * (1.02 - f * 2)
        w = RD * (0.125 - 0.04 * max(f, 0))
        x, y = CX + r * math.cos(th), CY - r * math.sin(th)
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=0)
    # the bulb at the heart of the curl
    th = th0 + th_max
    r = RD * 0.24
    x, y = CX + r * math.cos(th), CY - r * math.sin(th)
    b = RD * 0.10
    d.ellipse([x - b, y - b, x + b, y + b], fill=0)
    return arr(m)


def spline(pts, n=40):
    P = np.array([pts[0]] + list(pts) + [pts[-1]], float)
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return np.array(out)


def _peaks(rng):
    """A tall first stroke, then a run of small letters and a tail."""
    st = [(0, 25), (rng.uniform(30, 50), -30), (rng.uniform(60, 90), rng.uniform(-110, -70)), (66, -20), (56, 38)]
    x = 74
    for _ in range(int(rng.integers(3, 6))):
        st += [(x, 6), (x + rng.uniform(14, 26), rng.uniform(-50, -14)), (x + rng.uniform(28, 40), 8)]
        x += rng.uniform(34, 50)
    st.append((x + rng.uniform(40, 80), rng.uniform(-45, 10)))
    return [st, [(10, 58), (x * 0.5, 46), (x + 60, 30)]]


def _loops(rng):
    """Round cursive: loops of uneven height carried along the line."""
    n = int(rng.integers(4, 7))
    amps = rng.uniform(14, 34, n + 1); amps[0] = rng.uniform(55, 80); amps[int(rng.integers(1, n))] = rng.uniform(45, 65)
    pts = []
    for t in np.linspace(0, 1, 60 * n):
        a = np.interp(t * n, np.arange(n + 1), amps)
        ph = t * n * 2 * math.pi
        pts.append((20 + t * 260 + 16 * math.sin(ph), 10 - a * (1 - math.cos(ph)) / 2 * 1.6 + 8))
    pts += [(300, 0), (330, -20)]
    return [pts[::6]]


def _initials(rng):
    """Two big capitals and a line trailing off."""
    c = [(70 + 38 * math.cos(a), -30 + 58 * math.sin(a)) for a in np.linspace(-0.6, -5.4, 16)]
    v = [(120, -95), (128, -20), (122, 30), (150, -10), (175, -40), (168, 20)]
    tail = [(168, 20), (200, 8), (235, 14), (270, 6), (330, 10 + rng.uniform(-10, 10))]
    return [c, v + tail[1:]]


def _zigzag(rng):
    """Sharp and fast, with a long tail and a dot."""
    st, x = [(0, 20)], 0
    for i in range(int(rng.integers(5, 8))):
        x += rng.uniform(16, 28)
        st.append((x, rng.uniform(-75, -35) if i % 2 == 0 else rng.uniform(5, 30)))
    st += [(x + 40, -5), (330, -18)]
    return [st, [(x * 0.55, -92), (x * 0.55 + 6, -88)]]


def _tall(rng):
    """Narrow upright strokes, and a flourish that comes back underneath."""
    st, x = [(10, 30)], 10
    for _ in range(int(rng.integers(4, 6))):
        h = rng.uniform(60, 105)
        st += [(x + 14, -h), (x + 20, -h + 8), (x + 16, 28)]
        x += rng.uniform(26, 36)
    st += [(x + 60, 10), (x + 120, -10), (x + 90, 40), (140, 62), (0, 52)]
    return [st]


def _oval(rng):
    """A short name with a ring thrown round it."""
    name = [(90, 10), (110, -30), (122, 8), (140, -22), (155, 8), (178, -34), (186, 6), (215, -6), (240, 4)]
    ring = [(165 + 150 * math.cos(a), -8 + 62 * math.sin(a) + 6 * math.sin(2 * a)) for a in np.linspace(0.4, 6.9, 26)]
    return [name, ring]


def _cross(rng):
    return [[(125, -50), (155, -8), (190, 40)], [(195, -48), (160, -8), (120, 38)]]


def _curl(rng):
    """A drawn mark: one curl and a stroke through it."""
    curl = [(160 + (8 + 7.5 * t) * math.cos(t * 1.5), -8 + (8 + 7.5 * t) * math.sin(t * 1.5) * 0.9) for t in np.linspace(0, 6.3, 40)]
    return [curl, [(95, 44), (160, 34), (235, 40)]]


HANDS = [_peaks, _loops, _initials, _zigzag, _cross, _tall, _oval, _curl, _loops]


def signature_mask(d, x0, y0, length, seed, style):
    """One hand. Style, slant, tilt, size and pen all differ from signer to signer."""
    rng = np.random.default_rng(seed)
    strokes = style(rng)
    k = length / 330 * rng.uniform(0.85, 1.1)
    shear, tilt = rng.uniform(-0.35, 0.1), rng.uniform(-0.09, 0.05)
    width = rng.uniform(3.6, 6.2)
    for st in strokes:
        ctrl = []
        for x, y in st:
            x = x + shear * y
            ctrl.append((x0 + (x - tilt * y) * k + rng.normal(0, 1.0), y0 + (y + tilt * x) * k * 0.92 + rng.normal(0, 1.0)))
        pts = spline(ctrl, n=24)
        for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
            w = max(2.0, width * (1.15 - 0.14 * math.hypot(xb - xa, yb - ya)))
            d.line([xa, ya, xb, yb], fill=255, width=int(round(w)))
            d.ellipse([xb - w / 2, yb - w / 2, xb + w / 2, yb + w / 2], fill=255)


def signatures_mask(y0):
    """Many hands on the human side of the page."""
    m, d = new_mask()
    for i, style in enumerate(HANDS):
        row, col = divmod(i, 3)
        signature_mask(d, MID + 96 + col * 228 + (row % 2) * 18, y0 + row * 96, 182, 40 + i, style)
    return arr(m)


def glyph(d, x, y, s, rng, depth=2):
    """Blocks inside blocks."""
    def rec(x, y, s, k):
        if k == 0 or (k < depth and rng.random() < 0.35):
            if rng.random() < 0.62:
                g = max(1, s * 0.12)
                d.rectangle([x + g, y + g, x + s - g, y + s - g], fill=255)
            return
        for dx in (0, 1):
            for dy in (0, 1):
                rec(x + dx * s / 2, y + dy * s / 2, s / 2, k - 1)
    rec(x, y, s, depth)


def envoy_mask(x0, y0, seed=11, s=46, n=6):
    """The Envoy's mark. One seed, so it is the same wherever it is set down."""
    rng = np.random.default_rng(seed)
    m, d = new_mask()
    for i in range(n):
        glyph(d, x0 + i * (s + 8), y0 + (9 if i % 2 else 0), s, rng, depth=3)
    return arr(m)


def blocks(mask, cell=81):
    """Re-say a mask in blocks inside blocks: cells split in thirds down to the edge of the shape,
    and every whole block has the same pattern cut into it again, and again."""
    m, d = new_mask()

    def carpet(x, y, s):
        if s < 9:
            return
        t = s / 3
        d.rectangle([x + t, y + t, x + 2 * t - 1, y + 2 * t - 1], fill=0)
        for i in range(3):
            for j in range(3):
                if (i, j) != (1, 1):
                    carpet(x + i * t, y + j * t, t)

    def rec(x, y, s):
        cov = mask[int(y):int(y + s), int(x):int(x + s)].mean()
        if cov < 0.06:
            return
        if cov > 0.93 or s <= 9:
            if cov > 0.5:
                g = 1 if s > 9 else 0.5
                d.rectangle([x + g, y + g, x + s - 1 - g, y + s - 1 - g], fill=255)
                carpet(x, y, s)
            return
        for i in range(3):
            for j in range(3):
                rec(x + i * s / 3, y + j * s / 3, s / 3)

    for y in range(CY - RD - cell, CY + RD + cell, cell):
        for x in range(MID - cell, CX - RD - cell, -cell):     # the dark half, counted out from the seam
            rec(x, y, cell)
    return arr(m)


def text_mask(lines):
    """Each line is (left, right, font, y): the seam falls between left and right."""
    m, d = new_mask()
    for left, right, f, y in lines:
        off = d.textlength("-", font=f) / 2 if right.startswith("-") else d.textlength(" ", font=f) / 2 if left.endswith(" ") else 0
        d.text((MID - d.textlength(left, font=f) - (off if right.startswith("-") else -off), y), left + right, font=f, fill=255)
    return arr(m)


# ------------------------------------------------------------ the picture
def over(rgb, mask, colour):
    return rgb * (1 - mask[..., None]) + colour * mask[..., None]


def glow(rgb, mask, colour, k=1.0):
    out = rgb + mask[..., None] * colour * 0.9 * k
    for sig, a in ((3, 0.6), (16, 0.45), (70, 0.35)):
        out += gaussian_filter(mask, sig)[..., None] * colour * a * k
    return out


def warp(mask, rng, amp, scale):
    """Push a mask about a little, the way a hand does."""
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    return map_coordinates(mask, [yy + noise((H, W), scale, rng) * amp, xx + noise((H, W), scale, rng) * amp], order=1)


def hatching(rng, angle, spacing, shade=None):
    """Pen strokes laid side by side: broken, uneven, never quite parallel."""
    m, d = new_mask()
    c, s_ = math.cos(angle), math.sin(angle)
    for off in np.arange(-RD * 1.5, RD * 1.5, spacing):
        u = -RD * 1.5 + rng.uniform(0, 60)
        while u < RD * 1.5:
            ln = rng.uniform(50, 190)
            o = off + rng.normal(0, 1.6)
            x0, y0 = CX + u * c - o * s_, CY + u * s_ + o * c
            x1, y1 = CX + (u + ln) * c - (o + rng.normal(0, 2.5)) * s_, CY + (u + ln) * s_ + (o + rng.normal(0, 2.5)) * c
            if shade is None or rng.random() < shade(x0, y0):
                d.line([x0, y0, x1, y1], fill=int(rng.uniform(140, 255)), width=int(rng.integers(2, 4)))
            u += ln + rng.uniform(8, 40)
    return arr(m)


def drawn_world(world, rng):
    """The world as a person would put it on paper: a wash, hatching over it, and a line gone round twice."""
    shape = warp(world, rng, 7, 45)
    soft = gaussian_filter(shape, 1.3)
    pool = soft * (1 - gaussian_filter(shape, 6))              # pigment gathers at the edges of a wash
    wash = soft * np.clip(0.46 + 0.22 * noise((H, W), 55, rng) + 0.07 * noise((H, W), 3, rng), 0, 1) + pool * 0.55
    dark = lambda x, y: min(1.0, max(0.0, 0.15 + 0.75 * ((x - CX) + (y - CY)) / RD))   # the side away from the lamp
    hatch = hatching(rng, math.radians(-38), 13) * 0.75 + hatching(rng, math.radians(42), 15, dark)
    hatch = np.clip(hatch, 0, 1) * gaussian_filter(warp(world, rng, 5, 30), 1.0)
    line = np.zeros((H, W))
    for amp in (4, 6):
        g = gaussian_filter(warp(world, rng, amp, 35), 1.6)
        line = np.maximum(line, np.clip(np.hypot(sobel(g, 0), sobel(g, 1)) * 1.5 - 0.25, 0, 1))
    return wash, hatch, line


def render(width=W, seed=7):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    human = (xx >= MID).astype(float)                          # paper on the right, the dark on the left

    paper = np.ones((H, W, 3)) * PAPER
    paper += (noise((H, W), 70, rng) * 9 + noise((H, W), 6, rng) * 4 + rng.standard_normal((H, W)) * 2.2)[..., None]
    edge = np.minimum.reduce([W - 1 - xx, yy, H - 1 - yy])
    paper -= (np.clip(1 - edge / 110, 0, 1) ** 2 * 30)[..., None] * np.array([1, 1.05, 1.25])
    dark = np.ones((H, W, 3)) * np.array([7, 11, 18.0])
    dark += (np.exp(-(((xx - 350) / 900) ** 2 + ((yy - 1100) / 1300) ** 2)) * 10)[..., None] * np.array([0.6, 1, 1.3])
    stars = np.zeros((H, W))
    for _ in range(260):
        stars[rng.integers(4, H - 4), rng.integers(4, MID - 10)] = rng.uniform(0.3, 1.0) ** 2
    stars = gaussian_filter(stars, 1.1) * 9

    world = world_mask()[:, ::-1]                              # the bulb sits on the human side
    big = font("EBGaramondSC12-Regular.ttf", 236)
    title = text_mask([("The ", "Treaty of", font("EBGaramondSC12-Regular.ttf", 74), 150),
                       ("Wai", "-terra", big, 214),
                       ("Alexander ", "Telfar", font("EBGaramondSC12-Regular.ttf", 50), 2236)])
    sy = 1800
    sig = signatures_mask(sy)                                  # set down on the paper half
    env = envoy_mask(MID + MID // 2 - 162, sy + 268)
    shift = lambda m: np.roll(m, -MID, axis=1)                 # the same marks, on the other half

    # by hand, on paper
    wash, hatch, line = drawn_world(world, rng)
    P = over(paper, np.clip(wash, 0, 1), SEA)
    P = over(P, hatch * 0.72, np.array([20, 36, 60.0]))
    P = over(P, line * 0.9, np.array([22, 26, 40.0]))
    P = over(P, gaussian_filter(title + sig, 0.6), INK)
    P = over(P, gaussian_filter(env, 0.5), np.array([20, 104, 98.0]))
    # light, on the dark
    seam = np.clip((MID - xx) / 46, 0, 1)                      # the paper lies on top and shades the edge
    D = (dark + stars[..., None]) * (0.5 + 0.5 * seam)[..., None]
    lit = blocks(world)
    D = glow(D, lit, TEAL)
    D = glow(D, title, CREAM, 0.9)
    D = glow(D, shift(sig), AMBER, 0.9)
    D = glow(D, shift(env), TEAL)

    rgb = P * human[..., None] + D * (1 - human[..., None])
    spill = gaussian_filter(lit, 120) * human * np.exp(-(xx - MID) / 260)
    rgb += spill[..., None] * TEAL * 0.9
    v = 1 - 0.30 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3
    rgb = rgb * v[..., None] + rng.standard_normal((H, W, 1)) * 2.2
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    if width != W:
        img = img.resize((width, round(H * width / W)), Image.LANCZOS)
    return img


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="assets/alien-treaty/cover.jpg")
    ap.add_argument("--width", type=int, default=W)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    render(a.width, a.seed).save(a.out, quality=92)
    print("wrote", a.out)
