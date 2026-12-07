"""Figures for the post "Why guidance is overconfident".

Flow matching with a linear interpolant x_t = (1-t) x0 + t x1, x0 ~ N(0,1),
and a Gaussian likelihood y | x1 ~ N(x1, sigma^2). Everything here is exact:
no networks, the prior scores and denoisers are computed in closed form.

For this interpolant the velocity and the score of p_t are linked by
    b(x, t) = x / t + (1 - t) / t * s(x, t),
so conditioning on y only changes the score, and the exact posterior velocity is
    b(x, t | y) = b(x, t) + (1 - t) / t * grad_x log p(y | x_t = x).
Guidance replaces grad_x log p(y | x_t) with an approximation. We compare
  exact : grad_x log p(y | x_t)          (Gaussian-smoothed likelihood)
  DPS   : grad_x log N(y; E[x1 | x_t], sigma^2)

Run:  python figures.py   (writes PNGs to ../../assets/guidance-overconfidence/)
"""

import os

import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "guidance-overconfidence")
os.makedirs(OUT, exist_ok=True)

C_EXACT, C_DPS, C_PRIOR = "#1f77b4", "#d62728", "0.55"
plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False})

T0 = 1e-4  # start just after t = 0, where p_t is N(0, ~1)


# ---------------------------------------------------------------------------
# 1. Gaussian prior x1 ~ N(0, 1): the guided ODE is linear, b = A(t) x + c(t),
#    so a Gaussian stays Gaussian: dm/dt = A m + c, dV/dt = 2 A V.
# ---------------------------------------------------------------------------

def gaussian_coeffs(t, y, s2, method):
    v = (1 - t) ** 2 + t ** 2          # Var(x_t)
    k = t / v                          # E[x1 | x_t] = k x
    r = (1 - t) ** 2 / v               # Var(x1 | x_t)
    denom = s2 + r if method == "exact" else s2
    # prior velocity for N(0,1) -> N(0,1): s = -x / v
    a_prior = (2 * t - 1) / v
    # guidance: (1-t)/t * k * (y - k x) / denom
    g = (1 - t) / t * k / denom
    return a_prior - g * k, g * y


def gaussian_moments(y, s2, method):
    def rhs(t, z):
        a, c = gaussian_coeffs(t, y, s2, method)
        m, V = z
        return [a * m + c, 2 * a * V]
    sol = solve_ivp(rhs, (T0, 1.0), [0.0, (1 - T0) ** 2 + T0 ** 2], rtol=1e-10, atol=1e-12)
    return sol.y[0, -1], sol.y[1, -1]


def gaussian_lipschitz(t, s2, method):
    a, _ = gaussian_coeffs(t, 0.0, s2, method)
    return np.abs(a)


def npdf(x, m, v):
    return np.exp(-0.5 * (x - m) ** 2 / v) / np.sqrt(2 * np.pi * v)


def fig_gaussian():
    y, s = 1.5, 0.7
    s2 = s ** 2
    m_true, v_true = y / (1 + s2), s2 / (1 + s2)
    m_ex, v_ex = gaussian_moments(y, s2, "exact")
    m_dps, v_dps = gaussian_moments(y, s2, "dps")
    print(f"[gaussian y={y} sigma={s}] truth N({m_true:.4f},{v_true:.4f})  "
          f"exact N({m_ex:.4f},{v_ex:.4f})  DPS N({m_dps:.4f},{v_dps:.3e})")

    x = np.linspace(-3, 3.2, 600)
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
    ax[0].fill_between(x, npdf(x, 0, 1), color=C_PRIOR, alpha=0.25, label="prior")
    ax[0].plot(x, npdf(x, m_true, v_true), color=C_EXACT, lw=2.5, label="true posterior")
    ax[0].plot(x, npdf(x, m_dps, v_dps), color=C_DPS, lw=2, ls="--", label="plug-in guidance")
    ax[0].axvline(y, color="k", lw=0.8, ls=":")
    ax[0].text(y + 0.05, ax[0].get_ylim()[1] * 0.9, "y", fontsize=12)
    ax[0].set_xlabel("$x_1$")
    ax[0].set_yticks([])
    ax[0].legend(frameon=False, loc="upper left")
    ax[0].set_title(rf"$\sigma = {s}$, $y = {y}$")

    sig = np.logspace(-2, 1, 40)
    vr, mr = [], []
    for sv in sig:
        s2v = sv ** 2
        m_d, v_d = gaussian_moments(y, s2v, "dps")
        vr.append(v_d / (s2v / (1 + s2v)))
        mr.append(m_d / (y / (1 + s2v)))
    ax[1].loglog(sig, vr, color=C_DPS, lw=2, label="variance: plug-in / true")
    ax[1].loglog(sig, mr, color=C_DPS, lw=2, ls=":", label="mean: plug-in / true")
    ax[1].axhline(1, color="k", lw=0.8)
    ax[1].set_xlabel(r"likelihood width $\sigma$ (prior width = 1)")
    ax[1].set_ylim(1e-8, 10)
    ax[1].legend(frameon=False, loc="lower right")
    ax[1].set_title("Plug-in posterior relative to the truth")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "gaussian.png"), dpi=150)
    plt.close(fig)
    return vr, mr, sig


