"""The picture: a clear-cut valley feeding a floating city by balloon.

Design coordinates are a 1200 x 1600 portrait page ("du"); everything is
multiplied by S = width / 1200 at render time, so the same scene renders at
any resolution.

Depth is handled with one number per object: its apparent balloon size `s`
(du per balloon diameter). Everything is painted in increasing `s`.
"""
import math
import time
import numpy as np
from .core import Canvas, Tile, Sprite, fbm, ridge, lin, tonemap, smoothstep, F32, shade, jitter
from . import sky, fire, lumber, camp, balloon, swarm
from .castle import castle as make_castle

DW, DH = 1600.0, 1000.0   # design page (landscape)
HZ = 565.0           # horizon (du)
G = 3.1              # valley floor: s = (y - HZ) / G   (we look down from a hill)
HAZE = np.array([.020, .025, .048], F32)


def vscale(y):
    """Apparent balloon size (du) for something standing on the valley floor at y."""
    return max(1.2, (y - HZ) / G)


def terrain(W, y0, y1, ridge_px, base, rng, cell, contrast=.45):
    """Ground sprite covering rows y0..y1 below the ridge line (px arrays)."""
    y0, y1 = int(y0), int(y1)
    yy = np.arange(y0, y1, dtype=F32)[:, None]
    a = np.clip(yy - ridge_px[None, :] + .5, 0, 1).astype(F32)
    tex = fbm(y1 - y0, W, cell, rng, 4)
    rgb = np.asarray(base, F32) * (1 - contrast + 2 * contrast * tex)[..., None] * a[..., None]
    return Sprite(rgb, a, None, ax=0, ay=0)


def mini_stump(t, x, y, w, rng):
    h = w * rng.uniform(.5, .9)
    t.rect(x - w / 2, y - h, x + w / 2, y, jitter((58, 40, 28), rng, .2))
    t.ellipse(x, y - h, w / 2, w * .2, jitter(lumber.WOOD_OLD, rng, .2))


