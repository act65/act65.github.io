"""Hand-drawn rendering: turns a clean render into paint + pen + pencil.

    out8 = stylize(img8, rng)

Passes, in order:
  warp      wobble the geometry so nothing is ruler-straight
  wash      a loose blurred underpainting
  paint     layered brush strokes, coarse to fine (after Hertzmann 1998):
            strokes follow the image's contours, swirl where it is flat, and
            finer brushes only go where the painting is still wrong
  hatch     patches of scratchy parallel pencil lines, lighter or darker
            than what is under them
  ink       sketchy over-drawn pen contours (dark ink on light areas, chalk
            on dark ones)
  paper     grain, plus a ragged unpainted border

Every pass is a separate function taking and returning images, so they can be
reused or re-ordered.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from .core import fbm, blur, smoothstep, F32

LUM = np.array([.30, .59, .11], F32)


def warp(img, rng, k=1.0, amp=3.0):
    """Displace pixels by smooth noise (amp px at scale k)."""
    h, w = img.shape[:2]
    dx = (fbm(h, w, 70 * k, rng, 3) - .5) * 2 * amp * k * 2
    dy = (fbm(h, w, 70 * k, rng, 3) - .5) * 2 * amp * k * 2
    yy, xx = np.mgrid[0:h, 0:w].astype(F32)
    co = [yy + dy, xx + dx]
    return np.stack([ndi.map_coordinates(img[..., i], co, order=1, mode='nearest') for i in range(3)], -1)


def flow_field(ref, sigma, rng, k=1.0, swirl_cell=260, edge=(.0015, .008)):
    """Unit direction field for strokes: along contours where the image has
    them, a slow random swirl where it is flat. Returns (tx, ty, edge_strength)."""
    h, w = ref.shape[:2]
    L = ndi.gaussian_filter(ref @ LUM / 255.0, sigma)
    gy, gx = np.gradient(L)
    mag = np.hypot(gx, gy)
    tx, ty = -gy / (mag + 1e-6), gx / (mag + 1e-6)
    th = fbm(h, w, swirl_cell * k, rng, 2) * 4 * math.pi
    wgt = smoothstep(edge[0], edge[1], mag)
    # the swirl has no preferred sign; align it with the contour tangent before mixing
    sx, sy = np.cos(th), np.sin(th) * .55
    sgn = np.where(tx * sx + ty * sy < 0, -1, 1)
    fx, fy = wgt * tx + (1 - wgt) * sx * sgn, wgt * ty + (1 - wgt) * sy * sgn
    n = np.hypot(fx, fy) + 1e-6
    return (fx / n).astype(F32), (fy / n).astype(F32), mag.astype(F32)


def trace(px, py, tx, ty, step, nsteps, ref=None, tol=None, rng=None, wobble=0.0):
    """Follow the field from each start point. Returns (N, nsteps+1, 2) points
    and the number of live segments per stroke. Strokes stop when the
    reference colour drifts more than `tol` from the starting colour."""
    h, w = tx.shape
    n = len(px)
    X = np.zeros((n, nsteps + 1), F32)
    Y = np.zeros((n, nsteps + 1), F32)
    X[:, 0], Y[:, 0] = px, py
    ix, iy = px.astype(int), py.astype(int)
    dx, dy = tx[iy, ix].copy(), ty[iy, ix].copy()
    flip = rng.random(n) < .5 if rng is not None else np.zeros(n, bool)
    dx[flip], dy[flip] = -dx[flip], -dy[flip]
    alive = np.ones(n, bool)
    cnt = np.zeros(n, int)
    c0 = ref[iy, ix] if ref is not None else None
    for i in range(nsteps):
        nx, ny = X[:, i] + dx * step, Y[:, i] + dy * step
        if wobble and rng is not None:
            nx = nx + rng.normal(0, wobble, n)
            ny = ny + rng.normal(0, wobble, n)
        inside = (nx >= 0) & (nx < w - 1) & (ny >= 0) & (ny < h - 1)
        alive &= inside
        ix = np.clip(nx, 0, w - 1).astype(int)
        iy = np.clip(ny, 0, h - 1).astype(int)
        if ref is not None and tol is not None:
            alive &= np.abs(ref[iy, ix] - c0).sum(-1) < tol
        X[:, i + 1] = np.where(alive, nx, X[:, i])
        Y[:, i + 1] = np.where(alive, ny, Y[:, i])
        cnt += alive
        ndx, ndy = tx[iy, ix], ty[iy, ix]
        s = np.where(ndx * dx + ndy * dy < 0, -1, 1)
        dx, dy = ndx * s, ndy * s
    return np.stack([X, Y], -1), cnt


def _grid(h, w, spacing, rng):
    ys, xs = np.mgrid[0:h:spacing, 0:w:spacing]
    xs = xs.ravel() + rng.uniform(-.5, .5, xs.size) * spacing
    ys = ys.ravel() + rng.uniform(-.5, .5, ys.size) * spacing
    return np.clip(xs, 0, w - 1.01).astype(F32), np.clip(ys, 0, h - 1.01).astype(F32)


def paint(ref, rng, k=1.0, canvas=None,
          layers=((30, 19, None, 6), (12, 9, 24, 7), (5, 4.5, 30, 6), (2.3, 2.4, 38, 4)),
          jitter=.09, alpha=225, log=None):
    """Layered brush strokes. layers = (radius, spacing, error threshold, steps)
    in px at k=1; threshold None paints everywhere."""
    h, w = ref.shape[:2]
    if canvas is None:
        canvas = Image.fromarray(np.clip(blur(ref, 30 * k) * .9, 0, 255).astype(np.uint8))
    for (r, sp, thr, steps) in layers:
        r, sp = r * k, max(1.5, sp * k)
        refb = blur(ref, max(.5, r * .45))
        tx, ty, _ = flow_field(ref, max(1.0, r * .5), rng, k)
        px, py = _grid(h, w, sp, rng)
        if thr is not None:
            cur = np.asarray(canvas, F32)
            err = np.abs(blur(cur, max(.5, r * .45)) - refb).sum(-1)
            keep = err[py.astype(int), px.astype(int)] > thr
            px, py = px[keep], py[keep]
        pts, cnt = trace(px, py, tx, ty, r * 1.3, steps, refb, tol=70, rng=rng, wobble=r * .12)
        col = refb[py.astype(int), px.astype(int)]
        col = col * (1 + rng.normal(0, jitter, (len(px), 1))) * (1 + rng.normal(0, jitter * .45, (len(px), 3)))
        col = np.clip(col, 0, 255).astype(int)
        order = rng.permutation(len(px))
        d = ImageDraw.Draw(canvas, 'RGBA')
        wd = max(1, int(round(2 * r)))
        P = pts.tolist()
        C = col.tolist()
        N = cnt.tolist()
        bristle = r >= 8 * k
        for i in order.tolist():
            n = N[i]
            c = C[i]
            if n == 0:
                x, y = P[i][0]
                rr = r * .8
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(c[0], c[1], c[2], alpha))
                continue
            line = [tuple(p) for p in P[i][:n + 1]]
            d.line(line, fill=(c[0], c[1], c[2], alpha), width=wd, joint='curve')
            if bristle:
                (x0, y0), (x1, y1) = line[0], line[1]
                L = math.hypot(x1 - x0, y1 - y0) + 1e-6
                ox, oy = -(y1 - y0) / L, (x1 - x0) / L
                for _ in range(3):
                    o = rng.uniform(-.8, .8) * r
                    f = 1 + rng.normal(0, .09)
                    cc = (int(min(255, c[0] * f)), int(min(255, c[1] * f)), int(min(255, c[2] * f)), 150)
                    d.line([(x + ox * o, y + oy * o) for (x, y) in line], fill=cc,
                           width=max(1, int(r * .3)), joint='curve')
        if log:
            log(f'paint r={r:.0f}px: {len(px)} strokes')
    return canvas


def hatch(canvas, ref, rng, k=1.0, n=14000, strength=1.0):
    """Patches of scratchy parallel lines. Angle drifts slowly across the page."""
    h, w = ref.shape[:2]
    d = ImageDraw.Draw(canvas, 'RGBA')
    ang = fbm(h, w, 420 * k, rng, 2) * 2.2 * math.pi
    refb = blur(ref, 3 * k)
    xs, ys = rng.uniform(0, w - 1, n), rng.uniform(0, h - 1, n)
    for x, y in zip(xs.tolist(), ys.tolist()):
        c = refb[int(y), int(x)]
        lum = float(c @ LUM) / 255
        a = ang[int(y), int(x)] + rng.normal(0, .12) + (math.pi / 2 if rng.random() < .22 else 0)
        ca, sa = math.cos(a), math.sin(a)
        L = rng.uniform(30, 120) * k
        gap = rng.uniform(3.5, 7) * k
        lighter = rng.random() < (.75 if lum < .35 else .35)
        f, add = (1.35, 18) if lighter else (.62, -6)
        col = tuple(int(np.clip(v * f + add, 0, 255)) for v in c)
        al = int(rng.uniform(40, 105) * strength * (1.25 if lighter else 1))
        for j in range(int(rng.integers(3, 9))):
            ox, oy = -sa * gap * j, ca * gap * j
            l0, l1 = L * rng.uniform(.6, 1.1), L * rng.uniform(.6, 1.1)
            jx, jy = rng.normal(0, 1.2 * k, 2)
            mx, my = x + ox + rng.normal(0, 2 * k), y + oy + rng.normal(0, 2 * k)
            d.line([(x + ox - ca * l0 / 2 + jx, y + oy - sa * l0 / 2 + jy), (mx, my),
                    (x + ox + ca * l1 / 2, y + oy + sa * l1 / 2)], fill=col + (al,),
                   width=max(1, int(round(rng.uniform(.8, 1.9) * k))), joint='curve')
    return canvas


def ink(canvas, ref, rng, k=1.0, n=34000, strength=1.0):
    """Sketchy contour lines: many short strokes thrown along the edges, each a
    little off, so outlines are re-stated the way a pen sketch does."""
    h, w = ref.shape[:2]
    tx, ty, mag = flow_field(ref, 2.0 * k, rng, k, edge=(0, 1e-5))
    refb = blur(ref, 2.5 * k)
    p = np.clip(mag, 0, .05) ** .7
    p[mag < .006] = 0
    p = p / (1 + 40 * blur(p, 12 * k))            # thin out where edges are crowded
    p = (p / p.sum()).ravel()
    idx = rng.choice(p.size, n, p=p)
    py, px = np.divmod(idx, w)
    off = rng.normal(0, 1.5 * k, (n, 2))
    px = np.clip(px + off[:, 0], 0, w - 1.01).astype(F32)
    py = np.clip(py + off[:, 1], 0, h - 1.01).astype(F32)
    steps = 16
    pts, cnt = trace(px, py, tx, ty, 4.5 * k, steps, rng=rng, wobble=.7 * k)
    lens = np.minimum(cnt, rng.integers(2, steps + 1, n))
    d = ImageDraw.Draw(canvas, 'RGBA')
    P = pts.tolist()
    for i in range(n):
        m = int(lens[i])
        if m < 1:
            continue
        c = refb[int(py[i]), int(px[i])]
        lum = float(c @ LUM) / 255
        if lum > .34:
            col = (int(c[0] * .34 + 6), int(c[1] * .22 + 4), int(c[2] * .22 + 10), int(rng.uniform(60, 135) * strength))
        else:
            col = (int(min(255, c[0] * 1.7 + 46)), int(min(255, c[1] * 1.6 + 38)), int(min(255, c[2] * 1.5 + 34)),
                   int(rng.uniform(45, 110) * strength))
        d.line([tuple(q) for q in P[i][:m + 1]], fill=col, width=max(1, int(round(rng.uniform(.7, 2.0) * k))),
               joint='curve')
    return canvas


def highlights(canvas, ref, rng, k=1.0, n=26000):
    """Last touches of opaque light paint on whatever glows (gouache dabs)."""
    h, w = ref.shape[:2]
    refs = blur(ref, 1.0 * k)
    lum = refs @ LUM / 255.0
    p = np.clip(lum - .42, 0, None) ** 2
    p = (p / p.sum()).ravel()
    idx = rng.choice(p.size, n, p=p)
    py, px = np.divmod(idx, w)
    d = ImageDraw.Draw(canvas, 'RGBA')
    for x, y in zip(px.tolist(), py.tolist()):
        c = refs[y, x]
        r = rng.uniform(1.0, 3.2) * k
        a = rng.uniform(0, math.pi)
        dx, dy = math.cos(a) * r * rng.uniform(.5, 2.5), math.sin(a) * r * rng.uniform(.5, 2.5)
        col = (int(min(255, c[0] * 1.08 + 10)), int(min(255, c[1] * 1.08 + 8)), int(min(255, c[2] * 1.05 + 4)), 215)
        d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=col, width=max(1, int(round(r * 1.6))))
    return canvas


def paper(img, rng, k=1.0, border=0.015, tone=(236, 226, 205), grain=.05):
    """Paper grain over everything; a ragged unpainted margin if border > 0."""
    h, w = img.shape[:2]
    g = (fbm(h, w, 3.0 * k, rng, 3) - .5) * 2
    fib = (fbm(h, w, 14 * k, rng, 2, aspect=.15) - .5) * 2
    tex = 1 + grain * g + grain * .6 * fib
    out = img * tex[..., None]
    if border > 0:
        yy, xx = np.mgrid[0:h, 0:w].astype(F32)
        dist = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
        b = border * w
        rag = (fbm(h, w, 120 * k, rng, 3) - .5) * 2 * b * .9 + (fbm(h, w, 10 * k, rng, 2) - .5) * b * .25
        m = smoothstep(-1.5 * k, 1.5 * k, dist - b - rag)
        pap = np.asarray(tone, F32) * (1 + grain * 1.2 * g + grain * fib)[..., None]
        out = out * m[..., None] + pap * (1 - m[..., None])
    return np.clip(out, 0, 255)


def stylize(img8, rng, keep=0.16, border=0.015, ink_amount=1.0, hatch_amount=1.0, log=None):
    """Full hand-drawn treatment of a uint8 RGB image."""
    h, w = img8.shape[:2]
    k = w / 3200.0
    ref = warp(img8.astype(F32), rng, k)
    canvas = paint(ref, rng, k, log=log)
    if hatch_amount > 0:
        hatch(canvas, ref, rng, k, n=int(14000 * hatch_amount), strength=1.0)
    if log:
        log('hatched')
    if ink_amount > 0:
        ink(canvas, ref, rng, k, n=int(34000 * ink_amount))
    highlights(canvas, ref, rng, k)
    if log:
        log('inked')
    out = np.asarray(canvas, F32) * (1 - keep) + ref * keep
    out = paper(out, rng, k, border=border)
    return (out + .5).astype(np.uint8)
