"""Fire: flames, burner jets, embers, smoke. All emissive, HDR, linear light."""
import math
import numpy as np
from .core import Sprite, fbm, F32, smoothstep

# heat (0..1) -> linear HDR colour
_STOPS = np.array([0.0, 0.12, 0.30, 0.50, 0.70, 0.88, 1.0], F32)
_COLS = np.array([(0, 0, 0), (.07, .004, 0), (.50, .05, .0), (1.4, .30, .02),
                  (2.4, 1.0, .12), (3.2, 2.0, .55), (3.8, 3.2, 1.9)], F32)


def fire_ramp(t):
    t = np.clip(t, 0, 1)
    return np.stack([np.interp(t, _STOPS, _COLS[:, i]) for i in range(3)], -1).astype(F32)


def flame(w, h, rng, tongues=3, turb=0.35, lean=0.0, heat=1.0):
    """A fire `w` x `h` px, anchored at bottom centre.
    tongues: number of licks; turb: how ragged; lean: wind (-1..1)."""
    w, h = max(2, int(w)), max(2, int(h))
    yy, xx = np.mgrid[0:h, 0:w].astype(F32)
    u = (xx + .5) / w * 2 - 1
    v = 1 - (yy + .5) / h
    n1 = fbm(h, w, max(2, w * .35), rng, 3, aspect=1.7)
    n2 = fbm(h, w, max(2, w * .16), rng, 3, aspect=2.4)
    u2 = u + (n1 - .5) * 2 * turb * (.15 + v) + lean * v
    I = np.zeros((h, w), F32)
    for k in range(tongues):
        c = 0.0 if k == 0 else rng.uniform(-.5, .5)
        hk = 1.0 if k == 0 else rng.uniform(.45, .9)
        wk = rng.uniform(.30, .45) if k == 0 else rng.uniform(.18, .34)
        vv = np.clip(v / hk, 0, 1)
        prof = wk * 1.9 * (vv + .06) ** .35 * (1 - vv) ** .9 + 1e-4
        Ik = np.clip(1 - ((u2 - c * (1 - vv * .7)) / prof) ** 2, 0, 1)
        I = np.maximum(I, Ik * (1 - vv * .5) * (v < hk))
    I = I * smoothstep(0, .09, v - .07 * u * u + .01)       # rounded base, no flat cut
    I = np.clip(I * (.45 + 1.1 * n2), 0, 1) ** 1.7 * heat
    return Sprite.emissive(fire_ramp(I), ax=w / 2, ay=h)


def jet(w, h, rng, heat=1.0):
    """Burner jet: tight, roaring, blue at the nozzle. Anchored bottom centre."""
    s = flame(w, h, rng, tongues=1, turb=0.14, heat=heat)
    hh, ww = s.emit.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww].astype(F32)
    v = 1 - (yy + .5) / hh
    u = (xx + .5) / ww * 2 - 1
    blue = np.exp(-(v / .18) ** 2) * np.clip(1 - (u / .35) ** 2, 0, 1)
    s.emit += blue[..., None] * np.array([.15, .45, 1.6], F32) * heat
    return s


def embers(canvas, x, y, spread, height, n, rng, size=1.0, lean=0.0, gain=1.0):
    """Sparks rising from (x, y) on a Canvas."""
    for _ in range(n):
        t = rng.random() ** 0.6
        px = x + rng.normal(0, spread * (.25 + t)) + lean * height * t
        py = y - height * t
        b = (1 - t) ** 1.5 * rng.uniform(.3, 1.2) * gain
        col = np.array([2.6, 1.0 - .5 * t, .12], F32) * b
        canvas.splat(px, py, size * rng.uniform(.45, 1.0), col, light_gain=0.0)


def smoke(w, h, rng, drift=0.3, density=0.5, col=(.06, .052, .048), spread=0.35):
    """Smoke column rising from bottom centre, bending with `drift`.
    A surface sprite: it gets lit from below by whatever burns under it."""
    w, h = max(2, int(w)), max(2, int(h))
    yy, xx = np.mgrid[0:h, 0:w].astype(F32)
    u = (xx + .5) / w
    v = 1 - (yy + .5) / h
    n = fbm(h, w, max(2, w * .22), rng, 4, aspect=1.5)
    n2 = fbm(h, w, max(2, w * .5), rng, 2, aspect=2.0)
    xc = .5 + drift * v ** 1.6 * .45 + (n2 - .5) * .25 * v
    wid = .05 + spread * v ** .8
    body = np.clip(1 - ((u - xc) / wid) ** 2, 0, 1)
    a = body * smoothstep(.30, .72, n) * (1 - v) ** .7 * smoothstep(0, .06, v)
    a = np.clip(a * density * 2.2, 0, .92)
    edge = np.minimum(np.minimum(u, 1 - u) / .08, 1) * np.minimum((1 - v) / .1, 1)
    a = (a * np.clip(edge, 0, 1)).astype(F32)
    rgb = np.asarray(col, F32) * (0.7 + 0.6 * n[..., None]) * a[..., None]
    return Sprite(rgb, a, None, ax=w / 2, ay=h)
