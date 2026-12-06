"""Three small problems solved exactly with the Bayesian Bellman equation.

    python3 code/bayes-bellman/maze.py            # print the numbers
    python3 code/bayes-bellman/maze.py --plot     # also draw the figures into assets/bayes-bellman/

All three are set in a corridor. You start in the middle. A reward of 1 is paid on reaching the
goal, and a reward one step later is worth GAMMA times as much.

1. The signpost. The goal is at the left end or the right end, L steps away. A signpost d steps
   down a side passage says which. Belief: one number, p = P(goal is on the right).
2. The pings. No signpost. Every step you hear a ping from the goal's side, which is right with
   probability ACC. Belief: p again, which now drifts as you walk.
3. The door. The goal is always in the same place: 3 steps away through a door, or 9 steps the long
   way round. The door opens with an unknown probability theta each time you try it, and a failed
   try wastes 2 steps. You make the trip again and again. Belief: how many times it has opened and
   failed.
4. The wrong model. The door player again, in a world where the door is jammed for the first 20
   trips and then repaired. Its belief (one fixed theta) cannot describe that.
"""
import sys
from functools import lru_cache

import numpy as np

GAMMA = 0.9
L = 4            # steps from the start to either end
D = 1            # steps from the start to the signpost
ACC = 0.65       # how often a ping points the right way


# ---------------------------------------------------------------- 1. the signpost

def signpost_solver(gamma=GAMMA, L=L, d=D, horizon=40):
    """The Bayesian Bellman equation over (where you are, what you believe), solved by recursion.

    Positions: -L..L along the corridor, and ('side', k) for k steps down the side passage.
    Belief p = P(goal on the right). Reaching an end tells you whether the goal is there, and
    reaching the sign tells you where it is, so p only ever moves to 0 or 1.
    """
    @lru_cache(maxsize=None)
    def V(pos, p, t):
        if t == horizon:
            return 0.0
        best = 0.0
        for nxt in moves(pos):
            if nxt == L:                                   # the right end: found with probability p
                val = p * 1.0 + (1 - p) * gamma * V(nxt, 0.0, t + 1)
            elif nxt == -L:
                val = (1 - p) * 1.0 + p * gamma * V(nxt, 1.0, t + 1)
            elif nxt == ("side", d):                       # the sign: belief jumps to 0 or 1
                val = p * gamma * V(nxt, 1.0, t + 1) + (1 - p) * gamma * V(nxt, 0.0, t + 1)
            else:
                val = gamma * V(nxt, p, t + 1)
            best = max(best, val)
        return best

    def moves(pos):
        if isinstance(pos, tuple):
            k = pos[1]
            return [("side", k + 1)] * (k < d) + [("side", k - 1) if k > 1 else 0]
        out = [x for x in (pos - 1, pos + 1) if -L <= x <= L]
        return out + ([("side", 1)] if pos == 0 else [])

    return lambda p: V(0, round(float(p), 12), 0) * 1.0


def signpost_lines(p, gamma=GAMMA, L=L, d=D):
    """The three plans written out by hand, as a check: head right, head left, read the sign."""
    right = p * gamma ** (L - 1) + (1 - p) * gamma ** (3 * L - 1)
    left = (1 - p) * gamma ** (L - 1) + p * gamma ** (3 * L - 1)
    sign = gamma ** (2 * d + L - 1) + 0 * p
    return right, left, sign


# ---------------------------------------------------------------- 2. the pings

