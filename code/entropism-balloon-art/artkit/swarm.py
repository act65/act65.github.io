"""Balloon swarms in 3-D, seen through a pinhole camera.

World units are balloon diameters. A balloon at depth z appears s = 1/z px
across (times the camera's `unit`), so 'apparent size' and 'depth' are the
same thing and convoys foreshorten correctly: big and sparse near the viewer,
a dense river of sparks where they converge far away.
"""
import math
import numpy as np


class Camera:
    def __init__(self, cx, cy):
        self.cx, self.cy = cx, cy          # principal point (horizon) in px

    def unproject(self, px, py, s):
        """Screen point + apparent size (px per balloon) -> world xyz."""
        return np.array([(px - self.cx) / s, (py - self.cy) / s, 1.0 / s])

    def project(self, X):
        X = np.atleast_2d(X)
        s = 1.0 / np.maximum(X[:, 2], 1e-6)
        return self.cx + X[:, 0] * s, self.cy + X[:, 1] * s, s


def convoy(cam, start, end, n, rng, spread=6.0, rise=0.75, early=0.25, power=1.0, t0=0.0, t1=1.0):
    """n balloons strung along a curved 3-D path.

    start, end : (px, py, size) on screen
    spread     : scatter about the path, in balloon diameters (fattest mid-way)
    rise       : how much of the climb happens early (balloons go up, then across)
    Returns arrays (x, y, size, t).
    """
    X0, X1 = cam.unproject(*start), cam.unproject(*end)
    Xc = np.array([X0[0] + early * (X1[0] - X0[0]), X0[1] + rise * (X1[1] - X0[1]),
                   X0[2] + early * (X1[2] - X0[2])])
    t = t0 + (t1 - t0) * rng.random(n) ** power
    T = t[:, None]
    X = (1 - T) ** 2 * X0 + 2 * T * (1 - T) * Xc + T ** 2 * X1
    w = spread * (.25 + np.sin(math.pi * t) ** .8)
    X[:, 0] += rng.normal(0, 1, n) * w
    X[:, 1] += rng.normal(0, .6, n) * w
    X[:, 2] *= np.exp(rng.normal(0, .10, n) * np.sin(math.pi * t))
    x, y, s = cam.project(X)
    return x, y, s, t


def cloud(cam, centre, n, rng, sigma=(80, 40), depth=0.25):
    """n balloons milling in a 3-D gaussian blob around a screen point
    centre=(px, py, size). sigma in balloon diameters (x, y)."""
    Xc = cam.unproject(*centre)
    X = np.tile(Xc, (n, 1))
    X[:, 0] += rng.normal(0, sigma[0], n)
    X[:, 1] += rng.normal(0, sigma[1], n)
    X[:, 2] *= np.exp(rng.normal(0, depth, n))
    x, y, s = cam.project(X)
    return x, y, s, np.ones(n)
