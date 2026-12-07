"""Check: W2 computed on the PIXEL GRID, pushed back to stroke parameters by the chain rule.

The loss sees two images and nothing else (no strokes, no points along strokes):

    theta --render--> mu (96x96 pixels) --Sinkhorn divergence--> loss
    dloss/dtheta = sum_pixels  dloss/dmu_pixel * dmu_pixel/dtheta

dloss/dmu is the transport potential from a log-domain Sinkhorn solve on the grid
(entropic blur eps = (1.5 px)^2, debiased), so no backprop through the solver is needed.
"""
import time, numpy as np, jax, jax.numpy as jnp, optax
from jax.scipy.special import logsumexp
from strokes import *
from figures import star, tally, centre_line_error, stroke_run, P  # noqa

EPS = 1.5 ** 2
ax = jnp.arange(N) + 0.5
K1 = -((ax[:, None] - ax[None, :]) ** 2) / EPS                     # separable cost / eps

def softmin(h):
    """-eps * log sum_y exp(h(y) - C(x,y)/eps), for h on the grid (rows = y, cols = x)."""
    a = logsumexp(K1[None, :, :] + h[:, None, :], axis=2)           # over x'
    return -EPS * logsumexp(K1[:, :, None] + a[None, :, :], axis=1)  # over y'

def potentials(logmu, lognu, f, g, iters):
    def body(_, fg):
        f, g = fg
        f = 0.5 * (f + softmin(g / EPS + lognu))
        g = 0.5 * (g + softmin(f / EPS + logmu))
        return f, g
    return jax.lax.fori_loop(0, iters, body, (f, g))

def self_potential(logmu, p, iters):
    return jax.lax.fori_loop(0, iters, lambda _, p: 0.5 * (p + softmin(p / EPS + logmu)), p)

def image(theta):
    m = render_soft(P, theta)
    return m / m.sum()

@jax.jit
def step_grad(theta, lognu, f, g, p, iters):
    mu = image(theta); logmu = jnp.log(mu)
    f, g = potentials(logmu, lognu, f, g, iters)
    p = self_potential(logmu, p, iters)
    dmu = f - p                                                     # dloss/dpixel
    grad = jax.vjp(image, theta)[1](dmu)[0]                         # chain rule through the renderer
    return grad, f, g, p, jnp.sum(mu * f) + jnp.sum(jnp.exp(lognu) * g)

def run(init, tgt, steps=600, lr=0.4, iters=40):
    lognu = jnp.log(image(tgt)); z = jnp.zeros((N, N))
    theta, f, g, p = init, z, z, z
    _, f, g, p, _ = step_grad(theta, lognu, f, g, p, 2000)          # converge once, then warm-start
    opt = optax.adam(lr); st = opt.init(theta); hist = [theta]; gn = []
    for i in range(steps):
        grad, f, g, p, val = step_grad(theta, lognu, f, g, p, iters)
        gn.append(float(jnp.linalg.norm(grad)))
        upd, st = opt.update(grad, st); theta = optax.apply_updates(theta, upd); hist.append(theta)
    return hist, gn

if __name__ == "__main__":
    tgt = star()
    t0 = time.time(); hist, gn = run(tally(5), tgt)
    print(f"pixel-grid W2 from tally marks: {time.time()-t0:.0f}s")
    for i in (0, 50, 150, 300, 600):
        print(f"  step {i:3d}  centre-line error {centre_line_error(hist[i], tgt):6.2f} px   |grad| {gn[min(i, 599)]:.2e}")
    pts = stroke_run("w2", tally(5), tgt)
    print("particle W2 (the version in the post) final error:", round(centre_line_error(pts[-1], tgt), 2))
    d = np.asarray(hist[-1]) ; e = np.asarray(pts[-1])
    print("pixel-grid final strokes:\n", np.round(d.reshape(5, 4), 1))
    print("particle final strokes:\n", np.round(e.reshape(5, 4), 1))
    # start the pixel-grid loss from the particle version's stalled state
    h2, gn2 = run(pts[-1], tgt, steps=300)
    print("pixel-grid W2 started at the particle stall: error", round(centre_line_error(pts[-1], tgt), 2), "->", round(centre_line_error(h2[-1], tgt), 2),
          " |grad| first/last", f"{gn2[0]:.2e} {gn2[-1]:.2e}", " (|grad| at tally start:", f"{gn[0]:.2e})")
