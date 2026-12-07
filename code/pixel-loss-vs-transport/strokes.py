"""Tiny differentiable stroke renderer and the three losses compared in the post.

Coordinates are in pixels on an N x N canvas. Two kinds of mark:

* a line segment with endpoints p0, p1, drawn either with a hard edge
  (anti-aliased over one pixel, like a vector rasteriser) or with a soft
  Gaussian cross-section;
* a Gaussian blob with centre c, width w and ink m.

Soft strokes and blobs conserve ink: the image of one mark always sums to its
ink, however long or wide it is.  That is what lets W2 (which can move ink but
not create it) be compared with the pixel losses on the same model.
"""
import jax
import jax.numpy as jnp
import numpy as np
from scipy.optimize import linear_sum_assignment

jax.config.update("jax_enable_x64", True)

N = 96  # canvas size in pixels


def grid(n=N, fine=1):
    """Pixel centres of the n x n canvas. `fine` > 1 samples the same canvas more
    densely (used only for drawing figures; all fitting is done at fine = 1)."""
    ax = (jnp.arange(n * fine) + 0.5) / fine
    X, Y = jnp.meshgrid(ax, ax, indexing="xy")
    return jnp.stack([X, Y], -1)  # (n, n, 2), [..., 0] = x, [..., 1] = y


def seg_distance(P, p0, p1):
    """Distance from each pixel centre in P (..., 2) to the segment p0-p1."""
    d = p1 - p0
    t = jnp.clip(((P - p0) @ d) / (d @ d + 1e-12), 0.0, 1.0)
    return jnp.sqrt(jnp.sum((P - (p0 + t[..., None] * d)) ** 2, -1) + 1e-12)


def hard_segment(P, p0, p1, width=3.0):
    """Hard-edged stroke of intensity 1, anti-aliased over one pixel."""
    return jnp.clip(0.5 + (width / 2 - seg_distance(P, p0, p1)), 0.0, 1.0)


def soft_segment(P, p0, p1, sigma=1.5, ink=100.0):
    """Stroke with a Gaussian cross-section. Its image sums to (about) `ink`."""
    g = jnp.exp(-0.5 * (seg_distance(P, p0, p1) / sigma) ** 2)
    length = jnp.sqrt(jnp.sum((p1 - p0) ** 2) + 1e-12)
    area = length * jnp.sqrt(2 * jnp.pi) * sigma + 2 * jnp.pi * sigma ** 2  # body + two half caps
    return ink * g / area


def blob(P, c, w, m=100.0):
    """Gaussian blob with centre c, width w and ink m (sums to m)."""
    return m / (2 * jnp.pi * w ** 2) * jnp.exp(-0.5 * jnp.sum((P - c) ** 2, -1) / w ** 2)


def render_soft(P, strokes, sigma=1.5, ink=100.0):
    """strokes: (K, 2, 2) endpoints."""
    return jnp.sum(jax.vmap(lambda s: soft_segment(P, s[0], s[1], sigma, ink))(strokes), 0)


# ------------------------------------------------------------------ losses
def blur(img, sigma):
    """Gaussian blur with reflecting edges."""
    if sigma == 0:
        return img
    r = int(np.ceil(4 * sigma))
    k = jnp.exp(-0.5 * (jnp.arange(-r, r + 1) / sigma) ** 2)
    k = k / k.sum()
    pad = jnp.pad(img, r, mode="reflect")
    conv = lambda v: jnp.convolve(v, k, mode="valid")
    return jax.vmap(conv, 1, 1)(jax.vmap(conv)(pad))


def pixel_l2(img, target):
    return 0.5 * jnp.sum((img - target) ** 2)


def blurred_l2(img, target, sigmas=(0, 1, 2, 4, 8, 16)):
    """Multi-scale pixel loss: the same squared error after blurring by each sigma."""
    r = img - target
    return sum(0.5 * jnp.sum(blur(r, s) ** 2) for s in sigmas)


