"""Compositing engine.

Everything is painted into three linear-light float buffers:

  rgb    surface colour (albedo), premultiplied by coverage. It is *unlit*:
         at the end it gets multiplied by ambient + blurred emission, so
         anything near a fire is lit by it for free.
  a      coverage of surfaces over the background.
  emit   light travelling to the camera (flames, glowing fabric, windows).
  light  the part of `emit` allowed to illuminate nearby surfaces.

Sprites carry the same channels and are stamped back-to-front (painter's
algorithm); a sprite's coverage occludes the emission behind it.

Two ways to make a sprite:
  * analytically with numpy (balloon envelopes, flames, smoke, terrain)
  * by drawing vector shapes on a supersampled `Tile` (Pillow ImageDraw)
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

GAMMA = 2.2
F32 = np.float32


# ----------------------------------------------------------------- colour
def lin(c):
    """sRGB colour ('#rrggbb' or 0-255 tuple) -> linear float RGB."""
    if isinstance(c, str):
        c = c.lstrip('#')
        c = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return (np.asarray(c[:3], F32) / 255.0) ** GAMMA


def mix(a, b, t):
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def shade(c, f):
    return tuple(int(max(0, min(255, round(x * f)))) for x in c)


def jitter(c, rng, amt=0.1):
    return shade(c, 1 + rng.uniform(-amt, amt))


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


# ----------------------------------------------------------------- arrays
def resize(a, w, h, method=Image.BILINEAR):
    """Resize a float array (H,W) or (H,W,C). Downscaling is area-filtered."""
    w, h = max(1, int(w)), max(1, int(h))
    if a.ndim == 2:
        if a.shape == (h, w):
            return a
        return np.asarray(Image.fromarray(np.ascontiguousarray(a, F32), 'F')
                          .resize((w, h), method), F32)
    return np.stack([resize(a[..., i], w, h, method) for i in range(a.shape[2])], -1)


def blur(img, sigma):
    """Gaussian blur that stays fast for huge sigmas (works at reduced size)."""
    if sigma < 0.3:
        return img
    f = int(max(1, sigma // 2.5))
    if f == 1:
        s = (sigma, sigma) + ((0,) if img.ndim == 3 else ())
        return ndi.gaussian_filter(img, s, mode='nearest')
    h, w = img.shape[:2]
    small = resize(img, math.ceil(w / f), math.ceil(h / f), Image.BOX)
    s = (sigma / f, sigma / f) + ((0,) if img.ndim == 3 else ())
    small = ndi.gaussian_filter(small, s, mode='nearest')
    return resize(small, w, h, Image.BICUBIC)


def value_noise(h, w, cell, rng, aspect=1.0):
    """Smooth random field in ~[0,1]. `cell` = feature size in px,
    aspect>1 stretches features vertically."""
    cx, cy = max(1.0, cell), max(1.0, cell * aspect)
    gw, gh = int(w / cx) + 4, int(h / cy) + 4
    g = rng.random((gh, gw)).astype(F32)
    big = resize(g, int(gw * cx), int(gh * cy), Image.BICUBIC)
    oy = rng.integers(int(cy), int(2 * cy) + 1)
    ox = rng.integers(int(cx), int(2 * cx) + 1)
    out = big[oy:oy + h, ox:ox + w]
    if out.shape != (h, w):
        out = resize(out, w, h)
    return out


def fbm(h, w, cell, rng, octaves=4, gain=0.5, aspect=1.0):
    """Fractal noise in ~[0,1] (mean 0.5)."""
    tot, amp, out = 0.0, 1.0, np.zeros((h, w), F32)
    for _ in range(octaves):
        out += amp * value_noise(h, w, cell, rng, aspect)
        tot += amp
        amp *= gain
        cell = max(1.0, cell / 2)
    return out / tot


def ridge(w, rng, base, amp, cell, octaves=4):
    """1-D fractal height line (for hills): array of y per x."""
    n = fbm(2, w, cell, rng, octaves)[0]
    return base + (n - 0.5) * 2 * amp


# ----------------------------------------------------------------- sprite
class Sprite:
    """rgb is premultiplied by a. (ax, ay) is the anchor pixel."""
    __slots__ = ('rgb', 'a', 'emit', 'ax', 'ay')

    def __init__(self, rgb, a, emit=None, ax=None, ay=None):
        self.rgb = np.asarray(rgb, F32)
        self.a = np.asarray(a, F32)
        self.emit = np.zeros_like(self.rgb) if emit is None else np.asarray(emit, F32)
        self.ax = self.a.shape[1] / 2 if ax is None else ax
        self.ay = self.a.shape[0] / 2 if ay is None else ay

    @property
    def w(self):
        return self.a.shape[1]

    @property
    def h(self):
        return self.a.shape[0]

    @classmethod
    def emissive(cls, emit, ax=None, ay=None):
        z = np.zeros(emit.shape[:2], F32)
        return cls(np.zeros_like(emit), z, emit, ax, ay)

    def scaled(self, s):
        w, h = max(1, round(self.w * s)), max(1, round(self.h * s))
        return Sprite(resize(self.rgb, w, h), resize(self.a, w, h),
                      resize(self.emit, w, h),
                      self.ax * w / self.w, self.ay * h / self.h)

    def flipped(self):
        return Sprite(self.rgb[:, ::-1], self.a[:, ::-1], self.emit[:, ::-1],
                      self.w - self.ax, self.ay)

    def rotated(self, deg):
        """Rotate (counter-clockwise) about the anchor; canvas grows."""
        def rot(x):
            return ndi.rotate(x, deg, reshape=True, order=1, mode='constant')
        h0, w0 = self.a.shape
        out = Sprite(rot(self.rgb), np.clip(rot(self.a), 0, 1), np.maximum(rot(self.emit), 0))
        t = math.radians(deg)
        dx, dy = self.ax - w0 / 2, self.ay - h0 / 2
        out.ax = out.w / 2 + dx * math.cos(t) + dy * math.sin(t)
        out.ay = out.h / 2 - dx * math.sin(t) + dy * math.cos(t)
        return out


# ----------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = int(w), int(h)
        self.rgb = np.zeros((self.h, self.w, 3), F32)
        self.a = np.zeros((self.h, self.w), F32)
        self.emit = np.zeros((self.h, self.w, 3), F32)
        self.light = np.zeros((self.h, self.w, 3), F32)

    def stamp(self, s, x, y, haze=0.0, haze_col=(0, 0, 0), emit_gain=1.0,
              light_gain=1.0, dim=1.0, opacity=1.0):
        """Paint sprite `s` with its anchor at (x, y).

        haze       0..1 atmospheric perspective (fades surface, adds airlight)
        emit_gain  multiplies what the camera sees of the sprite's emission
        light_gain multiplies how much it lights its surroundings
        """
        x0, y0 = int(round(x - s.ax)), int(round(y - s.ay))
        sx0, sy0 = max(0, -x0), max(0, -y0)
        sx1, sy1 = min(s.w, self.w - x0), min(s.h, self.h - y0)
        if sx1 <= sx0 or sy1 <= sy0:
            return
        d = (slice(y0 + sy0, y0 + sy1), slice(x0 + sx0, x0 + sx1))
        sl = (slice(sy0, sy1), slice(sx0, sx1))
        a = s.a[sl] * opacity
        ia = (1 - a)[..., None]
        self.rgb[d] = self.rgb[d] * ia + s.rgb[sl] * (opacity * dim * (1 - haze))
        self.a[d] = self.a[d] * ia[..., 0] + a
        em = s.emit[sl] * opacity
        e = em * (emit_gain * (1 - 0.5 * haze))
        if haze > 0:
            e = e + np.asarray(haze_col, F32) * haze * a[..., None]
        self.emit[d] = self.emit[d] * ia + e
        self.light[d] = self.light[d] * ia + em * light_gain

    def splat(self, x, y, r, color, light_gain=1.0):
        """Additive gaussian dot of emission (lanterns, sparks, windows)."""
        R = int(math.ceil(r * 3)) + 1
        xi, yi = int(round(x)), int(round(y))
        x0, x1 = max(0, xi - R), min(self.w, xi + R + 1)
        y0, y1 = max(0, yi - R), min(self.h, yi + R + 1)
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1]
        g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)).astype(F32)
        c = np.asarray(color, F32)
        self.emit[y0:y1, x0:x1] += g[..., None] * c
        if light_gain:
            self.light[y0:y1, x0:x1] += g[..., None] * c * light_gain

    def to_sprite(self, ax=None, ay=None):
        return Sprite(self.rgb.copy(), self.a.copy(), self.emit.copy(), ax, ay)

    def finish(self, bg, ambient=(0.02, 0.03, 0.06), light=((40, 1.0),),
               bloom=((6, 0.3),), bg_light=0.0):
        """Light the surfaces, add bloom, put it over the background.
        light / bloom are lists of (sigma_px, weight)."""
        L = np.zeros_like(self.rgb)
        L += np.asarray(ambient, F32)
        for sig, wgt in light:
            L += wgt * blur(self.light, sig)
        out = bg * (1 - self.a)[..., None]
        if bg_light:
            out = out + bg_light * (L - np.asarray(ambient, F32)) * (1 - self.a)[..., None]
        out = out + self.rgb * L + self.emit
        for sig, wgt in bloom:
            out += wgt * blur(self.emit, sig)
        return out


def tonemap(img, exposure=1.0, grain=0.0, vignette=0.0, rng=None):
    """Linear HDR -> uint8 sRGB (filmic-ish shoulder, optional grain/vignette)."""
    h, w = img.shape[:2]
    x = np.maximum(img, 0) * exposure
    if vignette:
        yy, xx = np.mgrid[0:h, 0:w]
        r2 = ((xx / w - .5) ** 2 + (yy / h - .5) ** 2) / 0.5
        x = x * (1 - vignette * r2)[..., None]
    y = 1 - np.exp(-x)
    y = y ** (1 / GAMMA)
    if grain and rng is not None:
        y = y + (rng.standard_normal((h, w, 1)).astype(F32)) * grain
    return (np.clip(y, 0, 1) * 255 + 0.5).astype(np.uint8)


# ----------------------------------------------------------------- tile
class Tile:
    """Supersampled vector drawing surface (Pillow). Coordinates are in tile
    pixels (floats). Every opaque shape also blacks out emission under it,
    unless given `emit=` (an sRGB colour, scaled by `emit_gain` on export).
    Pass fill=None, emit=colour to draw pure light.
    """

    def __init__(self, w, h, ss=3, emit_gain=4.0):
        self.w, self.h, self.ss = int(math.ceil(w)), int(math.ceil(h)), ss
        size = (self.w * ss, self.h * ss)
        self.im = Image.new('RGB', size, (0, 0, 0))
        self.mask = Image.new('L', size, 0)
        self.em = Image.new('RGB', size, (0, 0, 0))
        self.d = ImageDraw.Draw(self.im, 'RGBA')
        self.dm = ImageDraw.Draw(self.mask)
        self.de = ImageDraw.Draw(self.em)
        self.emit_gain = emit_gain

    def _p(self, pts):
        s = self.ss
        return [(x * s, y * s) for x, y in pts]

    def _apply(self, fn, fill, emit):
        opaque = fill is not None and (len(fill) == 3 or fill[3] == 255)
        if fill is not None:
            fn(self.d, tuple(fill))
            if opaque:
                fn(self.dm, 255)
        if emit is not None:
            fn(self.de, tuple(emit))
        elif opaque:
            fn(self.de, (0, 0, 0))

    def poly(self, pts, fill, emit=None):
        p = self._p(pts)
        self._apply(lambda d, c: d.polygon(p, fill=c), fill, emit)

    def line(self, pts, fill, width=1.0, emit=None):
        p = self._p(pts)
        w = max(1, int(round(width * self.ss)))
        self._apply(lambda d, c: d.line(p, fill=c, width=w, joint='curve'), fill, emit)

    def rect(self, x0, y0, x1, y1, fill, emit=None):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, emit)

    def ellipse(self, cx, cy, rx, ry, fill, emit=None, rot=0.0):
        if rot == 0.0:
            s = self.ss
            box = [(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s]
            if box[2] <= box[0] or box[3] <= box[1]:
                return
            self._apply(lambda d, c: d.ellipse(box, fill=c), fill, emit)
        else:
            self.poly(ellipse_pts(cx, cy, rx, ry, rot), fill, emit)

    def ring(self, cx, cy, rx, ry, fill, width=1.0, rot=0.0, emit=None):
        pts = ellipse_pts(cx, cy, rx, ry, rot, n=28)
        self.line(pts + pts[:1], fill, width, emit)

    def hi(self):
        """Supersampled linear arrays (rgb premultiplied, a, emit)."""
        a = np.asarray(self.mask, F32) / 255.0
        rgb = (np.asarray(self.im, F32) / 255.0) ** GAMMA * a[..., None]
        em = (np.asarray(self.em, F32) / 255.0) ** GAMMA * self.emit_gain
        return rgb, a, em

    def sprite(self, ax=None, ay=None):
        return from_hi(*self.hi(), self.ss, ax, ay)


def from_hi(rgb, a, em, ss, ax=None, ay=None):
    """Box-downsample supersampled arrays into a Sprite."""
    h, w = a.shape
    if ss == 1:
        return Sprite(rgb, a, em, ax, ay)
    W, H = w // ss, h // ss
    return Sprite(resize(rgb, W, H, Image.BOX), resize(a, W, H, Image.BOX),
                  resize(em, W, H, Image.BOX), ax, ay)


def ellipse_pts(cx, cy, rx, ry, rot=0.0, n=24):
    c, s = math.cos(rot), math.sin(rot)
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x * c - y * s, cy + x * s + y * c))
    return out


def save(img8, path, quality=92):
    im = Image.fromarray(img8)
    if str(path).lower().endswith(('.jpg', '.jpeg')):
        im.save(path, quality=quality, subsampling=0, optimize=True)
    else:
        im.save(path)
    return path
