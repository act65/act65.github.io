"""Logging-camp infrastructure, drawn on a core.Tile.

Each function takes pixel coordinates (x = centre, base_y = ground line) and
returns a dict of named points (e.g. 'fire', 'smoke', 'top') so the caller can
add flames, smoke and light from artkit.fire.
"""
import math
from .core import shade, mix, jitter
from . import lumber
from .lumber import TIMBER, TIMBER_OLD, TIMBER_NEW, planked_quad

IRON = (52, 50, 56)
RUST = (96, 52, 34)
LAMP = (255, 190, 90)
EMBER = (255, 120, 30)
CABLE = (26, 24, 26)


def lantern(t, x, y, r, col=LAMP):
    t.ellipse(x, y, r, r * 1.2, None, emit=col)


def worker(t, x, base_y, h, rng, lamp=True, col=(22, 18, 18)):
    """A tiny figure for scale; carries a lantern."""
    s = rng.choice([-1, 1])
    t.line([(x - h * .09, base_y), (x, base_y - h * .45)], col, max(.6, h * .09))
    t.line([(x + h * .1, base_y), (x, base_y - h * .45)], col, max(.6, h * .09))
    t.line([(x, base_y - h * .45), (x + s * h * .03, base_y - h * .8)], col, max(.8, h * .17))
    t.ellipse(x + s * h * .04, base_y - h * .9, h * .08, h * .09, col)
    t.line([(x, base_y - h * .72), (x + s * h * .22, base_y - h * .5)], col, max(.5, h * .07))
    if lamp:
        lantern(t, x + s * h * .24, base_y - h * .44, max(.7, h * .06))
    return {'lamp': (x + s * h * .24, base_y - h * .44)}


def lantern_post(t, x, base_y, h, rng):
    t.line([(x, base_y), (x, base_y - h)], shade(TIMBER_OLD, .8), max(.8, h * .05))
    t.line([(x, base_y - h), (x + h * .16, base_y - h)], shade(TIMBER_OLD, .8), max(.6, h * .04))
    lantern(t, x + h * .16, base_y - h * .9, max(.8, h * .06))
    return {'lamp': (x + h * .16, base_y - h * .9)}


def spar_tree(t, x, base_y, h, rng, skyline=None, guys=5):
    """High-lead logging spar: a topped tree rigged with guy lines and blocks.
    skyline=(x2, y2) runs a cable off to a far anchor, with a log in transit."""
    top = base_y - h
    for i in range(guys):
        gx = x + (i - (guys - 1) / 2) * h * rng.uniform(.3, .42)
        t.line([(x, top + h * .06), (gx, base_y)], CABLE, max(.5, h * .004))
    if skyline:
        x2, y2 = skyline
        t.line([(x, top + h * .1), (x2, y2)], CABLE, max(.6, h * .006))
        f = rng.uniform(.3, .6)
        cx, cy = x + (x2 - x) * f, top + h * .1 + (y2 - top - h * .1) * f
        t.rect(cx - h * .02, cy - h * .008, cx + h * .02, cy + h * .012, IRON)
        t.line([(cx, cy), (cx, cy + h * .12)], CABLE, max(.5, h * .004))
        lumber.log_side(t, cx - h * .11, cy + h * .14, cx + h * .11, cy + h * .12, h * .014, rng)
    n = 8
    for k in range(n):                       # tapered pole
        f0, f1 = k / n, (k + 1) / n
        w = h * (.034 - .016 * f0)
        t.line([(x, base_y - h * f0), (x, base_y - h * f1 - 1)], jitter(lumber.BARK, rng, .15), max(1, w))
    for f in (.9, .82, .6):
        t.rect(x - h * .016, base_y - h * f, x + h * .016, base_y - h * f + h * .012, IRON)
    for _ in range(3):                       # stubs of limbed branches
        f = rng.uniform(.3, .8)
        s = rng.choice([-1, 1])
        t.line([(x, base_y - h * f), (x + s * h * .03, base_y - h * f - h * .01)], lumber.BARK, max(.6, h * .008))
    lantern(t, x, top - h * .012, max(.8, h * .012))
    return {'top': (x, top)}


