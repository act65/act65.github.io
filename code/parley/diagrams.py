"""Diagrams for the parley post: communication topologies and what each message carries.

Standard library only. Run from the repo root:
    python3 code/parley/diagrams.py   # -> assets/parley/{topologies,messages}.svg
Colours match the headline figure (parley experiments/demo/plot.py).
"""
from __future__ import annotations

import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "assets" / "parley"
BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#666666"
RING, RR, COMPLETE = "#3fbf9f", "#00987a", "#00705a"
TEXT, TEXT2 = "#191919", "#666666"
FONT = "font-family='Helvetica, Arial, sans-serif'"


def svg(width: int, height: int, body: list[str]) -> str:
    defs = ""
    for name, colour in [("blue", BLUE), ("green", RR), ("orange", ORANGE)]:
        defs += (f"<marker id='arr-{name}' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' "
                 f"markerHeight='7' orient='auto-start-reverse'><path d='M0,0 L10,5 L0,10 z' fill='{colour}'/></marker>")
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {width} {height}' width='{width}' "
            f"height='{height}' {FONT}><defs>{defs}</defs>"
            f"<rect width='{width}' height='{height}' fill='white'/>" + "".join(body) + "</svg>")


def text(x, y, s, size=13, colour=TEXT, anchor="middle", weight="normal", style="normal"):
    return (f"<text x='{x:.1f}' y='{y:.1f}' font-size='{size}' fill='{colour}' text-anchor='{anchor}' "
            f"font-weight='{weight}' font-style='{style}'>{s}</text>")


def sub(s):  # subscript tspan
    return f"<tspan baseline-shift='sub' font-size='75%'>{s}</tspan>"


def line(x1, y1, x2, y2, colour, width=1.5, marker=None, both=False, dash=None):
    m = f" marker-end='url(#arr-{marker})'" if marker else ""
    if marker and both:
        m += f" marker-start='url(#arr-{marker})'"
    d = f" stroke-dasharray='{dash}'" if dash else ""
    return (f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' stroke='{colour}' "
            f"stroke-width='{width}'{m}{d}/>")


def node(x, y, colour, r=9, square=False):
    if square:
        return (f"<rect x='{x - r - 3:.1f}' y='{y - r - 3:.1f}' width='{2 * r + 6}' height='{2 * r + 6}' "
                f"rx='3' fill='white' stroke='{colour}' stroke-width='2.5'/>")
    return f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='{colour}' stroke='white' stroke-width='2'/>"


def shorten(x1, y1, x2, y2, a, b):
    """Segment from (x1,y1) to (x2,y2) trimmed by a at the start and b at the end."""
    d = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    return x1 + a * ux, y1 + a * uy, x2 - b * ux, y2 - b * uy


# ---- figure 1: topologies ---------------------------------------------------------------------

def random_regular(n: int, d: int, seed: int) -> set[tuple[int, int]]:
    """Random d-regular simple graph by the pairing model, retrying until simple."""
    rng = random.Random(seed)
    while True:
        stubs = [i for i in range(n) for _ in range(d)]
        rng.shuffle(stubs)
        edges = {tuple(sorted(stubs[k:k + 2])) for k in range(0, len(stubs), 2)}
        if len(edges) == n * d // 2 and all(a != b for a, b in edges):
            return edges


def topologies(n: int = 10) -> str:
    W, H, R = 230, 300, 72
    panels = [
        ("Star (FedAvg)", BLUE, "server", {(-1, i) for i in range(n)}, 2 * n,
         "every round: x down, Δ up"),
        ("Ring", RING, None, {tuple(sorted((i, (i + 1) % n))) for i in range(n)}, 2 * n,
         "2 neighbours each"),
        ("Random 4-regular", RR, None, random_regular(n, 4, seed=0), 4 * n, "4 neighbours each"),
        ("Complete", COMPLETE, None, {(i, j) for i in range(n) for j in range(i + 1, n)}, n * (n - 1),
         "everyone talks to everyone"),
    ]
    body = []
    for p, (title, colour, server, edges, msgs, note) in enumerate(panels):
        cx, cy = p * W + W / 2, 150
        pos = {i: (cx + R * math.sin(2 * math.pi * i / n), cy - R * math.cos(2 * math.pi * i / n))
               for i in range(n)}
        pos[-1] = (cx, cy)
        for a, b in sorted(edges):
            body.append(line(*pos[a], *pos[b], colour, width=1.3))
        for i in range(n):
            body.append(node(*pos[i], colour))
        if server:
            body.append(node(cx, cy, colour, r=9, square=True))
        body.append(text(cx, 40, title, size=15, weight="bold"))
        body.append(text(cx, 258, f"{msgs} messages per round", size=13))
        body.append(text(cx, 278, note, size=12, colour=TEXT2))
    body.append(text(2 * W, 296, "", size=1))
    return svg(4 * W, H, body)


# ---- figure 2: what is sent -------------------------------------------------------------------