def pings(gamma=GAMMA, L=L, acc=ACC, K=14, sweeps=400):
    """Value iteration over (position x, evidence k). k = pings for right minus pings for left.

    p(k) = 1 / (1 + ((1-acc)/acc)^k). Evidence is capped at +-K, far beyond where it matters.
    Actions: step left, step right, or stand still and listen.
    """
    ks = np.arange(-K, K + 1)
    p = 1 / (1 + ((1 - acc) / acc) ** ks)
    xs = np.arange(-L, L + 1)
    V = np.zeros((len(xs), len(ks)))
    Q = np.zeros((3, len(xs), len(ks)))
    for _ in range(sweeps):
        for i, x in enumerate(xs):
            for j, k in enumerate(ks):
                if abs(x) == L:
                    continue                                # at an end the game is over or p is known
                pr = p[j]
                up, down = min(j + 1, len(ks) - 1), max(j - 1, 0)
                p_up = pr * acc + (1 - pr) * (1 - acc)      # chance the next ping says "right"
                for a, step in enumerate((-1, 0, 1)):
                    nx = x + step
                    if nx == L:      # found with probability pr, otherwise you now know it is on the left
                        q = pr + (1 - pr) * gamma ** (2 * L)
                    elif nx == -L:
                        q = (1 - pr) + pr * gamma ** (2 * L)
                    else:
                        ni = i + step
                        q = gamma * (p_up * V[ni, up] + (1 - p_up) * V[ni, down])
                    Q[a, i, j] = q
                V[i, j] = Q[:, i, j].max()
    return xs, ks, p, V, Q


def pings_long(L, acc, gamma, K=60, tol=1e-12):
    """The pings maze for any corridor length, vectorised. Returns Q[action, position, evidence]."""
    ks = np.arange(-K, K + 1)
    pr = 1 / (1 + ((1 - acc) / acc) ** ks)
    p_up = pr * acc + (1 - pr) * (1 - acc)
    up, down = np.minimum(np.arange(len(ks)) + 1, len(ks) - 1), np.maximum(np.arange(len(ks)) - 1, 0)
    V = np.zeros((2 * L + 1, len(ks)))
    right_end = pr + (1 - pr) * gamma ** (2 * L)
    left_end = (1 - pr) + pr * gamma ** (2 * L)
    while True:
        nxt = gamma * (p_up * V[:, up] + (1 - p_up) * V[:, down])       # value of arriving at each square
        Q = np.stack([nxt[:-2], nxt[1:-1], nxt[2:]])                    # step left, listen, step right
        Q[0, 0], Q[2, -1] = left_end, right_end
        new = Q.max(0)
        if np.abs(new - V[1:-1]).max() < tol:
            return ks, pr, Q
        V[1:-1] = new


def dither(L, acc, gamma, runs=20000, seed=0, true_acc=None, cap=10 ** 6):
    """Play the best policy with the goal on the right. How long does it take, and how much does it wander?

    true_acc: how often the pings are really right, if that differs from what the player believes (acc).
    """
    true_acc = acc if true_acc is None else true_acc
    ks, pr, Q = pings_long(L, acc, gamma)
    K = (len(ks) - 1) // 2
    rng = np.random.default_rng(seed)
    steps, turns, listens, far = [], [], [], []
    for _ in range(runs):
        x = k = t = n_turn = n_listen = 0
        last, worst, known = 0, 0, False
        while x != L and t < cap:
            if known or x == -L:                       # been to the empty end: walk straight back
                known, move = True, 1
            else:
                q = Q[:, x + L - 1, k + K]
                best = np.flatnonzero(q > q.max() - 1e-12)
                move = int(rng.choice(best)) - 1
            n_listen += move == 0
            n_turn += (move != 0 and last != 0 and move != last)
            last = move or last
            x += move
            k = int(np.clip(k + (1 if rng.random() < true_acc else -1), -K, K))
            worst = min(worst, x)
            t += 1
        steps.append(t); turns.append(n_turn); listens.append(n_listen); far.append(-worst)
    steps = np.array(steps)
    return dict(mean_steps=steps.mean(), extra=steps.mean() - L, median_extra=np.median(steps) - L,
                p95_extra=np.percentile(steps, 95) - L, turns=np.mean(turns), listens=np.mean(listens),
                wrong_way=np.mean(far), hit_wrong_end=np.mean(np.array(far) == L))


# ---------------------------------------------------------------- 3. the door

