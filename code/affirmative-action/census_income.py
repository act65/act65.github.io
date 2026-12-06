"""The census numbers quoted in (and a bar chart not used by) "Affirmative Action's Simplistic Approach".

    python3 code/affirmative-action/census_income.py

Data: Stats NZ, 2023 Census, total personal income by ethnic group, from the "Place and ethnic
group summaries" tool (tools.summaries.stats.govt.nz/ethnic-group/maori and .../european).
Counts of usually resident people with a stated income, year ended 31 March 2023. People who
identify with both groups are counted in both. Counts are randomly rounded by Stats NZ.
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE = "#257de0", "#f47230"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "affirmative-action", "census_income.png"))
AGES = "30-64 years"


def load(ages):
    bands, eur, mao = [], [], []
    with open(os.path.join(HERE, "nz_2023_census_income_by_ethnic_group.csv")) as f:
        for row in csv.DictReader(f):
            if row["age_group"] == ages:
                bands.append(row["band"])
                eur.append(float(row["european_count"]))
                mao.append(float(row["maori_count"]))
    eur, mao = np.array(eur), np.array(mao)
    return bands, eur / eur.sum(), mao / mao.sum()


def compare(eur, mao):
    """Chance a random European is in a higher band than a random Maori, a lower one, or the same."""
    higher = sum(eur[i] * mao[:i].sum() for i in range(len(eur)))
    lower = sum(eur[i] * mao[i + 1:].sum() for i in range(len(eur)))
    return higher, lower, 1 - higher - lower


if __name__ == "__main__":
    bands, eur, mao = load(AGES)
    for b, e, m in zip(bands, eur, mao):
        print(f"{b:20s} European {e:.3f}  Maori {m:.3f}")
    hi, lo, same = compare(eur, mao)
    print(f"random European vs random Maori, aged {AGES}: higher band {hi:.3f}, lower band {lo:.3f}, same band {same:.3f}")
    print(f"shared area of the two distributions: {np.minimum(eur, mao).sum():.3f}")
    print(f"100,001+: European {eur[-1]:.3f}, Maori {mao[-1]:.3f};  30,000 or less: European {eur[:3].sum():.3f}, Maori {mao[:3].sum():.3f}")

    labels = [b.replace("$", "").replace(" or less", "\nor less").replace(" or more", "\nor more").replace("-", "\nto ") for b in bands]
    x = np.arange(len(bands))
    w = 0.38
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=160)
    ax.bar(x - w / 2 - 0.01, eur * 100, w, color=BLUE, label="European")
    ax.bar(x + w / 2 + 0.01, mao * 100, w, color=ORANGE, label="Māori")
    for xi, e, m in zip(x, eur, mao):
        ax.text(xi - w / 2 - 0.01, e * 100 + 0.5, f"{e * 100:.0f}", ha="center", fontsize=9, color=INK)
        ax.text(xi + w / 2 + 0.01, m * 100 + 0.5, f"{m * 100:.0f}", ha="center", fontsize=9, color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylabel("Share of each group (%)", color=INK)
    ax.set_xlabel("Personal income for the year (NZ dollars)", color=INK)
    ax.set_title("The same income bands hold people from both groups", loc="left", color=INK, fontsize=13)
    ax.grid(True, axis="y", color=GRID, lw=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=MUTED, length=0)
    ax.legend(frameon=False, loc="upper left", fontsize=10, labelcolor=INK, ncol=2)
    ax.set_ylim(0, max(eur.max(), mao.max()) * 100 + 5)
    fig.text(0.99, 0.01, "People aged 30 to 64 with a stated income. Stats NZ, 2023 Census.",
             ha="right", va="bottom", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT)
    print("wrote", OUT)
