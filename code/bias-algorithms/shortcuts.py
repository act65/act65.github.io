"""The fourteen pairs of algorithms in "Every Shortcut Leaves a Bias".

For each bias: the proper algorithm, the shortcut, and a small run that shows
what the shortcut saves and what it gets wrong. The post quotes these functions
and the numbers this file prints.

    python3 code/bias-algorithms/shortcuts.py
"""
import itertools
import math
import random
from collections import OrderedDict, deque

import numpy as np

rng = np.random.default_rng(0)
random.seed(0)


def header(name):
    print(f"\n== {name}")


# ---------------------------------------------------------------- 1.1 chunking
def route(graph, start, goal):
    """Proper: breadth-first search. Looks at up to every junction and street."""
    came_from, frontier, looked_at = {start: None}, deque([start]), 0
    while frontier:
        node = frontier.popleft()
        looked_at += 1
        if node == goal:
            break
        for nxt in graph[node]:
            if nxt not in came_from:
                came_from[nxt] = node
                frontier.append(nxt)
    path = []
    while node is not None:
        path.append(node)
        node = came_from[node]
    return path[::-1], looked_at


def route_chunked(chunks, start, goal):
    """Shortcut: one lookup. Returns the cost of a stored leg, or None."""
    return chunks.get((start, goal))


def demo_chunking():
    header("1.1 chunking")
    n = 100                                   # a 100 x 100 grid of junctions
    graph = {(x, y): [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                      if 0 <= x + dx < n and 0 <= y + dy < n] for x in range(n) for y in range(n)}
    home, ice, pool, school = (90, 85), (30, 40), (60, 70), (5, 5)
    path, looked = route(graph, school, home)
    print(f"search school -> home: {len(path) - 1} moves, looked at {looked} of {n * n} junctions")
    chunks = {(school, ice): 60, (ice, pool): 60, (pool, home): 45}
    legs = [route_chunked(chunks, a, b) for a, b in ((school, ice), (ice, pool), (pool, home))]
    print(f"chunked: 3 lookups, legs of {legs} moves")
    print(f"a leg never walked: {route_chunked(chunks, ice, home)}; the turns inside a leg: not stored")


# -------------------------------------------------------------- 1.2 prototypes
def classify_by_memory(memory, labels, x):
    """Proper: compare with every remembered item. n comparisons, n items stored."""
    return labels[np.argmin(((memory - x) ** 2).sum(1))]


def classify_by_prototype(prototypes, x):
    """Shortcut: compare with one prototype per kind. k comparisons, k items stored."""
    return int(np.argmin(((prototypes - x) ** 2).sum(1)))