def derrick(t, x, base_y, h, rng, flip=1, load=True, col=TIMBER):
    """Timber stiff-leg derrick: mast, boom, tackle, a hanging log bundle."""
    top = base_y - h
    for s in (-1, 1):
        t.line([(x + s * h * .16, base_y), (x, top)], shade(col, .7), max(1, h * .028))
    for f in (.25, .5, .72):
        ww = h * .16 * (1 - f)
        t.line([(x - ww, base_y - h * f), (x + ww, base_y - h * f)], shade(col, .6), max(.8, h * .018))
    t.line([(x, base_y), (x, top)], col, max(1, h * .035))
    bx, by = x + flip * h * .62, top - h * .12 + h * .3
    bx, by = x + flip * h * .7, base_y - h * .95
    t.line([(x, base_y - h * .22), (bx, by)], shade(col, 1.15), max(1, h * .03))
    t.line([(x, top), (bx, by)], CABLE, max(.5, h * .006))
    t.line([(x, top), (x - flip * h * .5, base_y)], CABLE, max(.5, h * .006))
    hook_y = by + h * rng.uniform(.3, .5)
    t.line([(bx, by), (bx, hook_y)], CABLE, max(.5, h * .006))
    if load:
        L, r = h * .34, h * .022
        t.line([(bx, hook_y), (bx - L * .28, hook_y + h * .06)], CABLE, max(.5, h * .005))
        t.line([(bx, hook_y), (bx + L * .28, hook_y + h * .06)], CABLE, max(.5, h * .005))
        lumber.log_bundle(t, bx, hook_y + h * .1, L, r, rng, n=5)
    lantern(t, x, top - h * .015, max(.8, h * .014))
    return {'top': (x, top), 'tip': (bx, by)}


def sawmill(t, x, base_y, w, rng):
    """Open-sided mill shed with a glowing interior, a saw, a log ramp and stack."""
    h = w * .34
    x0, x1 = x - w / 2, x + w / 2
    wall_top = base_y - h * .62
    planked_quad(t, (x0, wall_top), (x1, wall_top), (x1, base_y), (x0, base_y), TIMBER_OLD, rng, n=w / (h * .09))
    # open bays, lit from inside
    nb = 3
    for i in range(nb):
        bx0 = x0 + w * (.07 + i * .30)
        t.rect(bx0, wall_top + h * .12, bx0 + w * .24, base_y, (60, 26, 10), emit=mix((210, 110, 36), (190, 70, 18), i / nb))
        for px in (bx0, bx0 + w * .24):
            t.line([(px, wall_top), (px, base_y)], shade(TIMBER_OLD, .5), max(1, w * .012))
    # the saw, silhouetted in the middle bay
    sx, sy, sr = x0 + w * .49, base_y - h * .2, h * .2
    t.ellipse(sx, sy, sr, sr, (18, 14, 12))
    for k in range(14):
        a = k / 14 * 6.283
        t.poly([(sx + math.cos(a) * sr, sy + math.sin(a) * sr),
                (sx + math.cos(a + .25) * sr * 1.18, sy + math.sin(a + .25) * sr * 1.18),
                (sx + math.cos(a + .4) * sr, sy + math.sin(a + .4) * sr)], (18, 14, 12))
    t.rect(sx - w * .14, sy + sr * .5, sx + w * .14, sy + sr * .5 + h * .05, (18, 14, 12))
    # roof
    ridge = base_y - h
    t.poly([(x0 - w * .03, wall_top), (x0 + w * .12, ridge), (x1 - w * .12, ridge), (x1 + w * .03, wall_top)],
           shade(TIMBER_OLD, .62))
    for k in range(int(w / (h * .12))):
        f = k / max(1, int(w / (h * .12)))
        t.line([(x0 + w * .12 + (w * .76) * f, ridge), (x0 - w * .03 + (w * 1.06) * f, wall_top)],
               shade(TIMBER_OLD, .5), max(.5, w * .004))
    # chimney
    cxx = x1 - w * .2
    t.rect(cxx - w * .018, ridge - h * .55, cxx + w * .018, ridge + h * .1, IRON)
    t.ellipse(cxx, ridge - h * .55, w * .014, w * .008, None, emit=EMBER)
    # log ramp + deck on the left, sawn planks on the right
    t.line([(x0 - w * .3, base_y), (x0 + w * .02, base_y - h * .28)], TIMBER, max(1, w * .012))
    lumber.log_side(t, x0 - w * .22, base_y - h * .12, x0 - w * .04, base_y - h * .28, h * .05, rng)
    for j in range(4):
        t.rect(x1 + w * .04, base_y - h * (.06 + j * .07), x1 + w * .26, base_y - h * (.01 + j * .07),
               jitter(TIMBER_NEW, rng, .12))
    return {'smoke': (cxx, ridge - h * .55), 'glow': (x, base_y - h * .25)}


