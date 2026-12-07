"""Loss of plasticity in a small MLP, for the "staying able to learn" section.

A stream of memorisation tasks: the inputs X are fixed, each task draws fresh random
targets y ~ N(0, 1), and the network gets a fixed budget of Adam steps per task. We
record the training loss at the end of each task. Three ways to start each new task:

  continue        keep the weights and optimiser state from the last task
  shrink_perturb  w <- 0.8 w + 0.2 w_fresh at each task boundary (Ash & Adams, 2020)
  reset           fresh initialisation for every task (the reference)

Writes assets/learner-properties/plasticity.json. Runs in ~20 s on a laptop CPU.
"""
import json
import os
from pathlib import Path

os.environ["JAX_PLATFORMS"] = "cpu"
import jax
import jax.numpy as jnp
import numpy as np
import optax
from jax import random

D, N, H = 16, 512, 32          # input dim, points per task, hidden width (2 hidden layers)
TASKS, STEPS, LR = 150, 150, 1e-2
SEEDS = 5
SHRINK = 0.8

OUT = Path(__file__).resolve().parents[2] / "assets" / "learner-properties" / "plasticity.json"


def init(key):
    sizes = [D, H, H, 1]
    keys = random.split(key, len(sizes) - 1)
    return [(random.normal(k, (a, b)) * jnp.sqrt(2 / a), jnp.zeros(b))
            for k, (a, b) in zip(keys, zip(sizes[:-1], sizes[1:]))]


def forward(p, x):
    for W, b in p[:-1]:
        x = jax.nn.relu(x @ W + b)
    W, b = p[-1]
    return (x @ W + b)[:, 0]


def loss(p, x, y):
    return jnp.mean((forward(p, x) - y) ** 2)


opt = optax.adam(LR)


@jax.jit
def train(p, s, x, y):
    def step(c, _):
        p, s = c
        l, g = jax.value_and_grad(loss)(p, x, y)
        u, s = opt.update(g, s, p)
        return (optax.apply_updates(p, u), s), l
    (p, s), ls = jax.lax.scan(step, (p, s), None, STEPS)
    return p, s, ls[-1]


def dead_fraction(p, x):
    """Fraction of hidden units that output zero on every input."""
    h, fr = x, []
    for W, b in p[:-1]:
        h = jax.nn.relu(h @ W + b)
        fr.append(jnp.mean(jnp.all(h <= 0, axis=0)))
    return float(jnp.mean(jnp.array(fr)))


def run(method, seed):
    X = random.normal(random.PRNGKey(1000 + seed), (N, D))
    k = random.PRNGKey(seed)
    k, k0 = random.split(k)
    p = init(k0)
    s = opt.init(p)
    out = {"loss": [], "dead": [], "norm": []}
    for t in range(TASKS):
        k, ky, kr = random.split(k, 3)
        y = random.normal(ky, (N,))
        if method == "reset":
            p, s = init(kr), opt.init(p)
        elif method == "shrink_perturb" and t > 0:
            p = jax.tree.map(lambda a, f: SHRINK * a + (1 - SHRINK) * f, p, init(kr))
        p, s, l = train(p, s, X, y)
        out["loss"].append(round(float(l), 4))
        out["dead"].append(round(dead_fraction(p, X), 4))
        out["norm"].append(round(float(jnp.sqrt(sum(jnp.sum(W ** 2) for W, _ in p))), 2))
    return out


if __name__ == "__main__":
    res = {"config": dict(D=D, N=N, H=H, TASKS=TASKS, STEPS=STEPS, LR=LR, SEEDS=SEEDS, SHRINK=SHRINK)}
    for method in ["continue", "shrink_perturb", "reset"]:
        res[method] = [run(method, seed) for seed in range(SEEDS)]
        L = np.array([r["loss"] for r in res[method]])
        Dd = np.array([r["dead"] for r in res[method]])
        Nn = np.array([r["norm"] for r in res[method]])
        print(f"{method:15s} loss tasks 1-10 {L[:, :10].mean():.3f}  last 10 {L[:, -10:].mean():.3f}"
              f"  dead units last 10 {Dd[:, -10:].mean():.2f}"
              f"  weight norm task 1 {Nn[:, 0].mean():.1f} -> last {Nn[:, -1].mean():.1f}")
    OUT.write_text(json.dumps(res))
    print("wrote", OUT)