LONG, SHORT, WASTED = 9, 3, 2   # steps: the long way round; through the door when it opens; lost on a failed try
DOOR_GAMMA = 0.99                # the trip repeats, so the door player looks further ahead


def door(gamma=DOOR_GAMMA, N=400):
    """V(w, f): value with the door having opened w times and failed f times, prior Beta(1, 1).

    Going the long way teaches nothing, so once it is the better choice it stays the better choice,
    and its value is that of taking the long way for ever.
    """
    around = gamma ** (LONG - 1) / (1 - gamma ** LONG)          # reward at the end of each trip, for ever
    V = np.zeros((N + 2, N + 2))
    try_door = np.zeros((N + 1, N + 1), dtype=bool)
    for n in range(N, -1, -1):
        for w in range(n + 1):
            f = n - w
            m = (w + 1) / (n + 2)                               # posterior mean of theta
            if n == N:                                          # far out: act on the mean
                known = (m * gamma ** (SHORT - 1) + (1 - m) * gamma ** (LONG + WASTED - 1)) / \
                        (1 - m * gamma ** SHORT - (1 - m) * gamma ** (LONG + WASTED))
                V[w, f] = max(around, known)
                try_door[w, f] = known > around
                continue
            q = m * gamma ** (SHORT - 1) * (1 + gamma * V[w + 1, f]) + \
                (1 - m) * gamma ** (LONG + WASTED - 1) * (1 + gamma * V[w, f + 1])
            V[w, f] = max(around, q)
            try_door[w, f] = q > around
    return V, try_door, around


def door_break_even(gamma=DOOR_GAMMA):
    """The theta at which the door and the long way are worth the same, if theta were known."""
    lo, hi = 0.0, 1.0
    around = gamma ** (LONG - 1) / (1 - gamma ** LONG)
    for _ in range(60):
        m = (lo + hi) / 2
        known = (m * gamma ** (SHORT - 1) + (1 - m) * gamma ** (LONG + WASTED - 1)) / \
                (1 - m * gamma ** SHORT - (1 - m) * gamma ** (LONG + WASTED))
        lo, hi = (m, hi) if known < around else (lo, m)
    return lo


def chance_of_giving_up(theta, try_door, N=300):
    """If the door really opens with probability theta, how often does the best player abandon it?"""
    reach = {(0, 0): 1.0}
    gave_up = 0.0
    for n in range(N):
        nxt = {}
        for (w, f), pr in reach.items():
            if not try_door[w, f]:
                gave_up += pr
                continue
            nxt[(w + 1, f)] = nxt.get((w + 1, f), 0) + pr * theta
            nxt[(w, f + 1)] = nxt.get((w, f + 1), 0) + pr * (1 - theta)
        reach = nxt
    return gave_up


# ---------------------------------------------------------------- 4. the wrong model

TRIP = {"open": SHORT, "fail": LONG + WASTED, "around": LONG}      # steps per trip


def play_door(theta_at, try_door, trips, explore, luck):
    """One life of the door player. theta_at(t) is the door's real chance of opening on trip t.

    explore: on this share of trips the player tries the door whatever its beliefs say.
    luck: two rows of uniform random numbers, one for the door and one for the random tries, so
    that two players can be compared on the same run of luck.
    Returns the number of steps taken on each trip.
    """
    w = f = 0
    steps = np.empty(trips)
    for t in range(trips):
        if try_door[min(w, 399), min(f, 399)] or luck[1, t] < explore:
            if luck[0, t] < theta_at(t):
                w, steps[t] = w + 1, TRIP["open"]
            else:
                f, steps[t] = f + 1, TRIP["fail"]
        else:
            steps[t] = TRIP["around"]
    return steps