def box(x, y, w, h, colour, lines, size=12.5, fill="white"):
    out = [f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='6' fill='{fill}' stroke='{colour}' stroke-width='2'/>"]
    step = size * 1.35
    y0 = y + h / 2 - step * (len(lines) - 1) / 2 + size * 0.35
    for k, s in enumerate(lines):
        out.append(text(x + w / 2, y0 + k * step, s, size=size))
    return out


def messages() -> str:
    X = [0, 300, 730, 1090]  # panel edges
    H = 440
    body = []
    clients_x = [-95, 0, 95]

    # panel 1: pool the data
    cx = (X[0] + X[1]) / 2
    body.append(text(cx, 30, "Pool the data", size=15, weight="bold"))
    body.append(text(cx, 50, "the naive version", size=12, colour=TEXT2))
    body += box(cx - 95, 75, 190, 60, GRAY, ["one machine trains on", "everyone's data"])
    for dx in clients_x:
        x1, y1, x2, y2 = shorten(cx + dx, 300, cx + dx * 0.6, 135, 22, 4)
        body.append(line(x1, y1, x2, y2, ORANGE, width=2, marker="orange"))
        body.append(node(cx + dx, 300, GRAY, r=13))
    body.append(text(cx, 350, "up: the raw data (images, labels)", size=13, colour=ORANGE, style="italic"))
    body.append(text(cx, 375, "the data leaves its owners", size=12, colour=TEXT2))

    # panel 2: star
    cx = (X[1] + X[2]) / 2
    body.append(text(cx, 30, "Star: FedAvg and friends", size=15, weight="bold"))
    body.append(text(cx, 50, "one round", size=12, colour=TEXT2))
    body += box(cx - 120, 70, 240, 72, BLUE, [
        "g = − aggregate(Δ" + sub("1") + ", …, Δ" + sub("n") + ")",
        "x ← x − optimiser step on g",
    ])
    for dx in clients_x:
        bx, by = cx + dx * 1.05, 300
        x1, y1, x2, y2 = shorten(cx + dx * 0.55 - 8, 142, bx - 8, by, 4, 18)
        body.append(line(x1, y1, x2, y2, BLUE, width=2, marker="blue"))  # down: params
        x1, y1, x2, y2 = shorten(bx + 8, by, cx + dx * 0.55 + 8, 142, 18, 4)
        body.append(line(x1, y1, x2, y2, BLUE, width=2, marker="blue", dash="5 3"))  # up: delta
        body.append(node(bx, by, BLUE, r=13))
    body.append(text(cx - 125, 215, "down (solid):", size=11, colour=BLUE, anchor="end"))
    body.append(text(cx - 125, 233, "x, the params", size=14, colour=BLUE, anchor="end", style="italic"))
    body.append(text(cx + 125, 215, "up (dashed):", size=11, colour=BLUE, anchor="start"))
    body.append(text(cx + 125, 233, "Δ" + sub("i") + " = x" + sub("i") + " − x", size=14,
                     colour=BLUE, anchor="start", style="italic"))
    body.append(text(cx + 125, 250, "after K local steps", size=11, colour=BLUE, anchor="start"))
    body.append(text(cx, 345, "each node: K SGD steps on its own data", size=12.5, colour=TEXT2))
    body.append(text(cx, 375, "aggregate: mean · trimmed mean · median · Krum · …", size=12, colour=TEXT2))
    body.append(text(cx, 393, "optimiser: SGD lr 1 (FedAvg) · Nesterov (DiLoCo) · Adam (FedAdam)",
                     size=12, colour=TEXT2))
    body.append(text(cx, 411, "with DP, each Δ" + sub("i") + " is clipped and noised before it leaves",
                     size=12, colour=TEXT2))

    # panel 3: gossip
    cx = (X[2] + X[3]) / 2
    body.append(text(cx, 30, "Gossip: no server", size=15, weight="bold"))
    body.append(text(cx, 50, "one round, part of a ring", size=12, colour=TEXT2))
    pts = [(cx - 110, 250), (cx, 175), (cx + 110, 250)]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        x1, y1, x2, y2 = shorten(xa, ya, xb, yb, 18, 18)
        body.append(line(x1, y1, x2, y2, RR, width=2, marker="green", both=True))
    for (xa, ya), d in [(pts[0], -1), (pts[2], 1)]:
        body.append(line(xa + d * 17, ya + 10, xa + d * 40, ya + 26, RR, width=2, dash="3 4"))
    for (x, y), name in zip(pts, "jik"):
        body.append(node(x, y, RR, r=13))
    body.append(text(pts[0][0], pts[0][1] + 33, "j", size=13, style="italic"))
    body.append(text(pts[1][0], pts[1][1] - 22, "i", size=13, style="italic"))
    body.append(text(pts[2][0], pts[2][1] + 33, "k", size=13, style="italic"))
    body.append(text(cx - 62, 198, "x" + sub("j") + ", x" + sub("i"), size=14, colour=RR, anchor="end", style="italic"))
    body.append(text(cx + 62, 198, "x" + sub("i") + ", x" + sub("k"), size=14, colour=RR, anchor="start", style="italic"))
    body.append(text(cx, 105, "both ways on every edge:", size=11, colour=RR))
    body.append(text(cx, 122, "each node's params", size=14, colour=RR, style="italic"))
    body += box(cx - 135, 295, 270, 46, RR, [
        "x" + sub("i") + " ← x" + sub("i") + " + Σ" + sub("j") + " W" + sub("ij") + " (x" + sub("j")
        + " − x" + sub("i") + ")",
    ], size=14)
    body.append(text(cx, 360, "each node: K SGD steps, then mix", size=12.5, colour=TEXT2))
    body.append(text(cx, 384, "ClippedGossip: clip(x" + sub("j") + " − x" + sub("i") + ", τ) before mixing",
                     size=12, colour=TEXT2))
    body.append(text(cx, 402, "outer optimiser: a step on x" + sub("i") + "(start) − x" + sub("i") + "(mixed)",
                     size=12, colour=TEXT2))

    for x in X[1:3]:
        body.append(line(x, 20, x, 420, "#e6e6e6", width=1))
    return svg(X[3], H, body)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "topologies.svg").write_text(topologies())
    (OUT / "messages.svg").write_text(messages())
    print("wrote", OUT / "topologies.svg", OUT / "messages.svg")
