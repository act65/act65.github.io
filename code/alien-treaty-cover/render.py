"""Cover art for "The Treaty of Wai-terra" (portrait, book-cover proportions).

One world, said twice: the left half is ink on paper, the right half is the
same picture in blocks of light. The world is a disc with a koru unfurling
inside it. Both halves carry the same two signatures.

    python3 code/alien-treaty-cover/render.py [--out assets/alien-treaty/cover.jpg] [--width 1600]

Needs numpy, Pillow, scipy and the EB Garamond fonts.
"""
import argparse, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

FONT_DIR = "/usr/share/fonts/truetype/ebgaramond/"
W, H = 1600, 2400
MID = W // 2
CX, CY, RD = MID, 1160, 520          # the world

PAPER = np.array([236, 222, 192.0])
INK = np.array([34, 30, 30.0])
SEA = np.array([27, 52, 78.0])       # indigo ink for the world
TEAL = np.array([90, 240, 215.0])
CREAM = np.array([246, 236, 212.0])
AMBER = np.array([255, 190, 110.0])
BYLINE = "Alexander Telfar"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def noise(shape, sigma, rng):
    n = gaussian_filter(rng.standard_normal(shape), sigma)
    n -= n.mean()
    return n / (np.abs(n).max() + 1e-9)


def new_mask():
    m = Image.new("L", (W, H), 0)
    return m, ImageDraw.Draw(m)


def arr(mask):
    return np.asarray(mask).astype(float) / 255


# ------------------------------------------------------------ the pieces
def world_mask():
    """A disc with a koru cut out of it: a channel that enters at the rim and curls to a bulb."""
    m, d = new_mask()
    d.ellipse([CX - RD, CY - RD, CX + RD, CY + RD], fill=255)
    turns, th0 = 700 / 360, math.radians(200)
    th_max = turns * 2 * math.pi
    for f in np.linspace(-0.04, 1, 1400):
        th = th0 + f * th_max
        r = RD * (1.02 - 0.78 * max(f, 0) ** 0.85) if f > 0 else RD * (1.02 - f * 2)
        w = RD * (0.125 - 0.04 * max(f, 0))
        x, y = CX + r * math.cos(th), CY - r * math.sin(th)
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=0)
    # the bulb at the heart of the curl
    th = th0 + th_max
    r = RD * 0.24
    x, y = CX + r * math.cos(th), CY - r * math.sin(th)
    b = RD * 0.10
    d.ellipse([x - b, y - b, x + b, y + b], fill=0)
    return arr(m)


def spline(pts, n=40):
    P = np.array([pts[0]] + list(pts) + [pts[-1]], float)
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return np.array(out)


def signature_mask(x0, y0, length, seed=3, width=6):
    """The human hand: a tall first stroke, a run of small letters, a tail, an underline."""
    rng = np.random.default_rng(seed)
    m, d = new_mask()
    k = length / 330
    strokes = [
        [(0, 25), (40, -30), (78, -92), (66, -20), (56, 38), (74, 6), (98, -30), (112, 8),
         (128, -24), (141, 8), (160, -14), (168, -46), (156, -8), (184, 6), (208, -16),
         (224, 8), (246, -10), (270, 2), (335, -34)],
        [(18, 58), (120, 46), (230, 44), (340, 28)],
        [(196, -62), (214, -70)],
    ]
    for st in strokes:
        pts = spline([(x0 + x * k + rng.normal(0, 1.2), y0 + y * k + rng.normal(0, 1.2)) for x, y in st])
        for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
            w = max(2.0, width * (1.15 - 0.16 * math.hypot(xb - xa, yb - ya)))
            d.line([xa, ya, xb, yb], fill=255, width=int(round(w)))
            d.ellipse([xb - w / 2, yb - w / 2, xb + w / 2, yb + w / 2], fill=255)
    return arr(m)


def glyph(d, x, y, s, rng, depth=2):
    """Blocks inside blocks."""
    def rec(x, y, s, k):
        if k == 0 or (k < depth and rng.random() < 0.35):
            if rng.random() < 0.62:
                g = max(1, s * 0.12)
                d.rectangle([x + g, y + g, x + s - g, y + s - g], fill=255)
            return
        for dx in (0, 1):
            for dy in (0, 1):
                rec(x + dx * s / 2, y + dy * s / 2, s / 2, k - 1)
    rec(x, y, s, depth)


def envoy_mask(x0, y0, seed=11, s=46, n=6):
    """The Envoy's mark. One seed, so it is the same wherever it is set down."""
    rng = np.random.default_rng(seed)
    m, d = new_mask()
    for i in range(n):
        glyph(d, x0 + i * (s + 8), y0 + (9 if i % 2 else 0), s, rng, depth=3)
    return arr(m)