def wigwam_burner(t, x, base_y, h, rng):
    """Teepee waste burner: a steel cone with a glowing spark-arrestor dome."""
    w0, w1 = h * .42, h * .13
    top = base_y - h
    n = 9
    for k in range(n):
        f0, f1 = k / n, (k + 1) / n
        c = shade(RUST, .45 + .9 * math.sin(math.pi * (f0 + .5 / n)) ** 1.2 * rng.uniform(.85, 1.1))
        t.poly([(x - w0 + 2 * w0 * f0, base_y), (x - w0 + 2 * w0 * f1 + .5, base_y),
                (x - w1 + 2 * w1 * f1 + .5, top), (x - w1 + 2 * w1 * f0, top)], c)
    for f in (.3, .6, .85):
        ww = w0 + (w1 - w0) * f
        t.line([(x - ww, base_y - h * f), (x + ww, base_y - h * f)], shade(RUST, .4), max(.5, h * .01))
    # glowing mesh dome
    t.ellipse(x, top, w1, w1 * .75, (120, 50, 20), emit=(255, 110, 30))
    t.rect(x - w1, top, x + w1, top + w1 * .3, shade(RUST, .5))
    for k in range(5):
        xx = x - w1 + 2 * w1 * (k + .5) / 5
        t.line([(xx, top - w1 * .7), (xx, top)], (60, 26, 14, 140), max(.4, h * .006))
    # feed door
    t.rect(x - h * .05, base_y - h * .16, x + h * .05, base_y, (80, 30, 10), emit=(255, 140, 40))
    t.line([(x + w0, base_y - h * .2), (x + w0 + h * .45, base_y - h * .5)], TIMBER_OLD, max(1, h * .02))  # conveyor
    t.line([(x + w0 + h * .45, base_y - h * .5), (x + w0 + h * .45, base_y)], TIMBER_OLD, max(1, h * .015))
    return {'fire': (x, top - w1 * .5), 'r': w1}


def donkey_engine(t, x, base_y, s, rng):
    """Steam donkey: boiler, stack, winch drum, on a log sled. s ~ its height."""
    lumber.log_side(t, x - s * .7, base_y - s * .05, x + s * .7, base_y - s * .05, s * .05, rng)
    t.rect(x - s * .6, base_y - s * .16, x + s * .6, base_y - s * .1, TIMBER_OLD)
    bx = x - s * .22
    n = 7
    for k in range(n):                      # boiler, shaded round
        f = k / n
        c = shade(IRON, .5 + 1.2 * math.sin(math.pi * (f + .5 / n)))
        t.rect(bx - s * .17 + s * .34 * f, base_y - s * .78, bx - s * .17 + s * .34 * (f + 1 / n) + .5, base_y - s * .16, c)
    t.ellipse(bx, base_y - s * .78, s * .17, s * .05, shade(IRON, 1.3))
    for f in (.3, .5, .7):
        t.line([(bx - s * .17, base_y - s * f), (bx + s * .17, base_y - s * f)], shade(IRON, .5), max(.5, s * .012))
    t.rect(bx - s * .045, base_y - s * 1.3, bx + s * .045, base_y - s * .78, shade(IRON, .8))
    t.rect(bx - s * .06, base_y - s * 1.32, bx + s * .06, base_y - s * 1.27, shade(IRON, 1.1))
    t.rect(bx - s * .07, base_y - s * .32, bx + s * .07, base_y - s * .2, (90, 30, 8), emit=(255, 130, 35))
    dx = x + s * .3                         # winch drum + frame
    t.ellipse(dx, base_y - s * .34, s * .2, s * .2, shade(IRON, .9))
    t.ellipse(dx, base_y - s * .34, s * .13, s * .13, (90, 80, 70))
    t.ellipse(dx, base_y - s * .34, s * .04, s * .04, shade(IRON, .5))
    t.line([(dx - s * .22, base_y - s * .16), (dx, base_y - s * .58), (dx + s * .22, base_y - s * .16)],
           shade(IRON, .7), max(.8, s * .03))
    return {'smoke': (bx, base_y - s * 1.32), 'fire': (bx, base_y - s * .26), 'drum': (dx, base_y - s * .34)}


