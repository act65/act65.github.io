"""Numbers for "Affirmative Action's Simplistic Approach".

Two groups of equal size. Each person has a disadvantage D. Within a group D is a bell
curve with spread 1; group B's average is `gap` higher than group A's. The quarter of the
whole population with the highest D are "truly disadvantaged". We have help for a quarter.

    python3 code/affirmative-action/proxy.py

Everything is computed by numerical integration, not simulation.
"""
from math import erf, sqrt

import numpy as np

try:
    from scipy.special import erf as _erf
except ImportError:                                   # slower, same numbers
    _erf = np.vectorize(erf)


def Phi(x):
    return 0.5 * (1 + _erf(np.asarray(x, dtype=float) / sqrt(2)))


GRID = np.linspace(-9, 9, 6001)
DX = GRID[1] - GRID[0]


def density(mean):
    return np.exp(-0.5 * (GRID - mean) ** 2) / sqrt(2 * np.pi)


def bisect(f, lo, hi):
    """f is decreasing in its argument; find the root."""
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


def world(gap, noise, share=0.25):
    means = {"A": -gap / 2, "B": gap / 2}
    dens = {g: density(m) for g, m in means.items()}
    above = lambda t: sum(0.5 * (dens[g][GRID > t].sum() * DX) for g in dens)
    t = bisect(lambda t: above(t) - share, -9, 9)                      # who is truly disadvantaged
    truly = GRID > t
    base = {g: dens[g][truly].sum() * DX for g in dens}

    def rates(cut):
        """cut[g] is the threshold on the measured score S = D + noise for group g."""
        out = {}
        for g in dens:
            picked = Phi((GRID - cut[g]) / noise) if noise > 0 else (GRID > cut[g]).astype(float)
            sel = (dens[g] * picked).sum() * DX
            tpr = (dens[g] * picked)[truly].sum() * DX / base[g]
            fpr = (dens[g] * picked)[~truly].sum() * DX / (1 - base[g])
            out[g] = (sel, tpr, fpr)
        return out

    total = lambda cut: 0.5 * sum(r[0] for r in rates(cut).values())
    return means, t, base, rates, total


def show(name, r, base):
    helped_truly = sum(0.5 * base[g] * r[g][1] for g in r)
    helped = sum(0.5 * r[g][0] for g in r)
    line = " | ".join(f"{g}: helped {r[g][0]:.3f}, of the truly disadvantaged {r[g][1]:.3f}, of the rest {r[g][2]:.3f}" for g in r)
    print(f"{name:34s} {line} | all: reaches {helped_truly / sum(0.5 * base[g] for g in base):.3f} of the truly "
          f"disadvantaged; {helped_truly / helped:.3f} of those helped are truly disadvantaged")


if __name__ == "__main__":
    for gap in (0.5, 1.0):
        print(f"\n=== gap between the group averages: {gap} ===")
        print(f"chance a random member of B is worse off than a random member of A: {float(Phi(gap / sqrt(2))):.3f}")
        print(f"share of the variation in disadvantage that is between the groups: {gap**2 / (gap**2 + 4):.3f}")
        noise = 0.7
        means, t, base, rates, total = world(gap, noise)
        print(f"truly disadvantaged: A {base['A']:.3f}, B {base['B']:.3f} (threshold {t:.3f})")

        # 1. the label: help everyone in B (a perfect measure of D is not needed for this rule)
        lab = {"A": (0.0, 0.0, 0.0), "B": (1.0, 1.0, 1.0)}
        show("label: help all of B", lab, base)
        half = {"A": (0.0, 0.0, 0.0), "B": (0.5, 0.5, 0.5)}
        show("label: help half of B at random", half, base)

        # 2. one threshold on a noisy measure, for everyone
        c = bisect(lambda c: total({"A": c, "B": c}) - 0.25, -9, 9)
        show(f"measure (noise {noise}), one threshold", rates({"A": c, "B": c}), base)

        # what a score at the threshold means in each group: P(truly disadvantaged | S = c, group)
        for g, m in means.items():
            post_mean = m + (c - m) / (1 + noise**2)
            post_sd = sqrt(noise**2 / (1 + noise**2))
            print(f"    a score exactly at the threshold, group {g}: chance of being truly disadvantaged "
                  f"{float(1 - Phi((t - post_mean) / post_sd)):.3f}")

        # 3. same proportion from each group
        ca = bisect(lambda c: rates({"A": c, "B": c})["A"][0] - 0.25, -9, 9)
        cb = bisect(lambda c: rates({"A": c, "B": c})["B"][0] - 0.25, -9, 9)
        show("same proportion from each group", rates({"A": ca, "B": cb}), base)

        # 4. equal opportunity: same share of the truly disadvantaged reached in each group
        def cb_for(ca):
            target = rates({"A": ca, "B": ca})["A"][1]
            return bisect(lambda c: rates({"A": c, "B": c})["B"][1] - target, -9, 9)
        ca = bisect(lambda ca: total({"A": ca, "B": cb_for(ca)}) - 0.25, -9, 9)
        show("equal opportunity", rates({"A": ca, "B": cb_for(ca)}), base)

        # equalized odds: is there a pair of cut-offs with the same reach AND the same wrongly-helped rate?
        cs = np.linspace(-6, 7, 2601)
        ra = np.array([rates({"A": c, "B": c})["A"] for c in cs])[::-1]
        rb = np.array([rates({"A": c, "B": c})["B"] for c in cs])[::-1]
        reach = np.linspace(0.05, 0.95, 9001)
        diff = np.interp(reach, rb[:, 1], rb[:, 2]) - np.interp(reach, ra[:, 1], ra[:, 2])
        for i in np.where(np.diff(np.sign(diff)) != 0)[0]:
            helped = (np.interp(reach[i], ra[:, 1], ra[:, 0]) + np.interp(reach[i], rb[:, 1], rb[:, 0])) / 2
            print(f"equalized odds by cut-offs alone: only at reach {reach[i]:.3f}, helping {helped:.3f} of the population")

        # 5. the best guess given score and group (so a score means the same thing in each group)
        #    E[D | S, g] > k  <=>  S > k(1 + noise^2) - mean_g * noise^2
        cut = lambda k: {g: k * (1 + noise**2) - m * noise**2 for g, m in means.items()}
        k = bisect(lambda k: total(cut(k)) - 0.25, -9, 9)
        show("best guess from score and group", rates(cut(k)), base)

        # 6. a perfect measure
        means, t, base, rates, total = world(gap, 0.0)
        show("perfect measure", rates({"A": t, "B": t}), base)
