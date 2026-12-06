"""Collective agency: checking candidate scores against a list of requirements, and on small worlds.

    python3 code/agency/toys.py

A mechanism gives each person i a chance p_i of achieving their goal. A score S turns the list
(p_1, ..., p_n) into one number. Three candidates are compared: the total, the minimum (the worst-off
person) and the product.

Nothing here is data. The numbers are chosen to make each example as small as possible.
"""
import itertools
import math

import numpy as np

CANDIDATES = {"total": lambda p: float(np.sum(p)), "minimum": lambda p: float(np.min(p)),
              "product": lambda p: float(np.prod(p))}


# ---------------------------------------------------------------- the requirements, searched for counterexamples

def sign(x, tol=1e-12):
    return 0 if abs(x) < tol else (1 if x > 0 else -1)


def more_is_better(S, rng):
    """Raising one person's chance, with everyone's chance positive, must raise the score."""
    p = rng.uniform(0.05, 0.9, 3)
    q = p.copy()
    q[rng.integers(3)] += 0.05
    return S(q) > S(p) + 1e-12, (p, q)


def no_free_trades(S, rng):
    """Moving chance from a worse-off person to a better-off one must lower the score."""
    p = np.sort(rng.uniform(0.1, 0.8, 3))
    i, j = sorted(rng.choice(3, 2, replace=False))          # p[i] <= p[j]
    q = p.copy()
    q[i] -= 0.05
    q[j] += 0.05
    return S(q) < S(p) - 1e-12, (p, q)


def nobody_shut_out(S, rng):
    """If anyone's chance is zero the score is as low as it can be (the score when everyone's is zero)."""
    p = rng.uniform(0.1, 0.9, 3)
    p[rng.integers(3)] = 0.0
    return abs(S(p) - S(np.zeros(3))) < 1e-12, (p,)


def hard_goals_dont_count(S, rng):
    """Scaling one person's chances by the same factor under both mechanisms must not change the ranking."""
    p, q = rng.uniform(0.1, 0.9, 3), rng.uniform(0.1, 0.9, 3)
    lam = np.ones(3)
    lam[rng.integers(3)] = rng.uniform(0.05, 1.0)
    return sign(S(p) - S(q)) == sign(S(lam * p) - S(lam * q)), (p, q, lam)


def bystanders_dont_matter(S, rng):
    """Changing the chance of someone who fares the same under both mechanisms must not change the ranking."""
    p, q = rng.uniform(0.1, 0.9, 3), rng.uniform(0.1, 0.9, 3)
    c1, c2 = rng.uniform(0.1, 0.9, 2)
    a, b, c, d = p.copy(), q.copy(), p.copy(), q.copy()
    a[2] = b[2] = c1
    c[2] = d[2] = c2
    return sign(S(a) - S(b)) == sign(S(c) - S(d)), (a, b, c, d)


REQUIREMENTS = [more_is_better, no_free_trades, nobody_shut_out, hard_goals_dont_count, bystanders_dont_matter]


def check_requirements(trials=20000, seed=0):
    out = {}
    for name, S in CANDIDATES.items():
        for req in REQUIREMENTS:
            rng = np.random.default_rng(seed)
            fails, example = 0, None
            for _ in range(trials):
                ok, ex = req(S, rng)
                if not ok:
                    fails += 1
                    example = example or ex
            out[name, req.__name__] = (fails, example)
    return out


# ---------------------------------------------------------------- small worlds

def equilibria(payoff, actions):
    """Pure Nash equilibria of a two-player game. payoff[(a1, a2)] = (p_1, p_2)."""
    return [(a1, a2) for a1, a2 in itertools.product(*actions)
            if all(payoff[a1, a2][0] >= payoff[b, a2][0] for b in actions[0])
            and all(payoff[a1, a2][1] >= payoff[a1, b][1] for b in actions[1])]