# --------------------------------------------------------------------------
def build(W=3200, seed=7, n_balloons=3000, verbose=True, exposure=1.25, style='handdrawn', parts=None):
    """Render the picture. style: 'handdrawn' (paint + ink) or 'clean'."""
    S = W / DW
    H = int(round(DH * S))
    rng = np.random.default_rng(seed)
    t_start = time.time()

    def log(msg):
        if verbose:
            print(f'[{time.time() - t_start:5.1f}s] {msg}', flush=True)

    def d(v):
        return v * S

    c = Canvas(W, H)
    bg = sky.night_sky(W, H, rng, d(HZ), S, glow_h=.05)
    layers = []                                   # (depth key, name, fn)

    # ---------------------------------------------------------- the city, far off
    CX, CY, CU, CS = 1085.0, 268.0, 330.0, 2.6     # deck centre, width, balloon size at its depth
    castle_spr, cinfo = make_castle(d(CU), rng, n_aux=22)
    log('castle built')
    layers.append((CS, 'castle', lambda: c.stamp(castle_spr, d(CX), d(CY), haze=.34, haze_col=HAZE * 1.3,
                                                 emit_gain=.8, light_gain=.7)))
    docks = [(CX + x / S, CY + y / S) for (x, y) in cinfo['docks']]

    # ---------------------------------------------------------- far land
    r0 = ridge(W, rng, d(528), d(30), d(520), 5)
    r1 = ridge(W, rng, d(558), d(9), d(300), 4)

    def far_land():
        c.stamp(terrain(W, r0.min() - 2, d(HZ + 40), r0, lin((22, 28, 44)), rng, d(30), .2), 0, int(r0.min() - 2),
                haze=.62, haze_col=HAZE)
        t = Tile(W, d(60), 2)                     # an uncut fringe of forest on the far range
        for x in np.arange(0, DW, 2.2):
            if (x < 520 or x > 1450) and rng.random() < .8:
                xi = int(min(W - 1, d(x)))
                lumber.conifer(t, d(x), r0[xi] - (r0.min() - d(40)) + 1, d(rng.uniform(4, 10)), rng, col=(16, 24, 26), tiers=3)
        c.stamp(t.sprite(0, 0), 0, int(r0.min() - d(40)), haze=.6, haze_col=HAZE)
        c.stamp(terrain(W, r1.min() - 2, d(HZ + 60), r1, lin((30, 28, 34)), rng, d(24), .25), 0, int(r1.min() - 2),
                haze=.5, haze_col=HAZE)
        for _ in range(140):                      # distant camp fires and lamps
            x = rng.uniform(0, W)
            y = r1[int(x)] + d(rng.uniform(1.5, 9))
            col = np.array([2.2, .8, .15], F32) if rng.random() < .35 else np.array([1.6, 1.0, .4], F32)
            c.splat(x, y, d(rng.uniform(.4, .8)), col * rng.uniform(.3, 1.0), light_gain=.3)
    layers.append((0.5, 'far land', far_land))

    def mist(y0, h, dens, key, cover=.55, col=(.07, .075, .10)):
        def f():
            c.stamp(sky.cloud_wisps(W, int(d(h)), rng, d(26), cover=cover, density=dens, col=col), 0, int(d(y0)))
        layers.append((key, 'mist', f))
    mist(60, 300, .35, 1.0, cover=.42)            # high cloud behind the city
    mist(330, 110, .35, 3.4, cover=.42)           # veil under the keel
    mist(520, 70, .45, 2.9, cover=.6)             # valley mist
    mist(585, 60, .32, 8.5, cover=.5)

    # ---------------------------------------------------------- the valley
    items, pads = [], []                          # items: (x, y, kind, kw)

    def add(x, y, kind, **kw):
        items.append((x, y, kind, kw))

    camps = [(640, 672), (1150, 678), (1440, 664),
             (350, 628), (880, 622), (1300, 632),
             (150, 592), (500, 585), (770, 589), (1030, 583), (1250, 591), (1500, 587),
             (920, 574), (310, 575), (1390, 573)]
    for i, (cx, cy) in enumerate(camps):
        k = vscale(cy)
        sgn = rng.choice([-1, 1])
        add(cx, cy, 'sawmill')
        add(cx + sgn * 2.0 * k, cy + .08 * k, 'wigwam')
        add(cx - sgn * 2.1 * k, cy - .05 * k, 'spar', skyline=(cx - sgn * rng.uniform(5, 8) * k, cy - rng.uniform(.3, .6) * k))
        add(cx - sgn * 1.2 * k, cy + .30 * k, 'derrick', flip=sgn)
        add(cx + sgn * .9 * k, cy + .42 * k, 'donkey')
        for j in range(rng.integers(1, 3)):
            add(cx + rng.uniform(-4.2, 4.2) * k, cy + rng.uniform(.45, 1.0) * k, 'pad')
        for j in range(4):
            add(cx + rng.uniform(-3.5, 3.5) * k, cy + rng.uniform(-.1, .7) * k, 'pile')
        for j in range(3):
            add(cx + rng.uniform(-3.5, 3.5) * k, cy + rng.uniform(-.1, .7) * k, 'stack')
        for j in range(3):
            add(cx + rng.uniform(-3, 3) * k, cy + rng.uniform(.2, .8) * k, 'tent')
        for j in range(8):
            add(cx + rng.uniform(-4, 4) * k, cy + rng.uniform(0, .9) * k, 'worker')
        for j in range(5):
            add(cx + rng.uniform(-4, 4) * k, cy + rng.uniform(-.1, .9) * k, 'lamp')
        add(cx + rng.uniform(-2, 2) * k, cy + .75 * k, 'bonfire')
    for _ in range(1700):
        add(rng.uniform(0, DW), HZ + 3 + 150 * rng.random() ** 1.9, 'stump')
    for _ in range(40):
        add(rng.uniform(0, DW), HZ + 5 + 140 * rng.random() ** 1.6, 'snag')
    add(0, 0, 'trestle', a=(700, 612), b=(1610, 600), drop=7)

    bands = [(567, 597, .42, 3.0), (597, 640, .26, 9.0), (640, 740, .12, 22.0)]

    def valley_band(b0, b1, hz):
        def f():
            kmax = vscale(b1)
            top = b0 - 3.4 * min(kmax, 100)
            t = Tile(W, d(b1 - top + 4), 2)
            oy = d(top)
            mine = sorted([it for it in items if (b0 <= it[1] < b1) or
                           (it[2] == 'trestle' and b0 <= it[3]['a'][1] < b1)], key=lambda it: it[1])
            fl = []
            for (x, y, kind, kw) in mine:
                k = d(vscale(y))
                X, Y = d(x), d(y) - oy
                if kind == 'stump':
                    w = k * .1 * rng.uniform(.7, 1.5)
                    if w < 7:
                        mini_stump(t, X, Y, max(1.0, w), rng)
                    else:
                        lumber.stump(t, X, Y, w, w * rng.uniform(.5, .8), rng)
                elif kind == 'snag':
                    lumber.snag(t, X, Y, k * rng.uniform(.6, 1.6), rng)
                elif kind == 'sawmill':
                    p = camp.sawmill(t, X, Y, 2.2 * k, rng)
                    fl.append(('smoke', p['smoke'], k))
                elif kind == 'wigwam':
                    p = camp.wigwam_burner(t, X, Y, 1.3 * k, rng)
                    fl.append(('wig', p['fire'], k))
                elif kind == 'spar':
                    sx, sy = kw['skyline']
                    camp.spar_tree(t, X, Y, 2.8 * k, rng, skyline=(d(sx), d(sy) - oy))
                elif kind == 'derrick':
                    camp.derrick(t, X, Y, 1.5 * k, rng, flip=kw['flip'])
                elif kind == 'donkey':
                    p = camp.donkey_engine(t, X, Y, .55 * k, rng)
                    fl.append(('smoke', p['smoke'], k * .6))
                elif kind == 'pad':
                    camp.launch_tower(t, X, Y, .7 * k, rng, w=.4 * k)
                    pads.append((x, y - .7 * vscale(y), vscale(y)))
                elif kind == 'pile':
                    lumber.log_pile(t, X, Y, int(rng.integers(4, 9)), max(.8, .04 * k), rng)
                elif kind == 'stack':
                    lumber.log_stack(t, X, Y, k * rng.uniform(.7, 1.1), max(.8, .035 * k), int(rng.integers(2, 6)), rng)
                elif kind == 'tent':
                    camp.tent(t, X, Y, .38 * k, rng, lit=rng.random() < .6)
                elif kind == 'worker':
                    camp.worker(t, X, Y, .13 * k, rng)
                elif kind == 'lamp':
                    camp.lantern_post(t, X, Y, .32 * k, rng)
                elif kind == 'bonfire':
                    p = camp.bonfire_logs(t, X, Y, .28 * k, rng)
                    fl.append(('bon', p['fire'], k))
                elif kind == 'trestle':
                    (ax, ay), (bx, by) = kw['a'], kw['b']
                    kk = d(vscale(ay))
                    camp.trestle(t, d(ax), d(ay) - oy - d(kw['drop']), d(bx), d(by) - oy - d(kw['drop']),
                                 lambda xx: d(ay + (by - ay) * (xx / S - ax) / (bx - ax)) - oy, rng,
                                 bents=26, width=max(.8, kk * .03))
            c.stamp(t.sprite(0, 0), 0, int(oy), haze=hz, haze_col=HAZE)
            for (kind, (fx, fy), k) in fl:
                fy = fy + int(oy)
                if kind == 'wig':
                    c.stamp(fire.flame(.3 * k, .55 * k, rng, tongues=3), fx, fy, emit_gain=1 - hz)
                    fire.embers(c, fx, fy, .12 * k, 1.3 * k, 26, rng, size=max(.5, k * .012), lean=-.15)
                    c.stamp(fire.smoke(1.3 * k, 3.2 * k, rng, drift=-.5, density=.4), fx, fy - .3 * k, opacity=.8)
                elif kind == 'bon':
                    c.stamp(fire.flame(.3 * k, .5 * k, rng, tongues=4), fx, fy, emit_gain=1 - hz)
                    fire.embers(c, fx, fy, .08 * k, .9 * k, 14, rng, size=max(.5, k * .01))
                else:
                    c.stamp(fire.smoke(.9 * k, 2.6 * k, rng, drift=-.5, density=.4), fx, fy, opacity=.7)
        return f

    rv = [ridge(W, rng, d(b), d(a), d(cl), 4) for (b, a, cl) in [(568, 2.5, 200), (598, 4, 240), (641, 6, 300)]]
    vcol = [(40, 34, 36), (46, 37, 34), (52, 40, 33)]
    for (b0, b1, hz, key), r, col in zip(bands, rv, vcol):
        def ground(r=r, col=col, hz=hz, b1=b1):
            c.stamp(terrain(W, r.min() - 2, min(H, d(b1 + 30)), r, lin(col), rng, d(18), .35), 0, int(r.min() - 2),
                    haze=hz, haze_col=HAZE)
        layers.append((key - .2, 'valley ground', ground))
        layers.append((key, 'valley band', valley_band(b0, b1, hz)))

    # ---------------------------------------------------------- the hill we stand on
    # Its slope falls away from our feet (bottom edge) to its brow (ridge rk);
    # things shrink with distance down the slope: size factor ff(y).
    xs = np.arange(W) / S
    rk = (722 - 92 * np.exp(-(xs / 520) ** 2) - 30 * np.exp(-((xs - DW) / 260) ** 2)) * S \
        + ridge(W, rng, 0, d(7), d(170), 4)

    def ff(y):
        return .07 + .93 * max(0.0, (y - 640) / 360) ** 1.55

    def hill():
        top = 250
        oy = d(top)
        c.stamp(terrain(W, rk.min() - 2, H, rk, lin((50, 39, 32)), rng, d(22), .5), 0, int(rk.min() - 2), dim=1.3)
        t = Tile(W, H - oy, 2)
        gy = lambda x: rk[int(np.clip(d(x), 0, W - 1))] / S           # brow y in du
        fx, fy = 500, 842                                              # the bonfire
        f0 = ff(fy)
        # skid road: corduroy logs running down the slope to the valley
        rx0, rx1, rt = 930, 1150, 820
        for i in range(34):
            u = (i / 33) ** 1.9
            y = gy(rt) + 6 + (DH + 10 - gy(rt)) * u
            xa = rt - 12 + (rx0 - rt + 12) * u
            xb = rt + 12 + (rx1 - rt - 12) * u
            lumber.log_side(t, d(xa), d(y) - oy, d(xb), d(y - 2 * ff(y)) - oy, d(max(.8, 9 * ff(y))), rng, cap=False,
                            bark=(64, 46, 34))
        for _ in range(1300):                                          # chips and litter
            x = rng.uniform(0, DW)
            y = gy(x) + 3 + (DH - gy(x)) * rng.random() ** 1.3
            sz = d(.5 + 3.4 * ff(y) * rng.random())
            t.ellipse(d(x), d(y) - oy, sz * 1.6, sz * .6, jitter(lumber.WOOD_OLD, rng, .3), rot=rng.uniform(0, 3.1))
        # rigging that breaks the skyline
        camp.spar_tree(t, d(150), d(gy(150) + 16) - oy, d(360), rng, skyline=(d(690), d(655) - oy), guys=6)
        camp.derrick(t, d(1490), d(gy(1490) + 30) - oy, d(250), rng, flip=-1)
        p = camp.donkey_engine(t, d(262), d(gy(262) + 30) - oy, d(62), rng)
        smokes = [(p['smoke'], d(100))]
        lumber.log_pile(t, d(1215), d(845) - oy, 8, d(13), rng, rows=5)
        lumber.log_stack(t, d(-30), d(905) - oy, d(300), d(13), 4, rng)
        # stumps, a whole hillside of them, far to near
        st, tries = [], 0
        while len(st) < 120 and tries < 30000:
            tries += 1
            x = rng.uniform(-30, DW + 30)
            g0 = gy(np.clip(x, 0, DW - 1))
            y = g0 + 8 + (DH + 70 - g0) * rng.random() ** 1.25
            w = 235 * ff(y) * rng.uniform(.7, 1.2)
            if abs(x - fx) < (160 + w * .5) * 1 and fy - 40 < y < fy + 60 + w * .8:
                continue
            if abs(x - 262) < 70 + w * .5 and y < gy(262) + 34 + w * .7:
                continue
            if 1195 - w * .5 < x < 1435 + w * .5 and 770 < y < 850 + w * .6:
                continue
            xr = rt + ((rx0 + rx1) / 2 - rt) * max(0, (y - gy(rt)) / (DH - gy(rt))) ** (1 / 1.9)
            if abs(x - xr) < 20 + 130 * ff(y) + w * .5:
                continue
            if any(abs(x - a) < (w + b) * .72 and abs(y - yy) < (w + b) * .30 for (a, yy, b) in st):
                continue
            st.append((x, y, w))
        for i, (x, y, w) in enumerate(sorted(st, key=lambda q: q[1])):
            lumber.stump(t, d(x), d(y) - oy, d(w), d(w * rng.uniform(.45, .8)), rng,
                         light=float(np.clip((fx - x) / 300, -1, 1)), axe=(i == len(st) - 12))
        lumber.log_side(t, d(905), d(985) - oy, d(1330), d(962) - oy, d(24), rng)
        camp.bonfire_logs(t, d(fx), d(fy) - oy, d(150 * f0), rng)
        hgt = 205 * f0
        for (wx, wy, wh) in [(fx - 95, fy + 4, 1.0), (fx + 88, fy + 2, .95), (fx + 128, fy + 12, 1.05), (fx - 140, fy + 16, 1.08)]:
            camp.worker(t, d(wx), d(wy) - oy, d(hgt * wh), rng, lamp=False, col=(8, 6, 6))
        camp.lantern_post(t, d(1120), d(gy(1120) + 22) - oy, d(60), rng)
        c.stamp(t.sprite(0, 0), 0, int(oy), dim=2.6)
        c.stamp(fire.flame(d(170 * f0), d(330 * f0), rng, tongues=6, turb=.4), d(fx), d(fy - 3), emit_gain=1.1, light_gain=2.4)
        fire.embers(c, d(fx), d(fy - 50), d(12), d(300), 130, rng, size=d(.9), lean=-.12)
        c.stamp(fire.smoke(d(120), d(380), rng, drift=-.55, density=.35), d(fx), d(fy - 60), opacity=.7)
        for ((px, py), k) in smokes:
            c.stamp(fire.smoke(k, k * 2.8, rng, drift=-.6, density=.5), px, py + oy, opacity=.8)
    layers.append((1e9, 'hill', hill))

    # ---------------------------------------------------------- the swarm
    fleet = balloon.Fleet(rng, n=56, master=int(max(96, d(70))), tiny_master=int(max(20, d(14))))
    mean_col = [b.emit.sum((0, 1)) / max(1e-6, b.a.sum()) for b in fleet.small]
    log('fleet built')
    cam = swarm.Camera(d(DW / 2), d(HZ))
    all_pads = [(x, y - .7 * vscale(y), vscale(y), 1.0) for (x, y, kind, kw) in items if kind == 'pad']
    # a few clear rivers rather than an even haze: only some pads feed the city
    pick = rng.permutation(len(all_pads))[:9]
    sites = [all_pads[i] for i in pick]
    sites += [(rng.uniform(40, DW - 40), HZ + rng.uniform(1, 4), rng.uniform(1.0, 1.6), 1.3) for _ in range(5)]
    wt = lambda s, w: w / (1 + s / 12)
    wsum = sum(wt(s, w) for (_, _, s, w) in sites)
    B = []                                          # (x, y, s)
    n_conv = int(n_balloons * .86)
    for (x, y, s0, w) in sites:
        n = max(3, int(n_conv * wt(s0, w) / wsum))
        dx, dy = docks[rng.integers(len(docks))]
        x1, y1, s1, tt = swarm.convoy(cam, (d(x), d(y), d(s0)), (d(dx), d(dy), d(CS)), n, rng,
                                      spread=rng.uniform(2.5, 5), rise=rng.uniform(.6, .85),
                                      early=rng.uniform(.15, .35), power=rng.uniform(.65, 1.0))
        B += [(a, b, s / S) for a, b, s in zip(x1, y1, s1)]
    x1, y1, s1, _ = swarm.cloud(cam, (d(CX), d(CY + 25), d(CS * .85)), n_balloons - n_conv, rng, sigma=(90, 55), depth=.2)
    B += [(a, b, s / S) for a, b, s in zip(x1, y1, s1)]
    B = [(x, y, s * float(np.exp(rng.normal(0, .15))), int(rng.integers(len(fleet)))) for (x, y, s) in B
         if -200 * S < x < W + 200 * S and y < d(700) and s < 60]
    bx0, by0, bx1, by1 = (d(CX) + cinfo['box'][0], d(CY) + cinfo['box'][1], d(CX) + cinfo['box'][2], d(CY) + cinfo['box'][3])
    B = [b for b in B if not (bx0 < b[0] < bx1 and by0 < b[1] < by1 and b[2] > CS * 1.3
                              and rng.random() > (.25 if b[2] < 5 else 0.0))]
    heroes = [(385, 372, 120, 1.0, 'logs'), (735, 468, 62, 1.0, 'logs'), (1420, 505, 44, .9, 'logs')]

    def draw_balloon(x, y, s, i):
        D = d(s)
        if D < 2.2:
            c.splat(x, y, max(.55, D * .42), mean_col[i % len(fleet)] * (1.4 + D * .3), light_gain=.3)
            return
        hz = .5 * math.exp(-s / 6)
        c.stamp(fleet.get(i, D), x, y, haze=hz, haze_col=HAZE,
                emit_gain=1 + 1.3 * math.exp(-s / 3.5), light_gain=.8)

    for (x, y, s, i) in B:
        layers.append((s, None, (lambda x=x, y=y, s=s, i=i: draw_balloon(x, y, s, i))))

    def moored():
        for (px, py, k) in pads:
            if k < 3:
                continue
            i = int(rng.integers(len(fleet)))
            c.stamp(fleet.get(i, d(k)), d(px), d(py - 1.08 * k), haze=.5 * math.exp(-k / 6), haze_col=HAZE)
    layers.append((22.5, 'moored balloons', moored))

    for (x, y, D, gl, pay) in heroes:
        st = balloon.Style.random(rng, glow=gl, payload=pay)

        def hero(x=x, y=y, D=D, st=st):
            c.stamp(balloon.balloon(d(D), st, rng, light_from=-.3), d(x), d(y))
        layers.append((D, 'hero', hero))

    # ---------------------------------------------------------- paint
    log(f'{len(B)} balloons; painting {len(layers)} layers')
    for key, name, fn in sorted(layers, key=lambda l: l[0]):
        if parts and name and name not in parts:
            continue
        fn()
        if name and name not in ('hero', 'mist', 'valley ground'):
            log(name)
    img = c.finish(bg, ambient=(.085, .095, .15),
                   light=((d(3), .8), (d(14), 1.6), (d(60), 2.6), (d(200), 3.0)),
                   bloom=((d(1.1), .30), (d(5), .22), (d(20), .16), (d(75), .10)))
    log('lit')
    if style == 'clean':
        return tonemap(img, exposure, grain=.012, vignette=.30, rng=rng)
    from .handdrawn import stylize
    return stylize(tonemap(img, exposure, vignette=.22), rng, log=log)
