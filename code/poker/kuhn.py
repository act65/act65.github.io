"""Kuhn poker, with folding and bluffing, for "Luck vs skill in poker and life".

How many deals does a better player need before they are ahead, 99 times in 100?

    python3 code/poker/kuhn.py            # print the numbers
    python3 code/poker/kuhn.py --plot     # also redraw assets/poker-eval/poker-n-rounds.png

A strategy is four tables, one probability per card (J, Q, K):
  open_bet   as first player: bet (else check)
  call_late  as first player, after checking and being bet at: call (else fold)
  bet_after  as second player, after a check: bet (else check)
  call_bet   as second player, facing a bet: call (else fold)
"""
import sys
from itertools import permutations

import numpy as np

J, Q, K = 0, 1, 2

EQUILIBRIUM = dict(  # one of the game's equilibrium strategies: bluffs a third of the time with a jack
    open_bet=[1 / 3, 0, 1], call_late=[0, 2 / 3, 1], bet_after=[1 / 3, 0, 1], call_bet=[0, 1 / 3, 1])


def sometimes_random(share):
    """Plays the equilibrium strategy, except that a `share` of its decisions are coin flips."""
    return {k: [(1 - share) * e + share * 0.5 for e in EQUILIBRIUM[k]] for k in EQUILIBRIUM}


def deal_outcomes(first, second):
    """Every way one deal can go: a list of (probability, chips won by the first player)."""
    out = []
    for c1, c2 in permutations([J, Q, K], 2):
        deal = 1 / 6
        higher = 1 if c1 > c2 else -1
        b = first["open_bet"][c1]
        # first player bets: second folds (first wins 1) or calls (showdown for 2)
        out.append((deal * b * (1 - second["call_bet"][c2]), +1))
        out.append((deal * b * second["call_bet"][c2], 2 * higher))
        # first player checks
        ba = second["bet_after"][c2]
        out.append((deal * (1 - b) * (1 - ba), higher))                                   # check, check
        out.append((deal * (1 - b) * ba * (1 - first["call_late"][c1]), -1))              # check, bet, fold
        out.append((deal * (1 - b) * ba * first["call_late"][c1], 2 * higher))            # check, bet, call
    return out


def per_deal(a, b):
    """Distribution of A's chips from one deal, with the seats chosen by a coin flip."""
    dist = np.zeros(5)                                    # chips -2 .. +2
    for p, x in deal_outcomes(a, b):
        dist[x + 2] += p / 2
    for p, x in deal_outcomes(b, a):
        dist[-x + 2] += p / 2
    return dist


def chance_ahead(dist, deals):
    """P(A has more chips than B) after each number of deals, by exact convolution."""
    total, out = np.array([1.0]), []
    for n in range(1, deals + 1):
        total = np.convolve(total, dist)
        mid = 2 * n                                       # index of zero chips
        out.append(total[mid + 1:].sum())
    return np.array(out)


def summary(name, opponent, deals=20000):
    dist = per_deal(EQUILIBRIUM, opponent)
    chips = np.arange(-2, 3)
    edge = float(dist @ chips)
    sd = float(np.sqrt(dist @ chips**2 - edge**2))
    wins = float(dist[3:].sum())
    ahead = chance_ahead(dist, deals) if edge > 1e-12 else np.zeros(deals)
    need = int(np.argmax(ahead >= 0.99)) + 1 if (ahead >= 0.99).any() else None
    print(f"{name:10s} wins {wins:.3f} of deals | edge {edge:+.4f} chips a deal (sd {sd:.2f}) | "
          f"ahead after 1 deal {ahead[0]:.3f}, 100 deals {ahead[99]:.3f}, 1000 deals {ahead[999]:.3f} | "
          f"deals to be ahead 99% of the time: {need}")
    return ahead, need


if __name__ == "__main__":
    opponents = [("beginner", sometimes_random(1.0)), ("improver", sometimes_random(0.5)),
                 ("nearly", sometimes_random(0.25)), ("equal", EQUILIBRIUM)]
    results = {name: summary(name, opp) for name, opp in opponents}
    if "--plot" in sys.argv:
        import os
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        ink, muted, grid = "#191919", "#666666", "#e6e6e6"
        colours = {"beginner": "#257de0", "improver": "#f47230", "nearly": "#00b894"}
        labels = {"beginner": "opponent decides at random", "improver": "opponent is random half the time",
                  "nearly": "opponent is random a quarter of the time"}
        fig, ax = plt.subplots(figsize=(8, 4.5), dpi=160)
        n = np.arange(1, 20001)
        for name in ("beginner", "improver", "nearly"):
            ahead, need = results[name]
            ax.plot(n, ahead, color=colours[name], lw=2, label=labels[name])
            if need:
                ax.plot([need], [0.99], "o", ms=7, color=colours[name], mec="white", mew=1.5, zorder=5)
                ax.annotate(f"{need:,} deals", (need, 0.99), textcoords="offset points", xytext=(-8, -18),
                            ha="right", fontsize=10, color=ink)
        ax.axhline(0.99, color=muted, lw=1, ls=(0, (4, 4)))
        ax.text(1.1, 0.995, "99%", fontsize=10, color=muted, va="bottom")
        ax.set_xscale("log")
        ax.set_xlim(1, 20000)
        ax.set_ylim(0.35, 1.03)
        ax.set_xlabel("Deals played", color=ink)
        ax.set_ylabel("Chance the better player is ahead", color=ink)
        ax.set_title("How long skill takes to show", loc="left", color=ink, fontsize=13)
        ax.grid(True, axis="y", color=grid, lw=1)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(grid)
        ax.tick_params(colors=muted)
        ax.set_xticks([1, 10, 100, 1000, 10000])
        ax.set_xticklabels(["1", "10", "100", "1,000", "10,000"])
        ax.legend(frameon=False, loc="lower right", fontsize=10, labelcolor=ink)
        fig.tight_layout()
        here = os.path.dirname(os.path.abspath(__file__))
        dest = os.path.normpath(os.path.join(here, "..", "..", "assets", "poker-eval", "poker-n-rounds.png"))
        fig.savefig(dest)
        print("wrote", dest)