def fig_stiffness():
    t = np.linspace(T0, 1 - 1e-6, 20001)
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
    for s, alpha in [(0.3, 0.45), (0.1, 0.7), (0.03, 1.0)]:
        for method, col in [("exact", C_EXACT), ("dps", C_DPS)]:
            ax[0].semilogy(t, gaussian_lipschitz(t, s ** 2, method), color=col, alpha=alpha, lw=1.8)
        ax[0].text(0.5, gaussian_lipschitz(0.5, s ** 2, "dps") * 1.25, rf"$\sigma={s}$",
                   color=C_DPS, alpha=alpha, ha="center", fontsize=10)
    ax[0].plot([], [], color=C_EXACT, label="exact guidance")
    ax[0].plot([], [], color=C_DPS, label="plug-in guidance")
    ax[0].legend(frameon=False, loc="lower center")
    ax[0].set_xlabel("t")
    ax[0].set_ylabel(r"$|\partial b / \partial x|$")
    ax[0].set_title("Stiffness along the path")

    sig = np.logspace(-3, 0, 30)
    L_ex = [gaussian_lipschitz(t, s ** 2, "exact").max() for s in sig]
    L_dps = [gaussian_lipschitz(t, s ** 2, "dps").max() for s in sig]
    ax[1].loglog(sig, L_ex, color=C_EXACT, lw=2, label="exact")
    ax[1].loglog(sig, L_dps, color=C_DPS, lw=2, label="plug-in")
    ax[1].loglog(sig, 0.5 / sig, color="k", lw=0.8, ls=":")
    ax[1].loglog(sig, 1 / sig ** 2, color="k", lw=0.8, ls="--")
    ax[1].text(1.5e-3, 0.5 / 1.5e-3 * 0.3, r"$1/(2\sigma)$", fontsize=11)
    ax[1].text(3e-3, 1 / 3e-3 ** 2 * 0.15, r"$1/\sigma^2$", fontsize=11)
    ax[1].set_xlabel(r"likelihood width $\sigma$")
    ax[1].set_ylabel(r"$\max_t |\partial b / \partial x|$")
    ax[1].legend(frameon=False, loc="lower left")
    ax[1].set_title("Worst-case stiffness")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "stiffness.png"), dpi=150)
    plt.close(fig)
    slope = lambda L: np.polyfit(np.log(sig[:10]), np.log(np.array(L)[:10]), 1)[0]
    print(f"[stiffness] log-log slope at small sigma: exact {slope(L_ex):.3f}, DPS {slope(L_dps):.3f}")


# ---------------------------------------------------------------------------
# 2. Two-mode prior x1 ~ sum_k w_k N(mu_k, s_k^2). Exact scores in closed form;
#    particles integrated with RK4.
# ---------------------------------------------------------------------------

W = np.array([0.5, 0.5])
MU = np.array([-2.0, 2.0])
S2 = np.array([0.3, 0.3]) ** 2


def _logn(x, m, v):
    return -0.5 * (x - m) ** 2 / v - 0.5 * np.log(2 * np.pi * v)


def mixture_terms(x, t, y, s2):
    """Per-component quantities at (x, t). x has shape (n,), outputs (n, K)."""
    x = x[:, None]
    m_t = t * MU                                   # E[x_t | k]
    v_t = (1 - t) ** 2 + t ** 2 * S2               # Var(x_t | k)
    logw_x = np.log(W) + _logn(x, m_t, v_t)        # log w_k p(x_t | k)
    # E[x1 | x_t, k] and Var(x1 | x_t, k)
    gain = t * S2 / v_t
    e1 = MU + gain * (x - m_t)
    r1 = S2 - gain * t * S2
    # score of p(x_t | k)
    s_k = -(x - m_t) / v_t
    # p(y | x_t, k) = N(y; e1, r1 + s2)
    logy = _logn(y, e1, r1 + s2)
    return logw_x, e1, r1, s_k, gain, logy


def _softmax(a):
    a = a - a.max(axis=1, keepdims=True)
    e = np.exp(a)
    return e / e.sum(axis=1, keepdims=True)


