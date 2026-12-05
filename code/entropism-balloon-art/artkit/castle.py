"""The floating city: a timber castle hung beneath a raft of giant envelopes,
each fed by a burner tower. Tiered hull below the main deck, piers with
cranes, hanging stores, and an unfinished scaffolded wing with a new
envelope going up -- it is always being built larger.

    spr, info = castle(U, rng)      # U = castle width in px

Reusable pieces: tower(), hall(), tier(), pier(), windows().
"""
import math
import numpy as np
from .core import Canvas, Tile, shade, mix, jitter, F32
from . import lumber, fire, balloon, camp
from .lumber import TIMBER, TIMBER_OLD, TIMBER_NEW, planked_quad

LAMPS = [(255, 190, 90), (255, 150, 60), (255, 215, 140), (255, 120, 40)]
DARKWIN = (24, 16, 14)


def windows(t, x0, y0, x1, y1, rng, size, gap=None, lit=.55):
    """Grid of small windows in the box; a fraction are lit."""
    gap = gap or size * 2.4
    nx, ny = int((x1 - x0) / gap), int((y1 - y0) / (gap * 1.25))
    if nx < 1 or ny < 1:
        return
    ox, oy = (x1 - x0 - (nx - 1) * gap) / 2, (y1 - y0 - (ny - 1) * gap * 1.25) / 2
    for i in range(nx):
        for j in range(ny):
            if rng.random() < .15:
                continue
            x, y = x0 + ox + i * gap, y0 + oy + j * gap * 1.25
            on = rng.random() < lit
            t.rect(x - size / 2, y - size * .7, x + size / 2, y + size * .7,
                   DARKWIN, emit=LAMPS[rng.integers(len(LAMPS))] if on else None)


def tower(t, x, base, w, h, rng, col=TIMBER, roof='cone', win=None, lit=.55):
    """Timber tower centred at x, standing on `base`. Returns the top (x, y)."""
    win = win or max(1.0, w * .12)
    top = base - h
    tw = w * rng.uniform(.84, .96)
    planked_quad(t, (x - tw / 2, top), (x + tw / 2, top), (x + w / 2, base), (x - w / 2, base),
                 col, rng, n=max(3, w / max(1.2, win * 1.3)))
    # round shading: darker right edge
    t.poly([(x + tw * .22, top), (x + tw / 2, top), (x + w / 2, base), (x + w * .22, base)], (0, 0, 0, 70))
    nb = max(1, int(h / (w * 1.1)))
    for k in range(1, nb + 1):
        yy = base - h * k / (nb + .3)
        ww = w / 2 + (tw - w) / 2 * (k / (nb + .3))
        t.line([(x - ww, yy), (x + ww, yy)], shade(col, .55), max(.6, w * .06))
    windows(t, x - tw * .42, top + w * .25, x + tw * .42, base - w * .1, rng, win, lit=lit)
    if roof == 'none':
        return (x, top)
    gw = tw * .68
    t.rect(x - gw, top - w * .05, x + gw, top + w * .16, shade(col, .8))          # gallery
    t.line([(x - gw, top - w * .05), (x + gw, top - w * .05)], shade(col, 1.25), max(.6, w * .05))
    for s in (-1, 1):
        t.line([(x + s * gw, top + w * .16), (x + s * tw * .5, top + w * .45)], shade(col, .6), max(.6, w * .05))
    if roof == 'cone':
        rh = w * rng.uniform(1.1, 1.9)
        t.poly([(x - gw * 1.05, top - w * .05), (x, top - rh), (x + gw * 1.05, top - w * .05)], shade(col, .5))
        t.poly([(x, top - rh), (x + gw * 1.05, top - w * .05), (x + gw * .2, top - w * .05)], (0, 0, 0, 60))
        t.line([(x, top - rh), (x, top - rh - w * .5)], shade(col, .5), max(.5, w * .04))
        return (x, top - rh)
    if roof == 'pitch':
        rh = w * .6
        t.poly([(x - gw * 1.1, top - w * .05), (x - gw * .1, top - rh), (x + gw * .1, top - rh),
                (x + gw * 1.1, top - w * .05)], shade(col, .5))
        return (x, top - rh)
    if roof == 'cren':
        n = max(3, int(gw * 2 / max(1.5, w * .16)))
        for i in range(0, n, 2):
            xx = x - gw + 2 * gw * i / n
            t.rect(xx, top - w * .2, xx + 2 * gw / n, top - w * .04, shade(col, .9))
        return (x, top - w * .2)
    if roof == 'brazier':                                                          # burner head
        t.poly([(x - gw * .7, top - w * .05), (x - gw * .45, top - w * .5), (x + gw * .45, top - w * .5),
                (x + gw * .7, top - w * .05)], camp.IRON)
        t.ellipse(x, top - w * .5, gw * .45, gw * .16, (120, 50, 20), emit=(255, 150, 50))
        return (x, top - w * .5)
    return (x, top)


