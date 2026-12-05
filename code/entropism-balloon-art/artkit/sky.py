"""Night sky: gradient, stars, milky way, cloud wisps."""
import math
import numpy as np
from .core import F32, fbm, blur, smoothstep, Sprite


def night_sky(w, h, rng, horizon, S=1.0, stars=1.0,
              zenith=(.0035, .006, .018), mid=(.010, .016, .040),
              low=(.026, .026, .052), glow=(.16, .05, .012), glow_h=0.055):
    """Background (h,w,3) linear. `horizon` in px; S = px per design unit.
    `glow` is the firelit band hugging the horizon."""
    yy = np.arange(h, dtype=F32)[:, None]
    t = np.clip(yy / max(1, horizon), 0, 1)                      # 0 zenith, 1 horizon
    z, m, l = (np.asarray(c, F32) for c in (zenith, mid, low))
    a = smoothstep(0, .65, t)[..., None]
    b = smoothstep(.55, 1, t)[..., None]
    col = (z * (1 - a) + m * a) * (1 - b) + l * b                # (h,1,3)
    sky = np.broadcast_to(col, (h, w, 3)).copy()
    # horizon fire glow, uneven along x
    gx = fbm(2, w, w * .4, rng, 2)[0]
    g = np.exp(-np.clip(horizon - yy, 0, None) / (glow_h * h))   # (h,1)
    sky += (g * (.35 + 1.3 * gx[None, :]))[..., None] * np.asarray(glow, F32)

    # milky way: a soft diagonal band of dust
    Y, X = np.mgrid[0:h, 0:w].astype(F32)
    ang = math.radians(-58)
    dband = ((X - w * .30) * math.cos(ang) + (Y - h * .22) * math.sin(ang)) / (w * .16)
    band = np.exp(-dband ** 2) * (fbm(h, w, 90 * S, rng, 5) ** 1.6) * 2.0
    fade = (1 - smoothstep(.55, .98, np.clip(Y / max(1, horizon), 0, 1)))
    sky += (band * fade)[..., None] * np.array([.014, .016, .030], F32)

    # stars
    n = int(2600 * stars * (w * h) / (1200 * 1600 * S * S))
    sx, sy = rng.random(n) * w, rng.random(n) ** 1.15 * horizon
    keep = rng.random(n) < (.35 + .9 * np.exp(-((sx - w * .30) * math.cos(ang)
                                                 + (sy - h * .22) * math.sin(ang)) ** 2
                                               / (w * .16) ** 2))
    sx, sy = sx[keep], sy[keep]
    mag = rng.pareto(2.0, len(sx)).astype(F32) * .09 + .02
    mag = np.minimum(mag, 1.6) * (1 - smoothstep(.6, 1.0, sy / horizon))
    tint = np.stack([1 + rng.normal(0, .12, len(sx)), np.ones(len(sx)),
                     1 + rng.normal(0, .18, len(sx))], -1).astype(F32)
    layer = np.zeros((h, w, 3), F32)
    xi, yi = np.clip(sx.astype(int), 0, w - 1), np.clip(sy.astype(int), 0, h - 1)
    np.add.at(layer, (yi, xi), mag[:, None] * tint)
    r = max(.45, .55 * S)
    stars_img = blur(layer, r) * (2 * math.pi * r * r) ** .5 * 1.3
    big = np.zeros((h, w, 3), F32)
    sel = mag > .35
    np.add.at(big, (yi[sel], xi[sel]), (mag[sel, None] * tint[sel]))
    stars_img += blur(big, 1.6 * S) * 3.0 * S
    return sky + stars_img


def cloud_wisps(w, h, rng, cell, cover=0.5, density=0.6, col=(.10, .10, .13), stretch=3.5):
    """Horizontally-streaked thin cloud as a *surface* sprite (so fire lights it)."""
    n = fbm(h, int(math.ceil(w / stretch)) + 2, cell, rng, 5)
    from .core import resize
    n = resize(n, w, h)
    a = smoothstep(1 - cover - .08, 1 - cover + .22, n) * density
    yy = np.linspace(0, 1, h, dtype=F32)[:, None]
    a = a * np.minimum(yy / .2, 1) * np.minimum((1 - yy) / .2, 1)
    a = a.astype(F32)
    return Sprite(np.asarray(col, F32) * a[..., None], a, None, ax=0, ay=0)