def stroke_points(strokes, per=40):
    """`per` equal-ink points along the centre line of each stroke: (K*per, 2)."""
    f = (jnp.arange(per) + 0.5) / per
    pts = strokes[:, 0, None, :] + f[None, :, None] * (strokes[:, 1] - strokes[:, 0])[:, None, :]
    return pts.reshape(-1, 2)


def ot_assignment(x, y):
    """Exact optimal matching between two equal-size point clouds (squared distance)."""
    x, y = np.asarray(x), np.asarray(y)
    cost = ((x[:, None, :] - y[None, :, :]) ** 2).sum(-1)
    _, col = linear_sum_assignment(cost)
    return col


def w2_sq(x, y, perm):
    """W2^2 between equal-weight point clouds, given the optimal matching.

    The matching is piecewise constant in x, so differentiating this with the
    matching held fixed gives the exact gradient of W2^2 (almost everywhere)."""
    return jnp.mean(jnp.sum((x - y[perm]) ** 2, -1))


# ------------------------------------------- transport that knows about strokes
def stroke_angles(strokes):
    d = strokes[:, 1] - strokes[:, 0]
    return jnp.arctan2(d[:, 1], d[:, 0])


def lifted_points(strokes, lam, per=40):
    """Ink points with their stroke's orientation attached: (K*per, 4).

    Each point is (x, y, lam*cos 2a, lam*sin 2a), where a is the angle of the
    stroke it lies on.  Doubling the angle makes a line and its reverse the
    same thing.  Squared distance between two such points is

        |x - y|^2 + lam^2 * 4 sin^2(angle between the two lines),

    so `lam` (in pixels) prices turning ink against moving it.  lam = 0 is
    plain W2 on position.
    """
    a = stroke_angles(strokes)
    e = jnp.stack([jnp.cos(2 * a), jnp.sin(2 * a)], -1)
    return jnp.concatenate([stroke_points(strokes, per), lam * jnp.repeat(e, per, axis=0)], 1)


def stroke_cost(s, t):
    """Exact W2^2 between every stroke in s and every stroke in t (K, K').

    For two uniform segments with centres c, c' and end-to-end vectors d, d'
    the optimal plan is linear along the segments, giving
    |c - c'|^2 + min(|d - d'|^2, |d + d'|^2) / 12.
    """
    c, d = (s[:, 0] + s[:, 1]) / 2, s[:, 1] - s[:, 0]
    ct, dt = (t[:, 0] + t[:, 1]) / 2, t[:, 1] - t[:, 0]
    dc = jnp.sum((c[:, None] - ct[None]) ** 2, -1)
    dd = jnp.minimum(jnp.sum((d[:, None] - dt[None]) ** 2, -1),
                     jnp.sum((d[:, None] + dt[None]) ** 2, -1))
    return dc + dd / 12


def w2_strokes(s, t, perm):
    """Transport between drawings with whole strokes as the unit of ink."""
    return jnp.mean(stroke_cost(s, t)[jnp.arange(len(s)), perm])


def rigid_to_endpoints(p, lengths):
    """p: (K, 3) = centre x, centre y, angle; lengths fixed."""
    u = jnp.stack([jnp.cos(p[:, 2]), jnp.sin(p[:, 2])], -1) * lengths[:, None] / 2
    return jnp.stack([p[:, :2] - u, p[:, :2] + u], 1)


def endpoints_to_rigid(strokes):
    return jnp.concatenate([(strokes[:, 0] + strokes[:, 1]) / 2, stroke_angles(strokes)[:, None]], 1)