def wrong_model(trips=300, repaired_at=20, after=0.9, explore=0.1, runs=4000, seed=0):
    """Average steps per trip, for the best player and for one that also tries the door at random.

    'repaired': the door never opens for the first `repaired_at` trips, then opens `after` of the time.
    'as believed': the door has one fixed theta, drawn uniformly, which is what the player assumes.
    """
    _, try_door, _ = door()
    out = {}
    for world in ("repaired", "as believed"):
        for name, eps in (("best for its beliefs", 0.0), ("also tries at random", explore)):
            total, value = np.zeros(trips), 0.0
            rng = np.random.default_rng(seed)          # the same luck for both players
            for _ in range(runs):
                if world == "repaired":
                    theta_at = lambda t: 0.0 if t < repaired_at else after
                else:
                    th = rng.random()
                    theta_at = lambda t, th=th: th
                steps = play_door(theta_at, try_door, trips, eps, rng.random((2, trips)))
                total += steps
                value += (DOOR_GAMMA ** (np.cumsum(steps) - 1)).sum()      # reward 1 at the end of each trip
            out[world, name] = total / runs, value / runs
    return out


# ---------------------------------------------------------------- report

if __name__ == "__main__":
    print("=== 1. the signpost ===")
    V = signpost_solver()
    for p in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
        r, l, s = signpost_lines(p)
        print(f"p={p:.1f}: solver {V(p):.4f} | by hand: head right {r:.4f}, head left {l:.4f}, read sign {s:.4f}")
    g = GAMMA
    q_star = (g ** (2 * D + L - 1) - g ** (3 * L - 1)) / (g ** (L - 1) - g ** (3 * L - 1))
    r, l, s = signpost_lines(0.5)
    print(f"read the sign when less than {q_star:.3f} sure | at p=0.5 the sign is worth {s - r:.4f} "
          f"({(s - r) / r:.1%} more than guessing)")
    print(f"value if someone told you the answer for free: {g ** (L - 1):.4f}")

    print("\n=== 2. the pings ===")
    xs, ks, p, Vp, Q = pings()
    i0, j0 = list(xs).index(0), list(ks).index(0)
    names = ["left", "listen", "right"]
    print(f"value at the start, no evidence: {Vp[i0, j0]:.4f} (guessing with no pings: {signpost_lines(0.5)[0]:.4f})")
    for x in xs[1:-1]:
        i = list(xs).index(x)
        row = "".join("LR."[[0, 2, 1].index(int(Q[:, i, j].argmax()))] for j in range(j0 - 6, j0 + 7))
        print(f"x={x:+d}: evidence -6..+6 -> {row}")
    for k in range(0, 5):
        print(f"evidence {k}: p = {p[j0 + k]:.3f}")

    print("\n=== 2b. does it dither? goal on the right, discount 0.99 for the long corridors ===")
    for L_, acc_, g_, runs_ in ((4, 0.65, 0.9, 20000), (100, 0.65, 0.99, 2000), (100, 0.55, 0.99, 2000)):
        d = dither(L_, acc_, g_, runs=runs_)
        print(f"corridor {L_}, pings right {acc_:.0%}: {d['mean_steps']:.1f} steps on average ({d['extra']:.1f} more than the "
              f"minimum, median {d['median_extra']:.0f}), {d['turns']:.1f} turns, stands still {d['listens']:.1f} times, "
              f"reaches the wrong end {d['hit_wrong_end']:.0%} of the time")

    print("\n=== 3. the door ===")
    Vd, try_door, around = door()
    print(f"long way for ever: {around:.4f} | value at the start: {Vd[0, 0]:.4f}")
    be = door_break_even()
    print(f"break-even theta if known: {be:.3f}")
    for w in range(0, 4):
        fmax = max((f for f in range(0, 200) if try_door[w, f]), default=-1)
        m = (w + 1) / (w + fmax + 2) if fmax >= 0 else float("nan")
        print(f"after {w} opens: keeps trying through {fmax} failures (believed chance then {m:.3f})")
    for theta in (0.1, 0.2, 0.3, 0.5, 0.7, 0.9):
        print(f"true theta {theta}: gives up on the door with probability {chance_of_giving_up(theta, try_door):.3f}")
    counts = [(n + 1) * (n + 2) // 2 for n in (10, 100, 1000)]
    print("beliefs reachable in 10, 100, 1000 tries, one door:", counts,
          "| three doors, 100 tries each:", ((101 * 102) // 2) ** 3)


    print("\n=== 4. the wrong model ===")
    res = wrong_model()
    for (world, name), (steps, value) in res.items():
        print(f"{world:12s} | {name:22s} | steps per trip: trips 1-20 {steps[:20].mean():.2f}, "
              f"trips 21-100 {steps[20:100].mean():.2f}, trips 201-300 {steps[200:].mean():.2f} | discounted reward {value:.3f}")


# ---------------------------------------------------------------- figures

def _style(ax, ink="#191919", muted="#666666", grid="#e6e6e6"):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(grid)
    ax.tick_params(colors=muted)


def plot_all():
    import os
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    ink, muted, grid = "#191919", "#666666", "#e6e6e6"
    blue, orange, aqua = "#257de0", "#f47230", "#00b894"
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.normpath(os.path.join(here, "..", "..", "assets", "bayes-bellman"))

    # --- the corridor
    fig, ax = plt.subplots(figsize=(8, 2.6), dpi=160)
    for x in range(-L, L + 1):
        ax.add_patch(Rectangle((x - 0.5, -0.5), 1, 1, fc="white", ec=grid, lw=1.5))
    for k in range(1, D + 1):
        ax.add_patch(Rectangle((-0.5, k - 0.5), 1, 1, fc="white", ec=grid, lw=1.5))
    ax.text(0, 0, "you", ha="center", va="center", fontsize=11, color=ink)
    ax.text(0, D, "sign", ha="center", va="center", fontsize=11, color=aqua, weight="bold")
    ax.text(-L, 0, "?", ha="center", va="center", fontsize=16, color=orange, weight="bold")
    ax.text(L, 0, "?", ha="center", va="center", fontsize=16, color=blue, weight="bold")
    ax.text(-L, -0.95, "goal here\nwith probability 1 − p", ha="center", va="top", fontsize=9, color=muted)
    ax.text(L, -0.95, "goal here\nwith probability p", ha="center", va="top", fontsize=9, color=muted)
    ax.set_xlim(-L - 1.2, L + 1.2)
    ax.set_ylim(-2.1, D + 0.8)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "corridor.png"))

    # --- value against belief
    ps = np.linspace(0, 1, 401)
    r, l, s = signpost_lines(ps)
    fig, ax = plt.subplots(figsize=(8, 4.3), dpi=160)
    ax.plot(ps, r, color=blue, lw=1.5, ls=(0, (4, 3)), label="head right")
    ax.plot(ps, l, color=orange, lw=1.5, ls=(0, (4, 3)), label="head left")
    ax.plot(ps, s, color=aqua, lw=1.5, ls=(0, (4, 3)), label="read the sign first")
    ax.plot(ps, np.maximum(np.maximum(r, l), s), color=ink, lw=2.5, label="the best of the three: the value of the belief")
    ax.legend(frameon=False, loc="lower center", fontsize=10, labelcolor=ink)
    ax.annotate("", xy=(0.5, s[200]), xytext=(0.5, r[200]), arrowprops=dict(arrowstyle="<->", color=muted, lw=1.2))
    ax.text(0.515, (s[200] + r[200]) / 2, "what the sign is worth", color=muted, va="center", fontsize=9)
    ax.set_xlabel("Belief p that the goal is on the right", color=ink)
    ax.set_ylabel("Value", color=ink)
    ax.set_title("The value of a belief", loc="left", color=ink, fontsize=13)
    ax.set_xlim(0, 1)
    ax.set_ylim(0.2, 0.76)
    ax.grid(True, axis="y", color=grid, lw=1)
    _style(ax)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "value-of-belief.png"))

    # --- pings: the state space (position x belief), what to do in each square, and four example walks
    xs, ks, p, Vp, Q = pings()
    j0 = list(ks).index(0)
    fig, ax = plt.subplots(figsize=(8, 5.6), dpi=160)
    for i, x in enumerate(xs):
        if abs(x) == L:
            continue
        for j in range(j0 - 6, j0 + 7):
            a = int(Q[:, i, j].argmax())
            tie = abs(Q[0, i, j] - Q[2, i, j]) < 1e-9
            colour = "#e4e4e4" if tie else ("#fbd5c1" if a == 0 else "#c4daf6")
            ax.add_patch(Rectangle((x - 0.47, ks[j] - 0.47), 0.94, 0.94, fc=colour, ec="white", lw=1))
            ax.text(x, ks[j], "" if tie else ("←" if a == 0 else "→"), ha="center", va="center",
                    color=muted if tie else (orange if a == 0 else blue), fontsize=11)
    e = L - 0.25                                          # where a walk leaves the picture for an end of the corridor
    walks = [
        ("A: every ping says right", ink, 0.14, [(0, 0), (1, 1), (2, 2), (3, 3), (e, 3.75)]),
        ("B: turns round once", "#7b4fd6", 0.0, [(0, 0), (1, -1), (0, -2), (-1, -3), (-2, -4), (-3, -5), (-e, -5.75)]),
        ("C: dithers, then commits", aqua, -0.14, [(0, 0), (1, -1), (0, 0), (-1, 1), (0, 2), (1, 1), (2, 2), (3, 1), (e, 1.75)]),
        ("D: commits to the wrong end", "#c0392b", -0.14, [(0, 0), (1, 1), (2, 0), (3, -1), (e, -1.75)]),
    ]
    for name, colour, off, walk in walks:
        wx, wk = zip(*walk)
        wk = np.array(wk) + off
        ax.plot(wx[:-1], wk[:-1], color=colour, lw=2.2, marker="o", ms=5, mfc="white", mec=colour, zorder=5, label=name)
        ax.annotate("", xy=(wx[-1], wk[-1]), xytext=(wx[-2], wk[-2]),
                    arrowprops=dict(arrowstyle="->", color=colour, lw=2.2), zorder=5)
        ax.text(wx[-1] + (0.1 if wx[-1] > 0 else -0.1), wk[-1], name[0], color=colour, fontsize=12, weight="bold",
                ha="left" if wx[-1] > 0 else "right", va="center")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2, fontsize=9, labelcolor=ink)
    ax.set_xlim(-L - 0.1, L + 0.1)
    ax.set_ylim(-6.6, 6.6)
    ax.set_xticks(xs[1:-1])
    ax.set_xticklabels([f"{abs(x)} {'left' if x < 0 else 'right'}" if x else "start" for x in xs[1:-1]], fontsize=9)
    ax.set_yticks(range(-6, 7, 2))
    ax.set_yticklabels([f"{k:+d}  (p = {p[j0 + k]:.2f})" for k in range(-6, 7, 2)], fontsize=9)
    ax.set_xlabel("Where you are", color=ink)
    ax.set_ylabel("What you believe: pings for right minus pings for left", color=ink)
    ax.set_title("Every square is a state: a place and a belief", loc="left", color=ink, fontsize=13)
    _style(ax)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "pings-policy.png"))

    # --- the door: the maze itself
    fig, ax = plt.subplots(figsize=(8, 3.6), dpi=160)
    long_way = [(0, 1), (0, 2), (0, 3), (1, 3), (2, 3), (3, 3), (3, 2), (3, 1)]
    for (x, y) in [(0, 0), (1, 0), (2, 0), (3, 0)] + long_way:
        ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, fc="white", ec=grid, lw=1.5))
    ax.text(0, 0, "you", ha="center", va="center", fontsize=11, color=ink)
    ax.text(3, 0, "goal", ha="center", va="center", fontsize=11, color=ink, weight="bold")
    ax.plot([1.5, 1.5], [-0.5, 0.5], color=orange, lw=5, solid_capstyle="butt")
    ax.text(1.5, -0.75, "door: opens with\nunknown probability", ha="center", va="top", fontsize=9, color=orange)
    ax.annotate("", xy=(2.75, -0.22), xytext=(0.3, -0.22), arrowprops=dict(arrowstyle="->", color=blue, lw=1.8))
    ax.text(4.0, 0, "short way: 3 steps if the door opens.\nIf it doesn't: 2 steps wasted, then the long way.",
            ha="left", va="center", fontsize=9.5, color=blue)
    lx, ly = zip(*([(0, 0.3)] + long_way + [(3, 0.3)]))
    ax.plot(lx, ly, color=aqua, lw=1.8, ls=(0, (4, 3)))
    ax.annotate("", xy=(3, 0.3), xytext=(3, 0.9), arrowprops=dict(arrowstyle="->", color=aqua, lw=1.8))
    ax.text(4.0, 2.5, "long way: 9 steps, always works", ha="left", va="center", fontsize=9.5, color=aqua)
    ax.set_xlim(-1, 10.5)
    ax.set_ylim(-1.7, 3.8)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "door-maze.png"))

    # --- the door: what to do at each belief
    Vd, try_door, around = door()
    be = door_break_even()
    nw, nf = 6, 26
    fig, ax = plt.subplots(figsize=(8, 3.9), dpi=160)
    for w in range(nw):
        for f in range(nf):
            m = (w + 1) / (w + f + 2)
            colour = (blue if m >= be else aqua) if try_door[w, f] else "#d9d9d9"
            ax.add_patch(Rectangle((f - 0.46, w - 0.46), 0.92, 0.92, fc=colour, ec="white", lw=1))
    ax.set_xlim(-0.6, nf - 0.4)
    ax.set_ylim(-0.6, nw - 0.4)
    ax.set_xlabel("Times the door has failed", color=ink)
    ax.set_ylabel("Times it has opened", color=ink)
    ax.set_title("What to do at each belief about the door", loc="left", color=ink, fontsize=13)
    handles = [Rectangle((0, 0), 1, 1, fc=c) for c in (blue, aqua, "#d9d9d9")]
    ax.legend(handles, ["try the door: it looks worth it", "try the door, though it looks not worth it", "go the long way, for good"],
              frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.32), ncol=3, fontsize=8.5, labelcolor=ink)
    ax.set_aspect("equal")
    _style(ax)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "door-policy.png"))

    # --- the wrong model: the door is repaired after 20 trips
    res = wrong_model()
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=160)
    trips = np.arange(1, 301)
    ax.plot(trips, res["repaired", "best for its beliefs"][0], color=ink, lw=2.2, label="best for its beliefs")
    ax.plot(trips, res["repaired", "also tries at random"][0], color=blue, lw=2.2,
            label="the same, but tries the door at random 1 trip in 10")
    ax.axvline(20.5, color=muted, lw=1, ls=(0, (4, 3)))
    ax.text(23, 11.3, "door repaired", color=muted, fontsize=9, va="center")
    ax.axhline(SHORT, color=grid, lw=1)
    ax.text(299, SHORT + 0.25, "3 steps: through the door", color=muted, fontsize=9, ha="right")
    ax.text(299, LONG + 0.25, "9 steps: the long way", color=muted, fontsize=9, ha="right")
    ax.set_xlabel("Trip", color=ink)
    ax.set_ylabel("Steps per trip, averaged over many runs", color=ink)
    ax.set_title("A door that gets repaired", loc="left", color=ink, fontsize=13)
    ax.set_xlim(1, 300)
    ax.set_ylim(2, 12)
    ax.legend(frameon=False, loc="center right", fontsize=9.5, labelcolor=ink)
    ax.grid(True, axis="y", color=grid, lw=1)
    _style(ax)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "wrong-model.png"))
    print("wrote 6 figures to", out)


if __name__ == "__main__" and "--plot" in sys.argv:
    plot_all()