def hall(t, x0, x1, base, h, rng, col=TIMBER, win=None, lit=.6):
    """Gabled house/hall between x0 and x1."""
    w = x1 - x0
    win = win or max(1.0, min(w, h) * .14)
    planked_quad(t, (x0, base - h), (x1, base - h), (x1, base), (x0, base), col, rng,
                 n=max(2, w / max(1.2, win * 1.4)))
    windows(t, x0 + win, base - h + win, x1 - win, base - win * .5, rng, win, lit=lit)
    rh = min(w * .45, h * .9) * rng.uniform(.7, 1.1)
    if rng.random() < .5:
        t.poly([(x0 - w * .06, base - h), ((x0 + x1) / 2, base - h - rh), (x1 + w * .06, base - h)], shade(col, .5))
    else:
        t.poly([(x0 - w * .06, base - h), (x0 + w * .2, base - h - rh * .7), (x1 - w * .2, base - h - rh * .7),
                (x1 + w * .06, base - h)], shade(col, .5))
    if rng.random() < .35:                                                         # chimney
        cx = x0 + w * rng.uniform(.2, .8)
        t.rect(cx - win * .5, base - h - rh * 1.2, cx + win * .5, base - h - rh * .3, shade(col, .45))
        return (cx, base - h - rh * 1.2)
    return None


def tier(t, x0, x1, y0, y1, inset, rng, col=TIMBER_OLD, win=1.5, arches=0, lit=.5):
    """One storey of the hanging hull: a trapezoid narrower at the bottom,
    planked, ribbed, windowed, with trusses under it."""
    h = y1 - y0
    planked_quad(t, (x0, y0), (x1, y0), (x1 - inset, y1), (x0 + inset, y1), col, rng, n=max(3, h / (win * 1.6)),
                 vertical=False, var=.14)
    nr = max(4, int((x1 - x0) / (h * .55)))
    for i in range(nr + 1):
        f = i / nr
        xa, xb = x0 + (x1 - x0) * f, x0 + inset + (x1 - x0 - 2 * inset) * f
        t.line([(xa, y0), (xb, y1)], shade(col, .55), max(.6, win * .5))
    t.line([(x0 - win, y0), (x1 + win, y0)], shade(col, 1.35), max(.8, win * .9))          # deck edge
    windows(t, x0 + inset + win, y0 + h * .2, x1 - inset - win, y1 - h * .12, rng, win, lit=lit)
    for k in range(arches):                                                                 # glowing hangar mouths
        ax = x0 + inset + (x1 - x0 - 2 * inset) * (k + .5) / arches + rng.uniform(-.01, .01) * (x1 - x0)
        aw, ah = h * .13, h * .34
        e = (200, 84, 24) if rng.random() < .7 else (255, 150, 50)
        t.rect(ax - aw, y1 - ah, ax + aw, y1 - h * .08, (70, 28, 10), emit=e)
        t.ellipse(ax, y1 - ah, aw, aw, (70, 28, 10), emit=e)
        t.line([(ax, y1 - ah - aw), (ax, y1 - h * .08)], (40, 18, 8), max(.5, win * .35))
    # underside truss
    n = max(4, int((x1 - x0 - 2 * inset) / (h * .5)))
    xs = [x0 + inset + (x1 - x0 - 2 * inset) * i / n for i in range(n + 1)]
    for i in range(n):
        t.line([(xs[i], y1), ((xs[i] + xs[i + 1]) / 2, y1 + h * .22), (xs[i + 1], y1)], shade(col, .7), max(.6, win * .45))


