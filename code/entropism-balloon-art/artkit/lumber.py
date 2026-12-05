"""Lumber: logs, piles, bundles, stumps, trees, planked timber.
All functions draw onto a core.Tile in tile-pixel coordinates."""
import math
from .core import shade, mix, jitter, ellipse_pts

BARK = (74, 50, 34)
BARK_DARK = (40, 27, 19)
WOOD = (214, 170, 112)        # freshly cut face
WOOD_OLD = (150, 112, 74)
TIMBER_OLD = (84, 60, 42)
TIMBER = (128, 94, 62)
TIMBER_NEW = (200, 160, 108)


def log_end(t, cx, cy, r, rng, wood=WOOD, bark=BARK):
    """A log seen end-on: bark rim, pale face, growth rings, a check crack."""
    t.ellipse(cx, cy, r, r, shade(bark, .8))
    w = jitter(wood, rng, .12)
    t.ellipse(cx, cy, r * .86, r * .86, w)
    if r > 2.5:
        ox, oy = rng.uniform(-.12, .12) * r, rng.uniform(-.12, .12) * r
        for k in range(max(1, min(5, int(r / 3)))):
            f = (k + 1) / (max(1, min(5, int(r / 3))) + 1)
            t.ring(cx + ox * (1 - f), cy + oy * (1 - f), r * .86 * f, r * .86 * f,
                   shade(w, .78), max(.5, r * .035))
        t.ellipse(cx + ox, cy + oy, r * .07, r * .07, shade(w, .6))
        a = rng.uniform(0, 6.28)
        t.line([(cx + ox, cy + oy), (cx + math.cos(a) * r * .8, cy + math.sin(a) * r * .8)],
               shade(w, .6), max(.5, r * .04))


def log_side(t, x0, y0, x1, y1, r, rng, bark=BARK, cap=True, wood=WOOD):
    """A log lying from (x0,y0) to (x1,y1), radius r, lit from above.
    The (x1,y1) end shows its cut face when cap=True."""
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 1e-6:
        return
    dx, dy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -dy, dx
    if ny > 0:
        nx, ny = -nx, -ny                       # normal pointing up
    bark = jitter(bark, rng, .15)
    n = max(3, int(r * 1.2))
    for k in range(n):
        f = k / (n - 1)                         # 0 top .. 1 bottom
        o = (0.5 - f) * 2 * r * .92
        c = shade(bark, 1.45 - 1.05 * f ** .8)
        t.line([(x0 + nx * o, y0 + ny * o), (x1 + nx * o, y1 + ny * o)], c, 2 * r / n + .8)
    t.ellipse(x0, y0, r * .35, r, shade(bark, .55), rot=math.atan2(dy, dx))
    if r > 2:                                   # bark furrows
        for _ in range(int(L / max(3, r) * 2.5)):
            s = rng.uniform(.03, .9)
            o = rng.uniform(-.8, .8) * r
            l = rng.uniform(.03, .1) * L
            t.line([(x0 + dx * s * L + nx * o, y0 + dy * s * L + ny * o),
                    (x0 + dx * (s * L + l) + nx * o, y0 + dy * (s * L + l) + ny * o)],
                   shade(bark, rng.choice([.55, .7, 1.3])), max(.5, r * .07))
    if cap:
        rot = math.atan2(dy, dx)
        t.ellipse(x1, y1, r * .42, r, shade(bark, .8), rot=rot)
        w = jitter(wood, rng, .1)
        t.ellipse(x1, y1, r * .34, r * .86, w, rot=rot)
        if r > 3:
            t.ring(x1, y1, r * .2, r * .52, shade(w, .78), max(.5, r * .05), rot)
            t.ellipse(x1, y1, r * .05, r * .12, shade(w, .6), rot=rot)


def log_pile(t, x, base_y, n_base, r, rng, rows=None, stakes=True):
    """Pyramid of logs seen end-on; x = left edge. Returns (width, height)."""
    rows = rows or n_base
    for row in range(rows):
        n = n_base - row
        if n <= 0:
            break
        for i in range(n):
            cx = x + r + row * r + i * 2 * r + rng.uniform(-.06, .06) * r
            cy = base_y - r - row * r * 1.74
            log_end(t, cx, cy, r * rng.uniform(.9, 1.02), rng)
    w = n_base * 2 * r
    if stakes:
        for sx in (x - r * .15, x + w + r * .15):
            t.line([(sx, base_y), (sx, base_y - r * 2.6)], shade(TIMBER_OLD, .8), max(1, r * .28))
    return w, r + (rows - 1) * r * 1.74 + r