def blocks(mask, cell=50, depth=2):
    """Re-say a mask as a quadtree of blocks."""
    m, d = new_mask()

    def rec(x, y, s, k):
        cov = mask[int(y):int(y + s), int(x):int(x + s)].mean()
        if cov < 0.10:
            return
        if cov > 0.88 or k == 0:
            if cov > 0.5:
                g = max(1.0, s * 0.09)
                d.rectangle([x + g, y + g, x + s - g, y + s - g], fill=255)
            return
        for dx in (0, 1):
            for dy in (0, 1):
                rec(x + dx * s / 2, y + dy * s / 2, s / 2, k - 1)

    for y in range(CY - RD - cell, CY + RD + cell, cell):
        for x in range(MID, CX + RD + cell, cell):
            rec(x, y, cell, depth)
    return arr(m)


def text_mask(lines):
    m, d = new_mask()
    for text, f, y in lines:
        d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=255)
    return arr(m)


# ------------------------------------------------------------ the picture
def over(rgb, mask, colour):
    return rgb * (1 - mask[..., None]) + colour * mask[..., None]


def glow(rgb, mask, colour, k=1.0):
    out = rgb + mask[..., None] * colour * 0.9 * k
    for sig, a in ((3, 0.6), (16, 0.45), (70, 0.35)):
        out += gaussian_filter(mask, sig)[..., None] * colour * a * k
    return out


def render(width=W, seed=7):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    left = (xx < MID).astype(float)

    # left: paper
    paper = np.ones((H, W, 3)) * PAPER
    paper += (noise((H, W), 70, rng) * 9 + noise((H, W), 6, rng) * 4 + rng.standard_normal((H, W)) * 2.2)[..., None]
    edge = np.minimum.reduce([xx, yy, H - 1 - yy])
    paper -= (np.clip(1 - edge / 110, 0, 1) ** 2 * 30)[..., None] * np.array([1, 1.05, 1.25])
    # right: the dark, with a few stars
    dark = np.ones((H, W, 3)) * np.array([7, 11, 18.0])
    dark += (np.exp(-(((xx - 1250) / 900) ** 2 + ((yy - 1100) / 1300) ** 2)) * 10)[..., None] * np.array([0.6, 1, 1.3])
    stars = np.zeros((H, W))
    for _ in range(260):
        x, y = rng.integers(MID + 10, W - 4), rng.integers(4, H - 4)
        stars[y, x] = rng.uniform(0.3, 1.0) ** 2
    stars = gaussian_filter(stars, 1.1) * 9

    world = world_mask()
    title = text_mask([("The Treaty of", font("EBGaramondSC12-Regular.ttf", 74), 150),
                       ("Wai-terra", font("EBGaramondSC12-Regular.ttf", 236), 214),
                       (BYLINE, font("EBGaramondSC12-Regular.ttf", 50), 2236)])
    sy = 1960
    sig = signature_mask(118, sy, 300)
    env = envoy_mask(460, sy - 44)
    shift = lambda m: np.roll(m, MID, axis=1)                  # same marks, set down on the other half

    # ink on paper
    wash = 0.86 + 0.14 * noise((H, W), 25, rng) + 0.05 * noise((H, W), 2, rng)
    sphere = np.clip(1 - 0.22 * ((xx - CX + 250) ** 2 + (yy - CY + 250) ** 2) / RD ** 2, 0.6, 1)   # lighter toward the lamp
    L = paper
    L = over(L, gaussian_filter(world, 0.8) * np.clip(wash * (1.12 - 0.3 * sphere), 0, 1), SEA)
    # faint parallels, so the disc reads as a globe
    par, pd = new_mask()
    for k in range(-7, 8):
        lat = k / 8
        ry = RD * 0.13 * math.cos(lat * math.pi / 2)
        rx = RD * math.sqrt(max(0, 1 - lat ** 2))
        pd.arc([CX - rx, CY + lat * RD - ry, CX + rx, CY + lat * RD + ry], 0, 180, fill=255, width=2)
    L = over(L, arr(par) * world * 0.22, PAPER)
    L = over(L, gaussian_filter(title + sig, 0.6), INK)
    L = over(L, gaussian_filter(env, 0.5), np.array([20, 104, 98.0]))
    # light on the dark
    seam = np.clip((xx - MID) / 46, 0, 1)
    R = (dark + stars[..., None]) * (0.5 + 0.5 * seam)[..., None]
    R = glow(R, blocks(world), TEAL)
    R = glow(R, title, CREAM, 0.9)
    R = glow(R, shift(sig), AMBER, 0.9)
    R = glow(R, shift(env), TEAL)

    rgb = L * left[..., None] + R * (1 - left[..., None])
    # the paper lies on top: its edge throws a shadow one way and catches the light the other
    spill = gaussian_filter(blocks(world), 120) * left * np.exp(-(MID - xx) / 260)
    rgb += spill[..., None] * TEAL * 0.9
    v = 1 - 0.30 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3
    rgb = rgb * v[..., None] + rng.standard_normal((H, W, 1)) * 2.2
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    if width != W:
        img = img.resize((width, round(H * width / W)), Image.LANCZOS)
    return img


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="assets/alien-treaty/cover.jpg")
    ap.add_argument("--width", type=int, default=W)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    render(a.width, a.seed).save(a.out, quality=92)
    print("wrote", a.out)
