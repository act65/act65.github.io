"""The running example in "In what sense is Bayesian updating optimal?".

Three coins with chance of heads 0.25, 0.5 and 0.75. One is picked at random
and flipped.   python3 code/bayes-optimal/three_coins.py
"""
import numpy as np

bias = np.array([0.25, 0.5, 0.75])
prior = np.ones(3) / 3
like = {"H": bias, "T": 1 - bias}
def kl(q, p):
    keep = q > 0
    return float(np.sum(q[keep] * np.log(q[keep] / p[keep])))


def update(belief, flip, gamma=1.0):
    """Tilt the belief by the likelihood raised to the power gamma."""
    w = belief * like[flip] ** gamma
    return w / w.sum()


fmt = lambda v: ", ".join(f"{x:.3f}" for x in v)
p_heads = float(prior @ like["H"])
bayes = update(prior, "H")
print(f"prior {fmt(prior)};  chance of heads {p_heads:.2f};  surprise at heads {-np.log(p_heads):.3f} nats")
print(f"Bayes posterior {fmt(bayes)};  KL from the prior, over the coins alone {kl(bayes, prior):.3f}")

print("\nthe family: belief after one head, and the average log-likelihood it has")
for g in (0, 0.5, 1, 2, 7.5):
    q = update(prior, "H", g)
    print(f"  gamma {g:>4}: {fmt(q)}   average log-likelihood {float(q @ np.log(like['H'])):.3f}   KL from prior {kl(q, prior):.3f}")

print("\ncoherence: heads then tails, in two steps or in one")
for g in (0.5, 1, 2):
    two = update(update(prior, "H", g), "T", g)
    w = prior * (like["H"] * like["T"]) ** g
    print(f"  gamma {g}: two steps {fmt(two)}   one step {fmt(w / w.sum())}")

print("\nthe joint: beliefs over (coin, flip). Among beliefs certain of heads, KL from the prior joint")
joint = np.concatenate([prior * like["H"], prior * like["T"]])       # p(coin, H), p(coin, T)
rng = np.random.default_rng(0)
best = min(kl(np.concatenate([q, np.zeros(3)]), joint) for q in rng.dirichlet(np.ones(3), 200000))
print(f"  at the Bayes posterior {kl(np.concatenate([bayes, np.zeros(3)]), joint):.4f};  best of 200,000 random alternatives {best:.4f};  -log p(heads) {-np.log(p_heads):.4f}")
for g in (0.5, 2):
    print(f"  at gamma {g}: {kl(np.concatenate([update(prior, 'H', g), np.zeros(3)]), joint):.4f}")

print("\ntrusting the flip less: only 80% sure it was heads")
jeffrey = 0.8 * update(prior, "H") + 0.2 * update(prior, "T")
print(f"  mixture (Jeffrey) {fmt(jeffrey)};  tempering with gamma 0.5 {fmt(update(prior, 'H', 0.5))}")

print("\nGaussian check: tempering by gamma is the same as noise variance sigma^2 / gamma")
x, s2, g = 1.3, 0.5, 0.4                     # one reading x of theta ~ N(0,1), noise variance s2
tempered_precision = 1 + g / s2
noisier_precision = 1 + 1 / (s2 / g)
print(f"  posterior mean: tempered {g * x / s2 / tempered_precision:.4f}, noisier sensor {x / (s2 / g) / noisier_precision:.4f}")