def log_stack(t, x, base_y, length, r, rows, rng, per_row=None, skew=0.12):
    """Stack of long logs seen side-on (cut faces on the right)."""
    for row in range(rows):
        y = base_y - r - row * r * 1.8
        off = rng.uniform(-.04, .04) * length
        l = length * rng.uniform(.88, 1.0)
        log_side(t, x + off, y, x + off + l, y - skew * r, r * rng.uniform(.85, 1.0), rng)


def log_bundle(t, cx, cy, length, r, rng, n=5, straps=True):
    """A slung bundle (for cranes and balloons): pyramid of side-on logs,
    bound with two straps. Centre (cx, cy). Returns strap x positions and top y."""
    rows = [3, 2] if n >= 5 else ([2, 1] if n >= 3 else [n])
    top = cy
    for ri, cnt in enumerate(rows):
        for i in reversed(range(cnt)):          # far logs first (they sit higher)
            yy = cy + r - ri * r * 1.6 - i * r * .5
            l = length * rng.uniform(.86, 1.0)
            x0 = cx - l / 2 + rng.uniform(-.03, .03) * length
            log_side(t, x0, yy, x0 + l, yy, r, rng)
            top = min(top, yy - r)
    xs = (cx - length * .28, cx + length * .28)
    if straps:
        for sx in xs:
            t.line([(sx, top - r * .1), (sx, cy + r * 2.0)], (30, 26, 24), max(.6, r * .22))
    return xs, top


def stump(t, cx, base_y, w, h, rng, light=0.0, wood=WOOD, bark=BARK, axe=False):
    """A tree stump, base centred at (cx, base_y), top face `w` wide.
    light: -1 lit from the left .. +1 lit from the right."""
    bark = jitter(bark, rng, .15)
    rx, ry = w * .5, w * .17
    top = base_y - h
    fl = rng.uniform(1.25, 1.5)                      # root flare
    # body as vertical bark strips, shaded round
    n = max(6, int(w / 2.2))
    for k in range(n):
        f = k / (n - 1)                              # 0 left .. 1 right
        u = f * 2 - 1
        round_ = math.sqrt(max(0, 1 - u * u * .85))
        lit = .5 + .5 * (1 - abs(u - light * .7))
        c = shade(bark, (.35 + .9 * round_ * lit) * rng.uniform(.8, 1.2))
        xt = cx + u * rx
        yt = top + ry * math.sqrt(max(0, 1 - u * u))
        xb = cx + u * rx * fl + rng.uniform(-.02, .02) * w
        yb = base_y + ry * .9 * math.sqrt(max(0, 1 - u * u)) * fl * .6
        xm = cx + u * rx * (1 + (fl - 1) * .25)
        t.line([(xt, yt), (xm, top + (yb - top) * .6), (xb, yb)], c, w / n * 1.5 + .8)
    # root toes
    for _ in range(rng.integers(2, 5)):
        u = rng.uniform(-1, 1)
        x0 = cx + u * rx * fl
        t.poly([(x0 - w * .07, base_y - h * .25), (x0 + w * .07, base_y - h * .25),
                (x0 + u * w * .12 + w * .06, base_y + ry * .7), (x0 + u * w * .12 - w * .06, base_y + ry * .7)],
               shade(bark, .55 + .3 * rng.random()))
    # cut face
    wd = jitter(wood, rng, .08)
    t.ellipse(cx, top, rx, ry, shade(bark, .9))
    t.ellipse(cx, top, rx * .93, ry * .9, wd)
    ox, oy = rng.uniform(-.15, .15) * rx, rng.uniform(-.15, .15) * ry
    nr = max(2, min(9, int(w / 7)))
    for k in range(nr):
        f = (k + 1) / (nr + 1)
        t.ring(cx + ox * (1 - f), top + oy * (1 - f), rx * .93 * f, ry * .9 * f,
               shade(wd, .74 + .1 * rng.random()), max(.5, w * .012))
    t.ellipse(cx + ox, top + oy, rx * .05, ry * .05, shade(wd, .55))
    for _ in range(2):
        a = rng.uniform(0, 6.28)
        t.line([(cx + ox, top + oy), (cx + math.cos(a) * rx * .85, top + math.sin(a) * ry * .82)],
               shade(wd, .6), max(.5, w * .012))
    # the hinge: a ragged splintered strip left standing across the face
    hy = top + rng.uniform(-.25, .35) * ry
    pts, x = [], cx - rx * .78
    while x < cx + rx * .78:
        pts.append((x, hy - rng.uniform(.03, .16) * w))
        x += rng.uniform(.03, .08) * w
    if len(pts) > 2:
        base = [(p[0], hy + ry * .12) for p in pts]
        t.poly(pts + base[::-1], shade(wd, .62))
        t.line(pts, shade(wd, 1.1), max(.5, w * .012))
    if axe:
        ax0, ay0 = cx + rx * .15, top - ry * .1
        ax1, ay1 = ax0 + w * .55, ay0 - w * .75
        t.line([(ax0, ay0), (ax1, ay1)], (120, 86, 52), max(1, w * .045))
        t.poly([(ax0 - w * .1, ay0 - w * .02), (ax0 + w * .04, ay0 - w * .16),
                (ax0 + w * .12, ay0 - w * .07), (ax0 + w * .0, ay0 + w * .06)], (120, 124, 132))