def raster_ink_points(target, n, rho=2.0, seed=0):
    """Turn a raster image into n equal-ink points with a local line orientation.

    Positions: weighted k-means on the pixels.  Orientation: the structure
    tensor of the image (blurred over `rho` px), written in the same
    double-angle form as `lifted_points` and shrunk toward zero where the
    image has no single orientation (crossings, ends).
    Returns positions (n, 2) and orientation vectors (n, 2).
    """
    T = np.asarray(target)
    gy, gx = np.gradient(np.asarray(blur(jnp.array(T), 1.0)))
    sm = lambda a: np.asarray(blur(jnp.array(a), rho))
    jxx, jyy, jxy = sm(gx * gx), sm(gy * gy), sm(gx * gy)
    e = -np.stack([jxx - jyy, 2 * jxy], -1) / (jxx + jyy + 1e-9)[..., None]
    pix, w, e = np.asarray(grid(T.shape[0])).reshape(-1, 2), T.ravel(), e.reshape(-1, 2)
    keep = w > 1e-3 * w.max()
    pix, w, e = pix[keep], w[keep], e[keep]
    rng = np.random.default_rng(seed)
    cen = pix[rng.choice(len(pix), n, p=w / w.sum(), replace=False)].copy()
    for _ in range(60):
        a = ((pix[:, None] - cen[None]) ** 2).sum(-1).argmin(1)
        for k in range(n):
            m = a == k
            if m.any():
                cen[k] = (pix[m] * w[m, None]).sum(0) / w[m].sum()
    a = ((pix[:, None] - cen[None]) ** 2).sum(-1).argmin(1)
    eo = np.stack([(e[a == k] * w[a == k, None]).sum(0) / max(w[a == k].sum(), 1e-12) for k in range(n)])
    return jnp.array(cen), jnp.array(eo)


# ------------------------------------------------------------- bendy strokes
def polyline(strokes, M):
    """Turn straight strokes (K, 2, 2) into polylines with M control points each (K, M, 2)."""
    f = jnp.linspace(0, 1, M)[None, :, None]
    return strokes[:, 0, None, :] * (1 - f) + strokes[:, 1, None, :] * f


def polyline_points(ctrl, per=40):
    """`per` equal-ink points along each polyline, uniform in the curve parameter: (K*per, 2).

    With M = 2 control points this is `stroke_points`.
    """
    M = ctrl.shape[1]
    u = (jnp.arange(per) + 0.5) / per * (M - 1)
    i = jnp.clip(jnp.floor(u).astype(int), 0, M - 2)
    f = u - i
    return (ctrl[:, i, :] * (1 - f)[None, :, None] + ctrl[:, i + 1, :] * f[None, :, None]).reshape(-1, 2)


def render_polyline(P, ctrl, sigma=1.5, ink=100.0):
    """Image of polylines; every piece between two control points carries the same ink."""
    K, M = ctrl.shape[:2]
    segs = jnp.stack([ctrl[:, :-1], ctrl[:, 1:]], 2).reshape(K * (M - 1), 2, 2)
    return render_soft(P, segs, sigma, ink / (M - 1))


# ------------------------------------------------- bendy strokes of fixed length
ANGLE_UNIT = 1 / 20.0   # radians per parameter unit, so a unit step moves a point 20 px out by about 1 px


def chain_params(strokes, pieces):
    """Parameters of straight chains lying on `strokes` (K, 2, 2): (K, 2 + pieces) =
    centre x, centre y, then one angle per piece (in ANGLE_UNIT radians)."""
    c = (strokes[:, 0] + strokes[:, 1]) / 2
    a = stroke_angles(strokes)[:, None] / ANGLE_UNIT
    return jnp.concatenate([c, jnp.repeat(a, pieces, axis=1)], 1)


def chain(p, lengths):
    """A chain of equal rigid links: control points (K, pieces + 1, 2).

    Each stroke has a fixed total length `lengths[k]`, split into equal pieces; the free
    parameters are where its middle is and which way each piece points.  It can bend but
    not stretch.  One piece is a rigid straight stroke.
    """
    a = p[:, 2:] * ANGLE_UNIT
    pieces = a.shape[1]
    step = jnp.stack([jnp.cos(a), jnp.sin(a)], -1) * (lengths / pieces)[:, None, None]
    pts = jnp.concatenate([jnp.zeros((p.shape[0], 1, 2)), jnp.cumsum(step, 1)], 1)
    return pts - pts.mean(1, keepdims=True) + p[:, None, :2]