def pier(t, xa, xb, y, rng, U, col=TIMBER, crane=True, hull_y=None):
    """Jetty from the hull (xa) out to its tip (xb): deck, truss, stays, lamps."""
    s = 1 if xb > xa else -1
    L = abs(xb - xa)
    th = max(1.0, U * .0035)
    n = max(3, int(L / (U * .012)))
    for i in range(n):
        f0, f1 = i / n, (i + 1) / n
        d = U * .02 * (1 - f0) + U * .004
        t.line([(xa + s * L * f0, y), (xa + s * L * (f0 + f1) / 2, y + d), (xa + s * L * f1, y)], shade(col, .65), th * .6)
    t.line([(xa, y), (xb, y)], shade(col, 1.25), th * 1.4)
    t.line([(xa, y - th * 2.2), (xb, y - th * 2.2)], shade(col, .8), th * .45)
    hy = (hull_y if hull_y is not None else y - L * .45)
    for f in (.45, .8, 1.0):
        t.line([(xa + s * L * f, y), (xa - s * L * .05, hy)], camp.CABLE, th * .35)
    for i in range(n + 1):
        if i % 2 == 0:
            camp.lantern(t, xa + s * L * i / n, y - th * 3.2, max(.7, th * .5), LAMPS[rng.integers(4)])
    pts = {'tip': (xb, y)}
    if crane:
        h = U * rng.uniform(.035, .05)
        d = camp.derrick(t, xb - s * L * .12, y, h, rng, flip=s, load=rng.random() < .8, col=TIMBER_NEW)
        pts['crane'] = d['tip']
    return pts