def arena_price(spectators, victims, start, victims_fall_to):
    """How much each spectator's chance must rise for the arena to raise the score."""
    by_total = victims * (start - victims_fall_to) / spectators
    if victims_fall_to == 0:
        return by_total, math.inf
    loss = victims * (math.log(victims_fall_to) - math.log(start))
    return by_total, start * (math.exp(-loss / spectators) - 1)


if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True)
    print("=== requirements: number of counterexamples found in 20,000 random tries ===")
    res = check_requirements()
    print(f"{'':10s}" + "".join(f"{r.__name__:>26s}" for r in REQUIREMENTS))
    for name in CANDIDATES:
        print(f"{name:10s}" + "".join(f"{res[name, r.__name__][0]:>26d}" for r in REQUIREMENTS))
    print("\none counterexample each:")
    for (name, req), (fails, ex) in res.items():
        if fails:
            print(f"  {name:8s} {req:24s}", *[np.round(e, 2) for e in ex])

    print("\n=== the farmers ===")
    farm = {("farm", "farm"): (0.8, 0.8), ("farm", "raid"): (0.2, 0.9),
            ("raid", "farm"): (0.9, 0.2), ("raid", "raid"): (0.3, 0.3)}
    for label, acts in (("no law", ("farm", "raid")), ("law against raiding", ("farm",))):
        eq = equilibria(farm, (acts, acts))
        p = farm[eq[0]]
        print(f"{label:20s} equilibrium {eq} chances {p} | " +
              " | ".join(f"{n} {S(np.array(p)):.2f}" for n, S in CANDIDATES.items()))

    print("\n=== the parking space ===")
    for label, p in (("lottery", (0.5, 0.5)), ("first come, first served", (1.0, 0.0))):
        print(f"{label:26s} chances {p} | " + " | ".join(f"{n} {S(np.array(p)):.2f}" for n, S in CANDIDATES.items()))
    print("summed over the four joint goals (each driver wants to park, or to drive on), equal weights:")
    for rule in ("lottery", "first come"):
        K = 0.0
        for g1, g2 in itertools.product(("park", "drive on"), repeat=2):
            p = ((0.5, 0.5) if rule == "lottery" else (1.0, 0.0)) if g1 == g2 == "park" else (1.0, 1.0)
            K += 0.25 * math.prod(p)
        print(f"  {rule:12s} K = {K:.4f}")

    print("\n=== the arena: 10,000 spectators, 2 gladiators, everyone starts at 0.5 ===")
    print("gladiators fall to | each spectator must gain at least: by the total, by the product")
    for fall in (0.25, 0.01, 0.0001, 0.0):
        t, p = arena_price(10000, 2, 0.5, fall)
        print(f"  {fall:<8g} | total {t:.6f} | product {'no gain is enough' if p == math.inf else f'{p:.6f}'}")

    print("\n=== the locked room: the fourth person's goal is impossible ===")
    for label, p in (("free society", (0.7, 0.7, 0.7, 0.0)), ("tyranny", (0.9, 0.1, 0.1, 0.0))):
        print(f"{label:14s} | " + " | ".join(f"{n} {S(np.array(p)):.2f}" for n, S in CANDIDATES.items()))

    print("\n=== two planets: rules X and Y, for the same three people, as one person's goals get harder ===")
    X, Y = np.array([0.8, 0.6, 0.7]), np.array([0.9, 0.3, 0.85])
    for label, lam in (("as they are", (1, 1, 1)), ("person 2's chances divided by 10", (1, 0.1, 1)),
                       ("person 1's chances divided by 10", (0.1, 1, 1))):
        lam = np.array(lam)
        print(f"{label:34s} | " + " | ".join(
            f"{n}: X {S(lam * X):.3f}, Y {S(lam * Y):.3f} -> {'X' if S(lam * X) > S(lam * Y) else 'Y'}"
            for n, S in CANDIDATES.items()))

    print("\n=== the extra colonist ===")
    for n in (10, 11):
        p = np.full(n, 0.8)
        print(f"{n} settlers at 0.8 | " + " | ".join(f"{k} {S(p):.4f}" for k, S in CANDIDATES.items()))