def demo_prototypes():
    header("1.2 prototypes")
    n = 20000
    # two kinds whose true boundary is curved; a prototype per kind draws a straight one
    x = rng.uniform(-3, 3, (n, 2))
    labels = (x[:, 1] > np.sin(2 * x[:, 0])).astype(int)
    memory, mem_labels, test, test_labels = x[: n // 2], labels[: n // 2], x[n // 2:], labels[n // 2:]
    prototypes = np.stack([memory[mem_labels == k].mean(0) for k in (0, 1)])
    sample = rng.choice(len(test), 2000, replace=False)
    full = np.mean([classify_by_memory(memory, mem_labels, test[i]) == test_labels[i] for i in sample])
    proto = np.array([classify_by_prototype(prototypes, t) for t in test]) == test_labels
    dist = np.abs(test[:, 1] - np.sin(2 * test[:, 0]))          # distance from the true boundary
    print(f"stored: {len(memory)} items vs {len(prototypes)} prototypes")
    print(f"accuracy: memory {full:.2f}, prototypes {proto.mean():.2f}")
    print(f"prototype accuracy far from the boundary {proto[dist > 1.5].mean():.2f}, near it {proto[dist < 0.5].mean():.2f}")


# ----------------------------------------------------------------- 1.3 schemas
def lookup(table, a, b):
    """Proper: a stored fact for every pair. n * n entries; KeyError if never seen."""
    return table[(a, b)]


def predict(features_a, features_b, a, b):
    """Shortcut: work the fact out from d features each. n * d numbers; always answers."""
    return float(features_a[a] @ features_b[b])


def demo_schemas():
    header("1.3 schemas")
    n, d = 200, 3
    U, V = rng.normal(size=(n, d)), rng.normal(size=(n, d))
    truth = U @ V.T
    odd = rng.random((n, n)) < 0.03                 # 3% of pairs don't follow the pattern
    truth[odd] += rng.normal(0, 4, odd.sum())
    seen = rng.random((n, n)) < 0.3
    table = {(a, b): truth[a, b] for a in range(n) for b in range(n) if seen[a, b]}
    # fit d features per item to the seen facts (alternating least squares)
    A, B = rng.normal(size=(n, d)), rng.normal(size=(n, d))
    for _ in range(30):
        for i in range(n):
            A[i] = np.linalg.lstsq(B[seen[i]], truth[i, seen[i]], rcond=None)[0]
        for j in range(n):
            B[j] = np.linalg.lstsq(A[seen[:, j]], truth[seen[:, j], j], rcond=None)[0]
    err = np.abs(A @ B.T - truth)
    unseen = ~seen
    print(f"stored: table {len(table)} of {n * n} facts; schema {2 * n * d} numbers")
    print(f"table answers {seen.mean():.0%} of questions; schema answers 100%")
    print(f"schema error on unseen pairs that fit the pattern {err[unseen & ~odd].mean():.2f}, on those that don't {err[unseen & odd].mean():.2f}")


# -------------------------------------------------------------- 1.4 forgetting
def hits_knowing_future(requests, size):
    """Proper: evict the item needed furthest in the future. Needs the future."""
    nxt, last = [math.inf] * len(requests), {}
    for i in range(len(requests) - 1, -1, -1):
        nxt[i] = last.get(requests[i], math.inf)
        last[requests[i]] = i
    cache, hits = {}, 0
    for i, r in enumerate(requests):
        if r in cache:
            hits += 1
        elif len(cache) >= size:
            del cache[max(cache, key=cache.get)]
        cache[r] = nxt[i]
    return hits / len(requests)


def hits_lru(requests, size):
    """Shortcut: evict the item used least recently. Needs only the past."""
    cache, hits = OrderedDict(), 0
    for r in requests:
        if r in cache:
            hits += 1
            cache.move_to_end(r)
        elif len(cache) >= size:
            cache.popitem(last=False)
        cache[r] = True
    return hits / len(requests)


def demo_forgetting():
    header("1.4 forgetting")
    items = 5000
    p = 1 / np.arange(1, items + 1)
    requests = list(rng.choice(items, 50000, p=p / p.sum()))      # a few items common, most rare
    print(f"room for 100 of {items} items: knowing the future {hits_knowing_future(requests, 100):.2f} of requests found, least-recently-used {hits_lru(requests, 100):.2f}")
    cache, found, asked = OrderedDict(), {"common": 0, "rare": 0}, {"common": 0, "rare": 0}
    for r in requests:
        kind = "common" if r < 100 else "rare" if r >= 1000 else None
        if kind:
            asked[kind] += 1
            found[kind] += r in cache
        if r in cache:
            cache.move_to_end(r)
        elif len(cache) >= 100:
            cache.popitem(last=False)
        cache[r] = True
    print(f"least-recently-used finds {found['common'] / asked['common']:.2f} of requests for the 100 commonest items and {found['rare'] / asked['rare']:.2f} of requests for rare ones")


# --------------------------------------------------------------- 2.1 anchoring
def estimate_exact(candidates, facts):
    """Proper: score every candidate against every fact. len(candidates) * len(facts)."""
    scores = [sum(fit(c) for fit in facts) for c in candidates]
    return candidates[int(np.argmax(scores))]


def estimate_adjust(start, nudge, steps):
    """Shortcut: start somewhere and nudge. `steps` evaluations."""
    guess = start
    for _ in range(steps):
        guess += nudge(guess)
    return guess


def demo_anchoring():
    header("2.1 anchoring")
    truth, rho = 1227, 0.7
    facts = [lambda c, m=m, s=s: -((c - m) / s) ** 2 for m, s in ((1227, 30), (1215, 60), (1239, 60))]
    candidates = list(range(1000, 1500))
    print(f"exact: {estimate_exact(candidates, facts)} after {len(candidates) * len(facts)} evaluations")
    nudge = lambda g: (1 - rho) * (truth - g)
    for start in (1200, 1300):
        print(f"start {start}: " + ", ".join(f"{k} steps -> {estimate_adjust(start, nudge, k):.0f}" for k in (1, 3, 10)))


# ------------------------------------------------------------- 2.2 satisficing
def choose_best(options, evaluate):
    """Proper: evaluate everything. n evaluations."""
    return max(options, key=evaluate), len(options)


def choose_good_enough(options, evaluate, bar):
    """Shortcut: take the first that clears the bar. About 1 / P(clears) evaluations."""
    for looked, option in enumerate(options, 1):
        if evaluate(option) >= bar:
            return option, looked
    return option, looked


def demo_satisficing():
    header("2.2 satisficing")
    quality = rng.random(2000)
    best, looked = choose_best(range(2000), lambda i: quality[i])
    print(f"best: quality {quality[best]:.3f} after {looked} evaluations")
    runs = [choose_good_enough(list(rng.permutation(2000)), lambda i: quality[i], 0.9) for _ in range(2000)]
    print(f"good enough (bar 0.9): quality {np.mean([quality[o] for o, _ in runs]):.3f} after {np.mean([l for _, l in runs]):.1f} evaluations on average")


# --------------------------------------------------- 2.3 question substitution
def demo_substitution():
    header("2.3 question substitution")
    n = 10000
    skill, fluency_only = rng.normal(size=n), rng.normal(size=n)
    performance = skill                                   # the hard question: unknowable at interview
    impression = 0.5 * skill + fluency_only               # the easy question: one cheap measurement
    hired = np.argsort(-impression)[:100]
    ideal = np.argsort(-performance)[:100]
    print(f"correlation between impression and performance: {np.corrcoef(impression, performance)[0, 1]:.2f}")
    print(f"mean performance of the 100 hired on impression {performance[hired].mean():.2f}, of the best 100 {performance[ideal].mean():.2f}")
    print(f"mean fluency-only score of those hired {fluency_only[hired].mean():.2f} (population mean 0)")


# ------------------------------------------------- 2.4 compartmentalisation
def consistent(beliefs, variables):
    """Proper: is there any way for all the beliefs to be true at once? Tries 2 ** n cases."""
    tried = 0
    for values in itertools.product([False, True], repeat=len(variables)):
        tried += 1
        world = dict(zip(variables, values))
        if all(belief(world) for belief in beliefs):
            return True, tried
    return False, tried


def demo_compartments():
    header("2.4 compartmentalisation")
    health = list("abcdefghij")
    me = list("klmnopqrst")
    b_health = [lambda w: w["a"], lambda w: (not w["a"]) or w["j"]]           # smoking kills; so smokers are at risk
    b_me = [lambda w: w["k"], lambda w: not w["t"]]                           # I smoke; I am not at risk
    link = [lambda w: (not w["k"]) or w["a"], lambda w: (not w["j"]) or w["t"]]  # what connects the two
    ok1, t1 = consistent(b_health, health)
    ok2, t2 = consistent(b_me, me)
    ok, t = consistent(b_health + b_me + link, health + me)
    print(f"each compartment on its own: consistent {ok1} and {ok2}, after {t1} + {t2} cases")
    print(f"everything together: consistent {ok}, after {t} cases")


# ------------------------------------------------------------ 2.5 amortisation
def demo_amortisation():
    header("2.5 amortisation")
    work = {"count": 0}

    def work_it_out(question, world):
        """Proper: do the computation every time."""
        work["count"] += 1000                       # stands for 1000 steps of reasoning
        return question * world["rate"]

    answers = {}

    def recall(question, world):
        """Shortcut: work it out once, then look it up."""
        if question not in answers:
            answers[question] = work_it_out(question, world)
        return answers[question]

    world = {"rate": 2}
    for _ in range(100):
        work_it_out(7, world)
    print(f"working it out 100 times: {work['count']} steps")
    work["count"] = 0
    for _ in range(100):
        recall(7, world)
    print(f"recalling 100 times: {work['count']} steps")
    world["rate"] = 3
    print(f"the world changes: worked out {work_it_out(7, world)}, recalled {recall(7, world)}")


# ------------------------------------------------------------ 3.1 availability
def demo_availability():
    header("3.1 availability")
    # deaths per year, and how likely each one is to be reported and so to come to mind
    deaths = {"sharks": 10, "furniture": 400}
    reported = {"sharks": 0.9, "furniture": 0.005}
    truth = deaths["sharks"] / sum(deaths.values())
    p_mind = np.array([deaths[k] * reported[k] for k in deaths], float)
    p_mind /= p_mind.sum()
    for n in (10, 1000, 100000):
        recalled = rng.choice(2, n, p=p_mind)                      # 0 = sharks
        unweighted = (recalled == 0).mean()
        w = np.array([1 / reported["sharks"], 1 / reported["furniture"]])[recalled]
        weighted = (w * (recalled == 0)).sum() / w.sum()
        print(f"{n:6d} cases recalled: share that are sharks, counted as they come {unweighted:.2f}, reweighted {weighted:.3f} (truth {truth:.3f})")


# ----------------------------------------------------------- 3.2 confirmation
def demo_confirmation():
    header("3.2 confirmation")
    rates = np.array([0.2, 0.35, 0.5, 0.65, 0.8])          # five conditions; each makes a test positive at its own rate
    def likelihood(result, h): return rates[h] if result else 1 - rates[h]

    def full_update(results):
        """Proper: re-score every hypothesis on every result."""
        post = np.ones(len(rates)) / len(rates)
        for r in results:
            post *= [likelihood(r, h) for h in range(len(rates))]
            post /= post.sum()
        return int(post.argmax()), post.max()

    def settle(results, first=3):
        """Shortcut: pick the best hypothesis after a few results and keep it."""
        return full_update(results[:first])[0]

    right = {"full": 0, "stick": 0}
    for _ in range(2000):
        true = rng.integers(len(rates))
        results = rng.random(40) < rates[true]
        right["full"] += full_update(results)[0] == true
        right["stick"] += settle(results) == true
    print(f"correct diagnosis after 40 results: re-scoring everything {right['full'] / 2000:.2f}, settling after 3 {right['stick'] / 2000:.2f}")


# ------------------------------------------------------ 3.3 pattern completion
def demo_completion():
    header("3.3 pattern completion")
    # six details of a meeting are missing; each was the usual thing with probability 0.8
    m, p_usual = 6, 0.8
    cases = list(itertools.product([0, 1], repeat=m))
    prob = lambda c: np.prod([p_usual if d else 1 - p_usual for d in c])
    exact = sum(prob(c) for c in cases if all(c))
    print(f"chance all {m} missing details were the usual thing: carrying every possibility ({len(cases)} cases) {exact:.2f}")
    print("filling each gap with the likeliest value (1 case): 1.00, and the filled details are not marked")


# ---------------------------------------------------------------- 3.4 one sample
def demo_one_sample():
    header("3.4 one sample")
    belief_left_is_better = 0.7
    always = np.ones(10000, bool)                                   # proper: always the likelier one
    sampled = rng.random(10000) < belief_left_is_better             # shortcut: act on one imagined world
    print(f"goes left: always choosing the likelier {always.mean():.2f}, acting on one sample {sampled.mean():.2f}")


# ------------------------------------------------------------------ 3.5 deference
def demo_deference():
    header("3.5 deference")
    n = 1000003 * 998244353

    def derive(n):
        """Proper: find the factors yourself. About sqrt(n) steps."""
        steps, f = 0, 2
        while f * f <= n:
            steps += 1
            if n % f == 0:
                return (f, n // f), steps
            f += 1
        return (n, 1), steps

    def check_claim(n, answer):
        """Shortcut: ask, then check the answer itself. One multiplication."""
        return answer[0] * answer[1] == n

    def check_credential(expert):
        """The check gone empty: is this an expert at all?"""
        return expert["has_doctorate"]

    answer, steps = derive(n)
    print(f"deriving: {steps} steps. checking a claimed answer: 1 step, {check_claim(n, answer)}")
    wrong = (1000003, 998244351)
    physicist = {"has_doctorate": True}
    print(f"a wrong answer from someone with a doctorate: checking the claim {check_claim(n, wrong)}, checking the credential {check_credential(physicist)}")


if __name__ == "__main__":
    for demo in (demo_chunking, demo_prototypes, demo_schemas, demo_forgetting, demo_anchoring,
                 demo_satisficing, demo_substitution, demo_compartments, demo_amortisation,
                 demo_availability, demo_confirmation, demo_completion, demo_one_sample, demo_deference):
        demo()