def launch_tower(t, x, base_y, h, rng, w=None, col=TIMBER):
    """Timber mooring / loading tower with a platform and lanterns."""
    w = w or h * .3
    lumber.scaffold(t, x - w / 2, base_y - h, x + w / 2, base_y, rng, w / 2, col=col, width=max(.8, h * .014))
    t.rect(x - w * .85, base_y - h - h * .025, x + w * .85, base_y - h, shade(col, 1.2))
    for s in (-1, 1):
        t.line([(x + s * w * .85, base_y - h), (x + s * w * .5, base_y - h * .8)], shade(col, .8), max(.6, h * .012))
        t.line([(x + s * w * .85, base_y - h), (x + s * w * .85, base_y - h * 1.09)], shade(col, .9), max(.6, h * .01))
        lantern(t, x + s * w * .85, base_y - h * 1.1, max(.8, h * .018))
    t.line([(x - w * .85, base_y - h * 1.06), (x + w * .85, base_y - h * 1.06)], shade(col, .8), max(.5, h * .008))
    return {'top': (x, base_y - h * 1.03), 'pad': (x, base_y - h)}


def trestle(t, x0, y0, x1, y1, ground, rng, bents=8, col=TIMBER_OLD, width=1.2, lamps=True):
    """Timber trestle carrying a log flume/track from (x0,y0) to (x1,y1).
    ground: function x -> ground y."""
    for i in range(bents + 1):
        f = i / bents
        x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        g = ground(x)
        if g <= y:
            continue
        sp = (g - y) * .16 + width
        t.line([(x - sp, g), (x, y)], col, width)
        t.line([(x + sp, g), (x, y)], col, width)
        for ff in (.35, .7):
            yy = y + (g - y) * ff
            t.line([(x - sp * ff, yy), (x + sp * ff, yy)], shade(col, .8), width * .8)
        if lamps and i % 2 == 0:
            lantern(t, x, y - width * 2.5, max(.7, width * .9))
    t.line([(x0, y0), (x1, y1)], shade(col, 1.2), width * 2.2)
    t.line([(x0, y0 - width * 2), (x1, y1 - width * 2)], shade(col, .9), width)


def bonfire_logs(t, x, base_y, s, rng):
    """The wood of a bonfire (teepee of split logs + ring of stones)."""
    for k in range(7):
        a = -1 + 2 * k / 6
        lumber.log_side(t, x + a * s * .55, base_y, x + a * s * .08, base_y - s * .62, s * .07, rng, cap=False,
                        bark=(40, 22, 14))
    for k in range(9):
        a = -1 + 2 * k / 8
        t.ellipse(x + a * s * .62, base_y + s * .03 * (1 - a * a), s * .07, s * .05, jitter((70, 66, 66), rng, .2))
    return {'fire': (x, base_y - s * .1)}


def tent(t, x, base_y, w, rng, lit=True):
    h = w * .62
    t.poly([(x - w / 2, base_y), (x, base_y - h), (x + w / 2, base_y)], (120, 104, 80),
           emit=(120, 70, 28) if lit else None)
    t.poly([(x - w * .1, base_y), (x, base_y - h * .7), (x + w * .1, base_y)], (60, 40, 24),
           emit=(255, 170, 70) if lit else None)
    t.line([(x, base_y - h), (x, base_y - h * 1.12)], TIMBER_OLD, max(.5, w * .02))