def castle(U, rng, n_aux=30, wing=True):
    """Render the whole city. Returns (Sprite anchored at the middle of the
    main deck, info) where info['docks'] are arrival points relative to the
    anchor and info['size'] = (w, h)."""
    U = float(U)
    ox, oy = .17 * U, .015 * U
    W, H = int(1.36 * U), int(1.34 * U)
    c = Canvas(W, H)
    ss = 2 if U > 500 else 3

    def X(x): return ox + x * U
    def Y(y): return oy + y * U
    def P(x, y): return (X(x), Y(y))

    DECK = .72
    win = max(1.0, U * .0032)
    main = [(.50, .31, .36), (.265, .375, .235), (.74, .37, .245), (.095, .455, .14), (.905, .45, .145)]
    back = [(.385, .20, .20), (.625, .19, .21), (.17, .30, .15), (.845, .29, .155), (.5, .105, .17),
            (.025, .37, .09), (.975, .36, .095), (.29, .11, .12), (.71, .10, .12)]
    mouth = lambda e: e[1] + .7 * e[2]

    # ---- 1. far towers and spires, glimpsed between the envelopes
    t = Tile(W, H, ss)
    for _ in range(26):
        x = rng.uniform(.08, .92)
        h = rng.uniform(.10, .30) * (1 - .5 * abs(x - .5))
        tower(t, X(x), Y(DECK), U * rng.uniform(.016, .032), U * h, rng, shade(TIMBER_OLD, .8),
              roof=rng.choice(['cone', 'cone', 'pitch', 'cren']), win=win * .8, lit=.4)
    c.stamp(t.sprite(0, 0), 0, 0, dim=.75, emit_gain=.6)

    # ---- 2. back envelopes
    def env_style(i, big=False):
        if big:
            return balloon.Style(palette=[(176, 34, 30), (232, 176, 66), (150, 30, 40), (240, 214, 150)],
                                 pattern='gores', gores=18, glow=1.0, wear=.25)
        if rng.random() < .55:
            return balloon.Style(palette=balloon.CANVAS, pattern='patch', gores=int(rng.integers(10, 15)),
                                 bands=5, glow=rng.uniform(.55, 1), wear=.8)
        st = balloon.Style.random(rng, glow=rng.uniform(.6, 1))
        st.gores, st.wear = int(rng.integers(11, 16)), .5
        st.pattern = rng.choice(['gores', 'spiral', 'zigzag', 'belt', 'bands'])
        return st

    for (ex, ey, eD) in back:
        st = env_style(0)
        st.glow *= .75
        c.stamp(balloon.envelope_sprite(eD * U, st, rng), X(ex), Y(ey), dim=.7, emit_gain=.6, light_gain=.6)

    # ---- 3. rigging for the main envelopes (emerges from behind them)
    t = Tile(W, H, ss)
    for (ex, ey, eD) in main + back[:4]:
        for k in range(9):
            f = (k / 8) * 2 - 1
            yy = ey + eD * rng.uniform(.12, .42)
            rr = float(balloon.profile((yy - ey) / eD + .5)) * eD
            t.line([P(ex + f * rr * .98, yy), P(ex + f * eD * .55 + rng.uniform(-.01, .01), DECK)],
                   (36, 30, 28), max(.5, U * .0011))
    c.stamp(t.sprite(0, 0), 0, 0)

    # ---- 4. main envelopes, outermost first, the great one last
    for i in (3, 4, 1, 2, 0):
        ex, ey, eD = main[i]
        st = env_style(i, big=(i == 0))
        if i in (1, 2):
            st = balloon.Style(palette=[(214, 150, 50), (120, 36, 40), (232, 208, 160)],
                               pattern='zigzag' if i == 1 else 'spiral', gores=14, bands=7, glow=.95,
                               wear=.35, twist=2.5)
        c.stamp(balloon.envelope_sprite(eD * U, st, rng), X(ex), Y(ey))

    # ---- 5. the city
    t = Tile(W, H, ss)
    chimneys, fires = [], []
    # hull tiers (bottom first)
    tiers = [(.40, .60, .93, 1.00, .05, 1), (.29, .71, .87, .93, .06, 3), (.16, .84, .80, .87, .06, 5),
             (.06, .94, DECK, .80, .05, 8)]
    # dangling chains, ladders, hanging stores
    for _ in range(46):
        x = rng.uniform(.1, .9)
        y0 = 1.0 - abs(x - .5) * .45
        L = rng.uniform(.02, .16) * (1.2 - abs(x - .5))
        t.line([P(x, y0 - .02), P(x + rng.uniform(-.004, .004), y0 + L)], camp.CABLE, max(.5, U * .001))
        r = rng.random()
        if r < .3:
            camp.lantern(t, X(x), Y(y0 + L), max(.8, U * .0022), LAMPS[rng.integers(4)])
        elif r < .5:
            lumber.log_bundle(t, X(x), Y(y0 + L + .006), U * .03, U * .0028, rng, n=5)
    # the keel pod: an under-furnace that vents downwards
    t.poly([P(.47, 1.0), P(.53, 1.0), P(.515, 1.065), P(.485, 1.065)], camp.IRON)
    t.rect(X(.487), Y(1.02), X(.513), Y(1.05), (90, 30, 8), emit=(255, 150, 50))
    t.ellipse(X(.5), Y(1.068), U * .014, U * .005, (120, 50, 20), emit=(255, 170, 70))
    fires.append((.5, 1.07, .03, 'down'))
    for (x0, x1, y0, y1, ins, ar) in tiers:
        tier(t, X(x0), X(x1), Y(y0), Y(y1), ins * U, rng, win=win, arches=ar)
    # piers
    docks = []
    for (xa, xb, y, cr) in [(.10, -.12, .80, True), (.90, 1.03, .80, False), (.22, .06, .87, True),
                            (.78, .95, .87, True), (.35, .25, .93, True), (.65, .76, .93, True),
                            (.06, -.05, DECK, False), (.94, 1.0, DECK, False)]:
        p = pier(t, X(xa), X(xb), Y(y), rng, U, crane=cr, hull_y=Y(y - .07))
        docks.append(p['tip'])
    # main-deck buildings: tall towers behind, then burner towers, then houses
    for _ in range(16):
        x = rng.uniform(.09, .91)
        if any(abs(x - e[0]) < e[2] * .2 for e in main):
            continue
        gap_h = min([.36] + [DECK - (mouth(e) - .05) for e in main if abs(x - e[0]) < e[2] * .34])
        h = rng.uniform(.08, max(.09, gap_h - .03))
        tp = tower(t, X(x), Y(DECK), U * rng.uniform(.02, .036), U * h, rng, jitter(TIMBER, rng, .2),
                   roof=rng.choice(['cone', 'cone', 'pitch', 'cren']), win=win)
    burner_tops = []
    for i, (ex, ey, eD) in enumerate(main):
        top_y = mouth((ex, ey, eD)) + .05 * eD + .01
        w = eD * (.26 if i else .30)
        if i == 0:                                              # the keep: great hall + twin turrets
            hw = .15
            planked_quad(t, P(.5 - hw, DECK - .075), P(.5 + hw, DECK - .075), P(.5 + hw, DECK), P(.5 - hw, DECK),
                         TIMBER, rng, n=40)
            windows(t, X(.5 - hw + .01), Y(DECK - .068), X(.5 + hw - .01), Y(DECK - .008), rng, win, lit=.7)
            for s in (-1, 1):
                tower(t, X(.5 + s * hw), Y(DECK), U * .034, U * .13, rng, TIMBER, roof='cone', win=win)
                tower(t, X(.5 + s * hw * .55), Y(DECK), U * .026, U * .105, rng, TIMBER, roof='cren', win=win)
            for k in range(11):                                 # battlements
                xx = .5 - hw + 2 * hw * k / 11
                t.rect(X(xx), Y(DECK - .083), X(xx + hw / 11), Y(DECK - .074), shade(TIMBER, .9))
        tp = tower(t, X(ex), Y(DECK), U * w, U * (DECK - top_y), rng, mix(TIMBER, TIMBER_OLD, .4),
                   roof='brazier', win=win)
        burner_tops.append((tp[0], tp[1], eD))
        if i == 0:                                              # great furnace gate
            gw, gh = .028, .05
            t.rect(X(.5 - gw), Y(DECK - gh), X(.5 + gw), Y(DECK), (90, 30, 8), emit=(255, 150, 50))
            t.ellipse(X(.5), Y(DECK - gh), U * gw, U * gw, (90, 30, 8), emit=(255, 150, 50))
            for k in range(1, 5):
                xx = .5 - gw + 2 * gw * k / 5
                t.line([P(xx, DECK - gh - gw * .8), P(xx, DECK)], (30, 14, 8), max(.6, U * .0016))
    x = .065
    while x < .93:                                              # front row of houses
        w = rng.uniform(.014, .04)
        h = rng.uniform(.016, .05)
        ch = hall(t, X(x), X(x + w), Y(DECK), U * h, rng, jitter(mix(TIMBER, TIMBER_NEW, rng.uniform(0, .5)), rng, .15),
                  win=win)
        if ch:
            chimneys.append(ch)
        x += w * rng.uniform(.7, 1.05)
    # the unfinished wing: fresh scaffolding, cranes, a new envelope going up
    if wing:
        lumber.scaffold(t, X(.93), Y(.47), X(1.10), Y(.80), rng, U * .019, col=TIMBER_NEW,
                        width=max(.7, U * .0016), fill=.35)
        lumber.scaffold(t, X(.86), Y(.80), X(1.0), Y(.90), rng, U * .017, col=TIMBER_NEW,
                        width=max(.7, U * .0014), fill=.4)
        planked_quad(t, P(.94, DECK - .004), P(1.07, DECK - .004), P(1.07, DECK + .006), P(.94, DECK + .006),
                     TIMBER_NEW, rng, n=20)
        camp.derrick(t, X(1.03), Y(DECK - .004), U * .11, rng, flip=1, col=TIMBER_NEW)
        camp.derrick(t, X(.975), Y(.56), U * .07, rng, flip=-1, col=TIMBER_NEW)
        for k in range(5):
            lumber.log_stack(t, X(.95 + k * .022), Y(DECK - .005), U * .02, U * .0022, 3, rng)
        lumber.scaffold(t, X(-.06), Y(.60), X(.06), Y(DECK), rng, U * .02, col=TIMBER_NEW,
                        width=max(.7, U * .0015), fill=.45)
    # aux balloons' tethers
    aux = []
    for _ in range(n_aux):
        s = rng.choice([-1, 1])
        ax = .5 + s * rng.uniform(.43, .66)
        ay = rng.uniform(.48, .9)
        aD = rng.uniform(.03, .062)
        hx = .5 + s * min(.47, abs(ax - .5) - rng.uniform(.03, .1))
        hy = min(1.0, ay + rng.uniform(.1, .2))
        t.line([P(ax, ay + aD * .7), P(hx, hy)], (36, 30, 28), max(.5, U * .001))
        aux.append((ax, ay, aD))
    if wing:
        t.line([P(1.06, .44 + .07), P(1.03, DECK)], (36, 30, 28), max(.5, U * .001))
        t.line([P(1.06, .44 + .07), P(1.09, DECK)], (36, 30, 28), max(.5, U * .001))
    c.stamp(t.sprite(0, 0), 0, 0)

    # ---- 6. fire
    for (bx, by, eD) in burner_tops:
        fw, fh = eD * U * .16, eD * U * .34
        c.stamp(fire.jet(fw, fh, rng, heat=1.15), bx, by + fh * .04, emit_gain=1.5, light_gain=1.5)
        fire.embers(c, bx, by, fw * .5, fh * .8, 14, rng, size=max(.6, U * .0012))
    gf = fire.flame(U * .05, U * .06, rng, tongues=4)
    c.stamp(gf, X(.5), Y(DECK), emit_gain=1.2)
    for (fx, fy, fs, _) in fires:
        fl = fire.flame(U * fs, U * fs * 2.2, rng, tongues=3)
        fl = type(fl)(fl.rgb[::-1], fl.a[::-1], fl.emit[::-1], fl.ax, 0)
        c.stamp(fl, X(fx), Y(fy), emit_gain=1.0)

    # ---- 7. aux balloons, the new envelope, smoke
    for (ax, ay, aD) in aux:
        st = env_style(0) if rng.random() < .45 else balloon.Style.random(rng, glow=rng.uniform(.5, 1))
        c.stamp(balloon.envelope_sprite(aD * U, st, rng, ss=3), X(ax), Y(ay))
    if wing:
        st = balloon.Style(palette=balloon.CANVAS, pattern='patch', gores=11, bands=5, glow=.4, wear=.5)
        c.stamp(balloon.envelope_sprite(.1 * U, st, rng, ss=3), X(1.06), Y(.44))
    for (cx_, cy_) in chimneys[::2]:
        sw = U * rng.uniform(.03, .06)
        c.stamp(fire.smoke(sw, sw * 2.6, rng, drift=rng.uniform(-.6, -.1), density=.45), cx_, cy_, opacity=.8)

    info = {'docks': [(x - X(.5), y - Y(DECK)) for (x, y) in docks],
            'size': (W, H), 'unit': U,
            'box': (X(0) - X(.5), Y(0) - Y(DECK), X(1) - X(.5), Y(1.07) - Y(DECK))}
    return c.to_sprite(X(.5), Y(DECK)), info
