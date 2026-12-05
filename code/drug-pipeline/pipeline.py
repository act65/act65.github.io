"""Worked scenarios for the post "Committed to Fidelity".

A candidate drug has an unknown value mu (millions, if launched today with a full
patent). Tests are noisy looks at mu. Each has a cost, a duration and a noise level.
Launching at time t earns mu * (1 - t/T): the patent clock runs while you test.

    python3 code/drug-pipeline/pipeline.py

All numbers are illustrative.
"""
import numpy as np
from math import erf, exp, pi, sqrt

M0, S0, T = -500.0, 1000.0, 20.0           # prior mean, prior sd, patent life (years)
TESTS = {                                  # cost (millions), years, noise sd
    "simulation": (0.1, 0.1, 2000.0),
    "animal study": (5.0, 1.0, 1000.0),
    "human trial": (300.0, 6.0, 150.0),
}
Phi = lambda z: 0.5 * (1 + erf(z / sqrt(2)))
phi = lambda z: exp(-z * z / 2) / sqrt(2 * pi)

def emax0(m, s):
    """E[max(0, X)] for X ~ N(m, s^2)."""
    return max(m, 0.0) if s <= 0 else m * Phi(m / s) + s * phi(m / s)

def one_test(name, m0=M0, s0=S0, clock=True):
    """Value of running one test then launching iff the posterior mean is positive."""
    c, l, n = TESTS[name]
    spread = s0 ** 2 / sqrt(s0 ** 2 + n ** 2)       # sd of the posterior mean, before the test
    keep = (1 - l / T) if clock else 1.0
    return keep * emax0(m0, spread) - c, spread

def funnel(order, thresholds, n=400_000, seed=0):
    """Run tests in order. Stop and drop if the posterior mean falls below the
    threshold for that stage. After the last test, launch iff posterior mean > 0."""
    rng = np.random.default_rng(seed)
    mu = rng.normal(M0, S0, n)
    mean, var = np.full(n, M0), np.full(n, S0 ** 2)
    alive = np.ones(n, bool); cost = np.zeros(n); t = np.zeros(n)
    for name, th in zip(order, thresholds):
        c, l, noise = TESTS[name]
        y = mu + rng.normal(0, noise, n)
        cost += alive * c; t += alive * l
        k = var / (var + noise ** 2)
        mean = np.where(alive, mean + k * (y - mean), mean)
        var = np.where(alive, (1 - k) * var, var)
        alive &= mean > th
    profit = np.where(alive, mu * (1 - t / T), 0.0) - cost
    return profit.mean(), alive.mean(), cost.mean(), (mu[alive] < 0).mean() if alive.any() else 0.0

if __name__ == "__main__":
    print(f"prior: mean {M0}, sd {S0}; chance a candidate is worth launching {1 - Phi(-M0 / S0):.2f}")
    print(f"launch untested: {max(M0, 0):.0f};  with perfect knowledge, no cost, no delay: {emax0(M0, S0):.1f}")
    print("\none test, then decide")
    for name in TESTS:
        v_free, spread = one_test(name, clock=False)
        v, _ = one_test(name)
        c, l, n = TESTS[name]
        print(f"  {name:13s} cost {c:6.1f}  years {l:4.1f}  noise {n:5.0f} | info alone {v_free + c:6.1f} | minus cost {v_free:7.1f} | minus cost and delay {v:7.1f}")
    print("\npipelines (launch needs the human trial)")
    best = None
    for a in range(-600, 1001, 200):
        for b in range(-200, 1401, 200):
            r = funnel(["simulation", "animal study", "human trial"], [a, b, 0])
            if best is None or r[0] > best[0][0]: best = (r, a, b)
    rows = {
        "trial for every candidate": funnel(["human trial"], [0]),
        "animal study, then trial if it looks good": max((funnel(["animal study", "human trial"], [a, 0]) + (a,) for a in range(-200, 1401, 200)), key=lambda r: r[0]),
        "simulation, then trial if it looks good": max((funnel(["simulation", "human trial"], [a, 0]) + (a,) for a in range(-200, 1401, 200)), key=lambda r: r[0]),
        f"simulation (> {best[1]}), animal (> {best[2]}), trial": best[0],
    }
    for k, r in rows.items():
        p, launched, cost = r[0], r[1], r[2]
        th = f" (threshold {r[4]})" if len(r) > 4 else ""
        print(f"  {k + th:58s} profit {p:7.1f} | launched {launched:5.2f} | spent {cost:6.1f}")

    print("\nthe clock: best three-stage funnel as the trial gets slower")
    base = dict(TESTS)
    for yrs in (3, 6, 10):
        c, _, noise = base["human trial"]
        TESTS["human trial"] = (c, yrs, noise)
        r = max((funnel(["simulation", "animal study", "human trial"], [a, b, 0]) + (a, b)
                 for a in range(-600, 1001, 200) for b in range(-200, 1401, 200)), key=lambda r: r[0])
        print(f"  trial takes {yrs:2d} years: profit {r[0]:5.1f} | launched {r[1]:.2f} | bars {r[4:]}")
    TESTS.update(base)
