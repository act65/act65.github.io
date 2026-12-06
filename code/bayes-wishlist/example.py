"""The worked example in "The Bayesian Computation Wishlist".

A model where every item on the list has a closed form, so the identities
entropy = (easy average) + log evidence and KL = (easy average) - log evidence
can be checked.   python3 code/bayes-wishlist/example.py
"""
import numpy as np

rng = np.random.default_rng(0)
n, sig, xbar = 10, 1.0, 0.8
x = rng.normal(0, 1, n); x = x - x.mean() + xbar            # ten readings with mean 0.8

s2 = 1 / (1 + n / sig**2); m = s2 * x.sum() / sig**2         # posterior N(m, s2); prior N(0, 1)
logprior = lambda th: -0.5 * np.log(2 * np.pi) - 0.5 * th**2
loglik = lambda th: (-0.5 * np.log(2 * np.pi * sig**2) - 0.5 * (x[None, :] - th[:, None])**2 / sig**2).sum(1)

def log_evidence(prior_var):
    S = sig**2 * np.eye(n) + prior_var * np.ones((n, n))
    return -0.5 * (n * np.log(2 * np.pi) + np.linalg.slogdet(S)[1] + x @ np.linalg.solve(S, x))

logZ = log_evidence(1.0)
th = rng.normal(m, np.sqrt(s2), 2_000_000)                   # posterior samples
easy_H = -(loglik(th) + logprior(th)).mean()
easy_KL = loglik(th).mean()
print(f"posterior: mean {m:.3f}, sd {np.sqrt(s2):.3f}, 95% interval {m - 1.96*np.sqrt(s2):.2f} to {m + 1.96*np.sqrt(s2):.2f}")
print(f"log evidence: {logZ:.3f}")
print(f"entropy: exact {0.5*np.log(2*np.pi*np.e*s2):.3f} = easy average {easy_H:.3f} + log evidence {logZ:.3f} = {easy_H + logZ:.3f}")
print(f"KL(posterior || prior): exact {0.5*(s2 + m**2 - 1 - np.log(s2)):.3f} = easy average {easy_KL:.3f} - log evidence = {easy_KL - logZ:.3f}")
logZ0 = (-0.5 * np.log(2 * np.pi * sig**2) - 0.5 * x**2 / sig**2).sum()
print(f"Bayes factor against 'theta is exactly 0': {np.exp(logZ - logZ0):.1f}")
print(f"expected information gain of one more reading: {0.5*np.log(1 + s2/sig**2):.3f} nats; from an instrument three times noisier: {0.5*np.log(1 + s2/9):.3f}")
print(f"score: {x.sum()/sig**2:.0f} - {1 + n/sig**2:.0f} * theta   (zero at the posterior mean {m:.3f})")
