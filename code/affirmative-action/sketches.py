"""The two sketches for "Affirmative Action's Simplistic Approach": two groups on an income axis,
far apart and then overlapping. They are sketches, not data, and say so.

    python3 code/affirmative-action/sketches.py

The overlapping sketch uses a gap of half a spread, the same as the post's worked example
(code/affirmative-action/proxy.py).
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE = "#257de0", "#f47230"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "affirmative-action"))


def sketch(name, title, gap, label_shift):
    x = np.linspace(-6, 6, 1200)
    fig, ax = plt.subplots(figsize=(8, 3.2), dpi=160)
    for label, mean, colour, side in (("group B", -gap / 2, ORANGE, -1), ("group A", gap / 2, BLUE, 1)):
        y = np.exp(-0.5 * (x - mean) ** 2)
        ax.fill_between(x, y, color=colour, alpha=0.25, lw=0)
        ax.plot(x, y, color=colour, lw=2)
        ax.text(mean + side * label_shift, 1.07, label, ha="center", va="bottom", fontsize=11, color=INK)
    ax.set_xlim(-6, 6)
    ax.set_ylim(0, 1.32)
    ax.set_yticks([])
    ax.set_xticks([-5.2, 5.2])
    ax.set_xticklabels(["low income", "high income"], fontsize=11)
    ax.set_title(title, loc="left", color=INK, fontsize=13)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=MUTED, length=0)
    fig.text(0.99, 0.01, "A sketch, not data", ha="right", va="bottom", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(os.path.join(OUT, name))
    print("wrote", os.path.join(OUT, name))


if __name__ == "__main__":
    sketch("income_apart.png", "If the label decided everything", 5.6, 0.0)
    sketch("income_overlap.png", "What we actually see", 0.5, 0.9)