def mixture_velocity(x, t, y, s2, method):
    logw_x, e1, r1, s_k, gain, logy = mixture_terms(x, t, y, s2)
    pk = _softmax(logw_x)                          # p(k | x_t)
    score_prior = (pk * s_k).sum(1)
    if method == "prior":
        g = 0.0
    elif method == "exact":
        # grad log p(y | x_t) = grad log p(x_t, y) - grad log p(x_t)
        pky = _softmax(logw_x + logy)              # p(k | x_t, y)
        d_logy = gain * (y - e1) / (r1 + s2)       # d/dx log N(y; e1(x), r1 + s2)
        g = (pky * (s_k + d_logy)).sum(1) - score_prior
    elif method == "dps":
        eta = (pk * e1).sum(1)                     # E[x1 | x_t]
        # d eta / dx = sum_k [dpk/dx e1_k + pk gain_k]
        dpk = pk * (s_k - score_prior[:, None])
        deta = (dpk * e1).sum(1) + (pk * gain).sum(1)
        g = deta * (y - eta) / s2
    return x / t + (1 - t) / t * (score_prior + g)


def simulate_mixture(y, s2, method, n=20000, steps=2000, seed=0):
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(n) * np.sqrt((1 - T0) ** 2 + T0 ** 2) + T0 * rng.choice(MU, n)
    ts = np.linspace(T0, 1.0, steps + 1)
    traj = [x.copy()]
    for t0, t1 in zip(ts[:-1], ts[1:]):
        h = t1 - t0
        f = lambda xx, tt: mixture_velocity(xx, tt, y, s2, method)
        k1 = f(x, t0)
        k2 = f(x + h / 2 * k1, t0 + h / 2)
        k3 = f(x + h / 2 * k2, t0 + h / 2)
        k4 = f(x + h * k3, t1)
        x = x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        traj.append(x.copy())
    return ts, np.array(traj)


def mixture_posterior(xg, y, s2):
    comp = np.stack([W[k] * npdf(xg, MU[k], S2[k]) for k in range(len(W))], 1)
    post = comp.sum(1) * npdf(y, xg, s2)
    return post / np.trapezoid(post, xg)


def fig_mixture():
    y, s = 0.5, 0.5
    s2 = s ** 2
    xg = np.linspace(-3.5, 3.5, 1000)
    truth = mixture_posterior(xg, y, s2)
    w_right_true = np.trapezoid(truth[xg > 0], xg[xg > 0])

    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8), gridspec_kw={"width_ratios": [1.25, 1]})
    res = {}
    for method in ["exact", "dps"]:
        ts, tr = simulate_mixture(y, s2, method)
        res[method] = (ts, tr)
        w_right = (tr[-1] > 0).mean()
        print(f"[mixture y={y} sigma={s}] {method}: right-mode weight {w_right:.3f} "
              f"(true {w_right_true:.3f}), mean {tr[-1].mean():.3f}, std {tr[-1].std():.3f}")

    ts, tr = res["dps"]
    idx = np.random.default_rng(1).choice(tr.shape[1], 60, replace=False)
    ts_e, tr_e = res["exact"]
    ax[0].plot(ts_e, tr_e[:, idx], color=C_EXACT, lw=0.6, alpha=0.45)
    ax[0].plot(ts, tr[:, idx], color=C_DPS, lw=0.6, alpha=0.45)
    ax[0].plot([], [], color=C_EXACT, label="exact guidance")
    ax[0].plot([], [], color=C_DPS, label="plug-in guidance")
    ax[0].axhline(y, color="k", lw=0.8, ls=":")
    ax[0].set_xlabel("t")
    ax[0].set_ylabel("$x_t$")
    ax[0].legend(frameon=False, loc="upper left")
    ax[0].set_title("Same starting points, two guidance rules")

    bins = np.linspace(-3.5, 3.5, 120)
    prior = sum(W[k] * npdf(xg, MU[k], S2[k]) for k in range(len(W)))
    ax[1].fill_between(xg, prior, color=C_PRIOR, alpha=0.25, label="prior")
    ax[1].plot(xg, truth, color="k", lw=2.5, ls="--", label="true posterior", zorder=5)
    ax[1].hist(res["exact"][1][-1], bins=bins, density=True, histtype="step", color=C_EXACT, lw=1.8,
               label="exact guidance")
    ax[1].hist(res["dps"][1][-1], bins=bins, density=True, histtype="step", color=C_DPS, lw=1.8,
               label="plug-in guidance")
    top = 1.6 * truth.max()
    ax[1].set_ylim(0, top)
    xd = res["dps"][1][-1]
    ax[1].annotate(f"plug-in: all samples at\n$x \\approx {xd.mean():.2f}$ (std {xd.std():.2f})",
                   xy=(xd.mean(), top * 0.97), xytext=(-3.3, top * 0.45), color=C_DPS, fontsize=10,
                   arrowprops=dict(arrowstyle="->", color=C_DPS))
    ax[1].axvline(y, color="k", lw=0.8, ls=":")
    ax[1].set_xlabel("$x_1$")
    ax[1].set_yticks([])
    ax[1].legend(frameon=False, loc="upper right", fontsize=10)
    ax[1].set_title(rf"Samples at $t=1$ ($\sigma={s}$, $y={y}$)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "mixture.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    fig_gaussian()
    fig_stiffness()
    fig_mixture()