def conifer(t, x, base_y, h, rng, col=(14, 22, 20), tiers=None):
    """Simple fir silhouette."""
    tiers = tiers or max(3, int(h / 9))
    w = h * rng.uniform(.26, .36)
    t.line([(x, base_y), (x, base_y - h * .9)], shade(col, .8), max(1, h * .03))
    for k in range(tiers):
        f = k / tiers
        y0 = base_y - h * (.12 + .88 * f)
        y1 = base_y - h * (.12 + .88 * min(1, f + 1.9 / tiers))
        ww = w * (1 - f) ** .8 * rng.uniform(.8, 1.1)
        t.poly([(x - ww, y0), (x + rng.uniform(-.1, .1) * ww, y1), (x + ww, y0)],
               jitter(col, rng, .2))


def snag(t, x, base_y, h, rng, col=(30, 24, 20)):
    """A dead standing trunk with a few broken branch stubs."""
    lean = rng.uniform(-.08, .08) * h
    t.line([(x, base_y), (x + lean, base_y - h)], col, max(1, h * .035))
    for _ in range(rng.integers(2, 5)):
        f = rng.uniform(.35, .95)
        s = rng.choice([-1, 1])
        l = h * rng.uniform(.05, .16)
        t.line([(x + lean * f, base_y - h * f), (x + lean * f + s * l, base_y - h * f - l * .5)],
               col, max(.6, h * .015))


def planked_quad(t, tl, tr, br, bl, base, rng, n=8, vertical=True, var=.16):
    """Fill a quad with planks of slightly varying tone."""
    n = max(1, int(n))

    def lerp(p, q, f):
        return (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
    for i in range(n):
        f0, f1 = i / n, (i + 1) / n + .02
        c = jitter(base, rng, var)
        if vertical:
            t.poly([lerp(tl, tr, f0), lerp(tl, tr, f1), lerp(bl, br, f1), lerp(bl, br, f0)], c)
        else:
            t.poly([lerp(tl, bl, f0), lerp(tr, br, f0), lerp(tr, br, f1), lerp(tl, bl, f1)], c)


def beam(t, p, q, width, col):
    t.line([p, q], col, width)


def scaffold(t, x0, y0, x1, y1, rng, cell, col=TIMBER_NEW, width=1.0, brace=.6, fill=1.0):
    """Timber lattice between corners (x0,y0)-(x1,y1): posts, ledgers, braces.
    fill<1 leaves it ragged at the top (unfinished)."""
    nx = max(1, int(round(abs(x1 - x0) / cell)))
    ny = max(1, int(round(abs(y1 - y0) / cell)))
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    hts = [ny if fill >= 1 else max(1, int(round(ny * rng.uniform(fill, 1)))) for _ in range(nx + 1)]
    for i in range(nx + 1):
        x = x0 + i * dx
        t.line([(x, y1), (x, y1 - (hts[i]) * abs(dy) * (1 if y1 > y0 else -1))], jitter(col, rng, .2), width)
    for j in range(ny + 1):
        for i in range(nx):
            lvl = ny - j                         # level counted from the bottom (y1)
            if lvl <= min(hts[i], hts[i + 1]):
                y = y0 + j * dy
                t.line([(x0 + i * dx, y), (x0 + (i + 1) * dx, y)], jitter(col, rng, .2), width)
                if lvl >= 1 and rng.random() < brace:
                    a, b = (i, i + 1) if rng.random() < .5 else (i + 1, i)
                    t.line([(x0 + a * dx, y), (x0 + b * dx, y + dy)], jitter(shade(col, .8), rng, .2), width * .8)
