"""Figures and numbers for the post "Pixel loss can't see where the ink should go".

Fits simple marks (line strokes, Gaussian blobs) to a target image by gradient
descent on the marks' parameters, under three losses:

  pixel   : 0.5 * sum (image - target)^2
  blurred : the same, summed over Gaussian blurs of 0, 1, 2, 4, 8, 16 px
  W2      : squared Wasserstein-2 distance between the ink of the two images,
            computed exactly on equal-weight points (linear assignment)
and, for line drawings, two transport losses that know what a stroke is
(strokes.lifted_points, strokes.w2_strokes).

Everything is exact autodiff through the renderer in strokes.py; no networks.
All runs use Adam with step size 0.4 px for 600 steps unless stated.

Run:  ~/my_jax_env/bin/python figures.py        (about 15 minutes on CPU; most of it the stroke tables)
Writes PNGs/GIFs to ../../assets/pixel-loss-vs-transport/ and results.json here.
"""
import json
import os

import imageio.v2 as imageio
import jax
import jax.numpy as jnp
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import optax
from matplotlib.colors import to_rgb
from scipy.optimize import linear_sum_assignment

from strokes import (N, blob, chain, chain_params, blurred_l2, endpoints_to_rigid, grid, hard_segment, lifted_points,
                     ot_assignment, pixel_l2, polyline, polyline_points, render_polyline, render_soft, soft_segment,
                     rigid_to_endpoints, stroke_cost, stroke_points, w2_sq, w2_strokes)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "assets", "pixel-loss-vs-transport")
os.makedirs(OUT, exist_ok=True)

C = dict(pixel="#257de0", blurred="#f47230", w2="#00a383", target="#b8b8b8", mix="#6a4ce2")
NAME = dict(pixel="pixel loss", blurred="blurred pixel loss", w2="transport (W2)")
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
P = grid()
LR, STEPS = 0.4, 600
RES = {}


# ------------------------------------------------------------------ drawing
def composite(target, img, colour, vmax=None):
    """White paper, target in grey, current ink in `colour`."""
    vmax = float(max(target.max(), 1e-9)) if vmax is None else vmax
    t = np.clip(np.asarray(target) / vmax, 0, 1)[..., None]
    a = np.clip(np.asarray(img) / vmax, 0, 1)[..., None]
    out = 1 - t * (1 - np.array(to_rgb(C["target"])))
    return out * (1 - a) + a * np.array(to_rgb(colour))


def show(ax, rgb, title=None):
    ax.imshow(rgb, extent=(0, N, N, 0), interpolation="nearest")
    ax.set_xticks([]), ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(True), s.set_color("#cccccc")
    if title:
        ax.set_title(title, fontsize=10)


def adam(grad_fn, theta, steps=STEPS, lr=LR, pre=None):
    """grad_fn(theta, aux); `pre(theta)` computes aux (the OT matching) each step."""
    opt = optax.adam(lr)
    state = opt.init(theta)
    hist = [theta]
    for _ in range(steps):
        aux = pre(theta) if pre else None
        upd, state = opt.update(grad_fn(theta, aux), state)
        theta = optax.apply_updates(theta, upd)
        hist.append(theta)
    return hist


# ------------------------------------------------- 1. a hard-edged line
def fig_line():
    p0, p1, width = jnp.array([57.0, 24.0]), jnp.array([63.0, 72.0]), 3.0  # slightly tilted, so anti-aliasing ripple averages out
    target = hard_segment(P, p0, p1, width)
    shift = lambda d: jnp.array([d, 0.0])
    loss = lambda d: pixel_l2(hard_segment(P, p0 - shift(d), p1 - shift(d), width), target)
    ds = np.linspace(0, 30, 301)
    L = np.array(jax.vmap(loss)(jnp.array(ds)))
    G = np.array(jax.vmap(jax.grad(loss))(jnp.array(ds)))
    RES["line"] = dict(width=width, plateau=float(L[-1]),
                       max_abs_gradient_within_4px=float(np.abs(G[ds <= 4]).max()),
                       max_abs_gradient_beyond_5px=float(np.abs(G[ds > 5]).max()),
                       loss_range_beyond_5px=[float(L[ds > 5].min()), float(L[ds > 5].max())])

    fig, ax = plt.subplots(1, 4, figsize=(12.5, 3.1), gridspec_kw=dict(width_ratios=[1, 1, 1.25, 1.25]))
    for a, d in zip(ax[:2], (2.0, 20.0)):
        show(a, composite(target, hard_segment(P, p0 - shift(d), p1 - shift(d), width), C["pixel"]),
             f"stroke {d:g} px from the target")
    ax[2].plot(ds, L, color=C["pixel"], lw=2)
    ax[2].set_xlabel("distance from target (px)"), ax[2].set_title("pixel loss", fontsize=10)
    ax[3].plot(ds, np.abs(G), color=C["pixel"], lw=2)
    ax[3].set_xlabel("distance from target (px)")
    ax[3].set_title("size of its gradient", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "line.png"), dpi=150)
    plt.close(fig)


# ------------------------------------------------- 2. a Gaussian blob
def fig_blob():
    c_star, w_star, m_star = jnp.array([66.0, 48.0]), 4.0, 100.0
    target = blob(P, c_star, w_star, m_star)
    # parameters: centre (2), log width, log ink
    render = lambda p: blob(P, p[:2], jnp.exp(p[2]), jnp.exp(p[3]))
    loss = lambda p: pixel_l2(render(p), target)
    at = lambda d: jnp.array([66.0 - d, 48.0, np.log(w_star), np.log(m_star)])
    ds = np.linspace(0.5, 40, 80)
    G = np.abs(np.array(jax.vmap(lambda d: jax.grad(loss)(at(d)))(jnp.array(ds))))
    s2 = 2 * w_star ** 2
    closed = m_star ** 2 / (2 * np.pi * s2) * np.exp(-ds ** 2 / (2 * s2)) * ds / s2
    RES["blob"] = dict(
        closed_form_max_rel_error=float(np.max(np.abs(G[:, 0] - closed) / closed)),
        grad_at_30px=dict(position=float(G[np.argmin(abs(ds - 30)), 0]),
                          log_width=float(G[np.argmin(abs(ds - 30)), 2]),
                          log_ink=float(G[np.argmin(abs(ds - 30)), 3])),
        peak_position_gradient=float(G[:, 0].max()), peak_at_px=float(ds[G[:, 0].argmax()]))

    g = jax.jit(jax.grad(loss))
    hist = adam(lambda p, _: g(p), at(30.0), steps=1000, lr=0.05)
    snaps = (0, 100, 300, 1000)
    RES["blob"]["descent_from_30px"] = [
        dict(step=i, distance=float(66 - hist[i][0]), width=float(jnp.exp(hist[i][2])),
             ink=float(jnp.exp(hist[i][3])), loss=float(loss(hist[i]))) for i in snaps]

    fig = plt.figure(figsize=(12.5, 3.2))
    gs = fig.add_gridspec(1, 5, width_ratios=[1.6, 1, 1, 1, 1])
    a0 = fig.add_subplot(gs[0])
    for k, lab, col in ((0, "position", C["pixel"]), (2, "width", C["blurred"]), (3, "ink", C["mix"])):
        a0.semilogy(ds / w_star, G[:, k], color=col, lw=2, label=lab)
    a0.set_ylim(1e-8, 3e2)
    a0.set_xlabel("distance from target (blob widths)")
    a0.set_title("size of the gradient on each parameter", fontsize=10)
    a0.legend(frameon=False, fontsize=9, loc="lower left")
    for j, i in enumerate(snaps):
        show(fig.add_subplot(gs[j + 1]), composite(target, render(hist[i]), C["pixel"]), f"step {i}")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "blob.png"), dpi=150)
    plt.close(fig)


# ------------------------------------------------- 3. dots: many blobs
def smiley():
    a = 2 * np.pi * np.arange(20) / 20
    ring = np.stack([56 + 28 * np.cos(a), 48 + 28 * np.sin(a)], -1)
    eyes = np.array([[46.0, 38.0], [66.0, 38.0]])
    b = np.linspace(0.2 * np.pi, 0.8 * np.pi, 8)
    mouth = np.stack([56 + 16 * np.cos(b), 50 + 16 * np.sin(b)], -1)
    return jnp.array(np.concatenate([ring, eyes, mouth]))


def dots_setup():
    tgt = smiley()
    rng = np.random.default_rng(0)
    init = jnp.array(np.array([14.0, 82.0]) + 4 * rng.normal(size=(len(tgt), 2)))
    render = lambda c: jnp.sum(jax.vmap(lambda ci: blob(P, ci, 2.0, 10.0))(c), 0)
    target = render(tgt)
    fns = dict(pixel=lambda c, perm: pixel_l2(render(c), target),
               blurred=lambda c, perm: blurred_l2(render(c), target),
               w2=lambda c, perm: w2_sq(c, tgt, perm))      # each blob = one point of ink
    return tgt, init, render, target, fns


def fig_dots():
    tgt, init, render, target, fns = dots_setup()
    grads = {k: jax.jit(jax.grad(f)) for k, f in fns.items()}
    pre = lambda c: ot_assignment(c, tgt)
    hist = {k: adam(grads[k], init, pre=pre if k == "w2" else None) for k in fns}
    RES["dots"] = {}
    for k, h in hist.items():
        c = np.asarray(h[-1])
        D = np.sqrt(((c[:, None] - np.asarray(tgt)[None]) ** 2).sum(-1))
        r, cc = linear_sum_assignment(D ** 2)
        RES["dots"][k] = dict(
            rms_distance_to_matched_target_px=float(np.sqrt((D[r, cc] ** 2).mean())),
            target_dots_covered=int((D.min(0) < 2).sum()), n_dots=len(tgt),
            blobs_on_canvas=int(((c > 0) & (c < N)).all(1).sum()))

    # which way does each loss push each blob, at the start?
    fig, ax = plt.subplots(1, 3, figsize=(12.5, 4.3))
    for a, k in zip(ax, fns):
        g = -np.asarray(grads[k](init, pre(init) if k == "w2" else None))
        show(a, composite(target, render(init), "#555555"), NAME[k])
        if k == "w2":   # true scale: the step that would land each blob on its match
            perm = pre(init)
            d = np.asarray(tgt)[perm] - np.asarray(init)
            a.quiver(*np.asarray(init).T, d[:, 0], d[:, 1], angles="xy", scale_units="xy", scale=1,
                     color=C[k], width=0.004, alpha=0.85)
        else:           # direction only: arrows drawn 10 px long
            u = 10 * g / np.linalg.norm(g, axis=1, keepdims=True)
            a.quiver(*np.asarray(init).T, u[:, 0], u[:, 1], angles="xy", scale_units="xy", scale=1,
                     color=C[k], width=0.005)
        a.set_xlim(0, N), a.set_ylim(N, 0)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(os.path.join(OUT, "dots-arrows.png"), dpi=150)
    plt.close(fig)
    # how much of each pixel-loss push points at the target at all
    centre = np.asarray(tgt).mean(0) - np.asarray(init).mean(0)
    for k in ("pixel", "blurred"):
        g = -np.asarray(grads[k](init, None))
        RES["dots"][k]["mean_cosine_to_target_at_start"] = float(
            np.mean(g @ centre / (np.linalg.norm(g, axis=1) * np.linalg.norm(centre))))

    cols = (0, 30, 100, 300, 600)
    fig, ax = plt.subplots(3, 5, figsize=(12.5, 7.7))
    for r, k in enumerate(fns):
        for c_, i in enumerate(cols):
            show(ax[r, c_], composite(target, render(hist[k][i]), C[k]),
                 f"step {i}" if r == 0 else None)
        ax[r, 0].set_ylabel(NAME[k], fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "dots.png"), dpi=150)
    plt.close(fig)
    gif("dots.gif", [[composite(target, render(hist[k][i]), C[k]) for k in fns]
                     for i in list(range(0, 200, 4)) + list(range(200, 601, 20))])


# ------------------------------------------------- 4. strokes
def star(c=(60.0, 50.0), R=30.0):
    ang = -np.pi / 2 + 2 * np.pi * np.arange(5) / 5
    v = np.stack([c[0] + R * np.cos(ang), c[1] + R * np.sin(ang)], -1)
    return jnp.array([[v[i], v[(i + 2) % 5]] for i in range(5)])


def letter_a():
    return jnp.array([[[40, 80], [58, 22]], [[58, 22], [76, 80]], [[47, 58], [69, 58]]], dtype=float)


def house():
    return jnp.array([[[36, 82], [36, 50]], [[36, 50], [84, 50]], [[84, 50], [84, 82]],
                      [[84, 82], [36, 82]], [[32, 52], [60, 24]], [[60, 24], [88, 52]]], dtype=float)


def tally(K):
    return jnp.array([[[8 + 5 * i, 62], [11 + 5 * i, 86]] for i in range(K)], dtype=float)


def scatter(K, seed=0):
    rng = np.random.default_rng(seed)
    c = rng.uniform(15, 81, (K, 1, 2))
    a = rng.uniform(0, np.pi, K)
    d = 12 * np.stack([np.cos(a), np.sin(a)], -1)[:, None, :]
    return jnp.array(np.concatenate([c - d, c + d], 1))


LAM = 15.0  # px: price of turning ink, for the orientation-aware cost
STROKE_COLS = ["#257de0", "#f47230", "#00a383", "#6a4ce2", "#c2410c"]


def stroke_run(kind, init, tgt, rigid=False, lam=LAM):
    """Fit straight strokes to the drawing `tgt` under one loss. Returns the endpoint history.

    rigid : lengths fixed to the target strokes' lengths (stroke i gets length i);
            parameters are centre and angle.
    """
    lengths = jnp.linalg.norm(tgt[:, 1] - tgt[:, 0], axis=-1)
    dec = (lambda p: rigid_to_endpoints(p, lengths)) if rigid else (lambda p: p)
    theta = endpoints_to_rigid(init) if rigid else init
    target, ty, pre = render_soft(P, tgt), stroke_points(tgt), None
    if kind == "pixel":
        f = lambda p, a: pixel_l2(render_soft(P, dec(p)), target)
    elif kind == "blurred":
        f = lambda p, a: blurred_l2(render_soft(P, dec(p)), target)
    elif kind == "w2":
        f = lambda p, a: w2_sq(stroke_points(dec(p)), ty, a)
        pre = lambda p: ot_assignment(stroke_points(dec(p)), ty)
    elif kind == "oriented":      # not pixels-only: also compares the direction of the line the ink is on
        tl = lifted_points(tgt, lam)
        f = lambda p, a: w2_sq(lifted_points(dec(p), lam), tl, a)
        pre = lambda p: ot_assignment(lifted_points(dec(p), lam), tl)
    elif kind == "strokes":       # not pixels-only: needs the target as strokes
        f = lambda p, a: w2_strokes(dec(p), tgt, a)
        pre = lambda p: linear_sum_assignment(np.asarray(stroke_cost(dec(p), tgt)))[1]
    return [dec(p) for p in adam(jax.jit(jax.grad(f)), theta, pre=pre)]


def flexible_run(init, tgt, M=2, noise=0.0, batch=1.0, seed=0, fixed_length=False):
    """Plain W2 on ink, with strokes that can bend (M control points, M - 1 straight pieces).

    fixed_length=False: the control points are free, so a stroke can also stretch.
    fixed_length=True : a chain of equal rigid links whose total length is the length of
                        the corresponding target stroke; it can bend but not stretch.
    Optional noise: Gaussian jitter on the parameters (`noise`, annealed to zero over the
    first 400 steps), or matching a random fraction `batch` of the ink points at each step.
    Returns the history of control points (K, M, 2).
    """
    ty = stroke_points(tgt)
    if fixed_length:
        lengths = jnp.linalg.norm(tgt[:, 1] - tgt[:, 0], axis=-1)
        dec, theta = (lambda p: chain(p, lengths)), chain_params(init, M - 1)
    else:
        dec, theta = (lambda p: p), polyline(init, M)
    opt = optax.adam(LR)
    state = opt.init(theta)
    rng = np.random.default_rng(seed)
    g = jax.jit(jax.grad(lambda th, idx, perm: jnp.mean(jnp.sum((polyline_points(dec(th))[idx] - ty[perm]) ** 2, -1))))
    n, hist = len(ty), [dec(theta)]
    for i in range(STEPS):
        if batch < 1:
            idx = np.sort(rng.choice(n, int(batch * n), replace=False))
            jdx = np.sort(rng.choice(n, int(batch * n), replace=False))
        else:
            idx = jdx = np.arange(n)
        perm = jdx[ot_assignment(np.asarray(polyline_points(dec(theta)))[idx], np.asarray(ty)[jdx])]
        upd, state = opt.update(g(theta, idx, perm), state)
        theta = optax.apply_updates(theta, upd)
        if noise > 0:
            theta = theta + noise * max(0.0, 1 - i / 400) * jnp.array(rng.normal(size=theta.shape))
        hist.append(dec(theta))
    return hist


def chamfer(x, y):
    """Mean distance (px) from a point of one set to the nearest point of the other, both ways."""
    x, y = np.asarray(x), np.asarray(y)
    D = np.sqrt(((x[:, None] - y[None]) ** 2).sum(-1))
    return float(0.5 * (D.min(1).mean() + D.min(0).mean()))


def centre_line_error(theta, tgt):
    """`chamfer` between the centre lines of two drawings (80 points per stroke)."""
    pts = stroke_points if theta.shape[1] == 2 else polyline_points
    return chamfer(pts(theta, 80), stroke_points(tgt, 80))


def ink_w2(theta, tgt, per=160):
    """W2 (px) between the ink of two drawings. Evaluated with 160 points per stroke,
    four times finer than the 40 used during fitting, so that a stroke with many short
    pieces is not flattered by having only two or three points on each."""
    x, y = polyline_points(theta, per), stroke_points(tgt, per)
    return float(jnp.sqrt(w2_sq(x, y, ot_assignment(x, y))))


def problems():
    """Three targets, each from tally marks and from six random scatters: 21 fits."""
    for tname, tgt in (("star", star()), ("A", letter_a()), ("house", house())):
        starts = [("tally", tally(len(tgt)))] + [(f"scatter{s}", scatter(len(tgt), s)) for s in range(6)]
        yield tname, tgt, starts


SOLVED = 0.5  # px


def summarise(errs, w2s=None):
    out = dict(solved=int(sum(e < SOLVED for e in errs)), n=len(errs),
               median=float(np.median(errs)), max=float(np.max(errs)), errors=[round(float(e), 3) for e in errs])
    if w2s is not None:
        out.update(ink_w2_median=float(np.median(w2s)), ink_w2_max=float(np.max(w2s)))
    return out


def fig_strokes():
    keep, table = {}, {}
    variants = [(m, False) for m in ("pixel", "blurred", "w2", "oriented", "strokes")] + \
               [(m, True) for m in ("pixel", "blurred", "w2")]
    for kind, rigid in variants:
        key = kind + ("/rigid" if rigid else "")
        table[key], allerrs = {}, []
        for tname, tgt, starts in problems():
            errs = []
            for sname, init in starts:
                h = stroke_run(kind, init, tgt, rigid)
                errs.append(centre_line_error(h[-1], tgt))
                if (tname, sname) == ("star", "tally") and not rigid:
                    keep[key] = h
            table[key][tname] = summarise(errs)
            allerrs += errs
        table[key]["all"] = summarise(allerrs)
        print(key, {k: (v["solved"], v["n"], round(v["median"], 2)) for k, v in table[key].items()}, flush=True)
    RES["strokes"] = table
    RES["star_stroke_length"] = float(np.linalg.norm(np.asarray(star()[0, 1] - star()[0, 0])))
    RES["star_tally_final_lengths"] = {
        k: np.round(np.linalg.norm(np.asarray(h[-1][:, 1] - h[-1][:, 0]), axis=-1), 1).tolist() for k, h in keep.items()}

    tgt = star()
    target, ty = render_soft(P, tgt), stroke_points(tgt)
    colour = dict(pixel=C["pixel"], blurred=C["blurred"], w2=C["w2"])
    cols = (0, 50, 150, 300, 600)
    fig, ax = plt.subplots(3, 5, figsize=(12.5, 7.7))
    for r, k in enumerate(colour):
        for c_, i in enumerate(cols):
            show(ax[r, c_], composite(target, render_soft(P, keep[k][i]), colour[k], vmax=float(target.max())),
                 f"step {i}" if r == 0 else None)
        ax[r, 0].set_ylabel(NAME[k], fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "strokes.png"), dpi=150)
    plt.close(fig)
    gif("strokes.gif", [[composite(target, render_soft(P, keep[k][i]), colour[k], vmax=float(target.max()))
                         for k in colour] for i in list(range(0, 200, 4)) + list(range(200, 601, 20))])
    return keep["w2"]


def fig_stalled(hist):
    """The state plain W2 stalls in: what each bit of ink is asked to do, and what is left
    once those requests are added up over a stroke."""
    tgt = star()
    target, ty = render_soft(P, tgt), stroke_points(tgt)
    th, K, per = hist[-1], len(tgt), 40
    x = np.asarray(stroke_points(th))
    perm = ot_assignment(x, ty)
    pull = (np.asarray(ty)[perm] - x).reshape(K, per, 2)           # where each point wants to go
    d = np.asarray(th[:, 1] - th[:, 0])
    length = np.linalg.norm(d, axis=1)
    u = d / length[:, None]                                        # along the stroke
    nrm = np.stack([-u[:, 1], u[:, 0]], 1)                         # across it
    s = ((np.arange(per) + 0.5) / per - 0.5)[None, :] * length[:, None]   # position along the stroke
    across = np.einsum("kpd,kd->kp", pull, nrm)
    along = np.einsum("kpd,kd->kp", pull, u)
    g_end = np.asarray(jax.grad(lambda t: w2_sq(stroke_points(t), ty, perm))(th))
    p0 = ot_assignment(stroke_points(hist[0]), ty)
    g_start = np.asarray(jax.grad(lambda t: w2_sq(stroke_points(t), ty, p0))(hist[0]))
    owners = np.repeat(np.arange(K), per)[perm].reshape(K, per)
    rng = np.random.default_rng(0)
    base, worse = float(w2_sq(jnp.array(x), ty, perm)), 0
    for _ in range(500):
        x2 = stroke_points(th + jnp.array(0.3 * rng.normal(size=th.shape)))
        worse += float(w2_sq(x2, ty, ot_assignment(x2, ty))) > base
    RES["stalled"] = dict(
        rms_pull_per_point_px=float(np.sqrt((pull ** 2).sum(-1).mean())),
        mean_abs_sideways_pull_px=float(np.abs(across).mean()),
        net_sideways_pull_per_stroke_px=np.round(across.mean(1), 4).tolist(),      # shifts the stroke
        net_turning_pull_per_stroke_px=np.round((across * s).mean(1) / (length / 2), 4).tolist(),  # turns it
        net_lengthwise_pull_per_stroke_px=np.round(along.mean(1), 4).tolist(),      # slides it along itself
        net_stretching_pull_per_stroke_px=np.round((along * s).mean(1) / (length / 2), 4).tolist(),
        gradient_norm=float(np.linalg.norm(g_end)), gradient_norm_at_start=float(np.linalg.norm(g_start)),
        target_lines_per_stroke=[int(len(np.unique(r))) for r in owners],
        perturbations_worse=int(worse), perturbations=500)

    fig, ax = plt.subplots(1, 2, figsize=(12.5, 5.6), gridspec_kw=dict(width_ratios=[1, 1.15]))
    show(ax[0], composite(target, 0 * target, "#000000"), "what each bit of ink is asked to do")
    for k in range(K):
        sl = slice(per * k, per * k + per)
        ax[0].plot(*np.asarray(th[k]).T, color=STROKE_COLS[k], lw=3, solid_capstyle="round")
        ax[0].quiver(x[sl, 0], x[sl, 1], pull[k, :, 0], pull[k, :, 1], angles="xy", scale_units="xy", scale=1,
                     color=STROKE_COLS[k], width=0.0035, alpha=0.75)
    ax[0].set_xlim(22, 96), ax[0].set_ylim(88, 14)
    for k in range(K):
        ax[1].plot(s[k], across[k], color=STROKE_COLS[k], lw=1.8)
        ax[1].fill_between(s[k], 0, across[k], color=STROKE_COLS[k], alpha=0.12, lw=0)
    ax[1].axhline(0, color="#888888", lw=0.8)
    ax[1].set_xlabel("position along the stroke (px from its middle)")
    ax[1].set_ylabel("sideways pull on the ink (px)")
    ax[1].set_title("the same pulls, stroke by stroke", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "stalled.png"), dpi=150)
    plt.close(fig)


def arc_length(ctrl):
    """Total length (px) of a set of polylines (K, M, 2)."""
    return float(jnp.sum(jnp.linalg.norm(ctrl[:, 1:] - ctrl[:, :-1], axis=-1)))


def draw_strokes(ax, target_strokes, ctrl, title=None):
    """Vector drawing: target lines in grey, each stroke of `ctrl` (K, M, 2) in its own colour.

    A stroke carries a fixed amount of ink, so each piece is drawn with an opacity equal
    to its ink per unit length relative to the target's lines: a stretched piece is fainter.
    """
    show(ax, np.ones((N, N, 3)), title)
    tl = np.linalg.norm(np.asarray(target_strokes[:, 1] - target_strokes[:, 0]), axis=-1)
    for s_ in np.asarray(target_strokes):
        ax.plot(*s_.T, color="#d9d9d9", lw=7, solid_capstyle="round", zorder=1)
    ctrl = np.asarray(ctrl)
    pieces = ctrl.shape[1] - 1
    for k in range(len(ctrl)):
        for j in range(pieces):
            seg = ctrl[k, j:j + 2]
            density = (1 / pieces) / max(np.linalg.norm(seg[1] - seg[0]), 1e-6)   # ink per px, stroke ink = 1
            ax.plot(*seg.T, color=STROKE_COLS[k % len(STROKE_COLS)], lw=2.6, solid_capstyle="round",
                    alpha=float(np.clip(density * tl.mean(), 0.1, 1.0)), zorder=2)
    ax.set_xlim(22, 96), ax.set_ylim(88, 14)


def fig_flexible():
    """Plain W2 with bendier strokes (free or fixed length), and with noise."""
    Ms = (2, 3, 5, 9, 17)
    configs = {f"M{M}": dict(M=M) for M in Ms}
    configs.update({f"fixed/M{M}": dict(M=M, fixed_length=True) for M in Ms})
    configs.update({"noise1": dict(noise=1.0), "noise3": dict(noise=3.0), "batch50": dict(batch=0.5)})
    table, keep = {}, {}
    for name, cfg in configs.items():
        errs, w2s, ratio = [], [], []
        for tname, tgt, starts in problems():
            for sname, init in starts:
                th = flexible_run(init, tgt, **cfg)[-1]
                errs.append(centre_line_error(th, tgt)), w2s.append(ink_w2(th, tgt))
                ratio.append(arc_length(th) / arc_length(tgt))       # drawn length / target length
                if (tname, sname) == ("star", "tally"):
                    keep[name] = th
        table[name] = summarise(errs, w2s)
        table[name].update(length_ratio_median=float(np.median(ratio)), length_ratio_min=float(np.min(ratio)),
                           length_ratio_max=float(np.max(ratio)),
                           star_tally_length_ratio=arc_length(keep[name]) / arc_length(star()))
        print(name, table[name]["solved"], round(table[name]["median"], 2), round(table[name]["ink_w2_median"], 2),
              "length ratio", round(table[name]["length_ratio_median"], 2), flush=True)
    RES["flexible"] = table
    np.savez(os.path.join(HERE, "flexible_star_fits.npz"), **{k.replace("/", "_"): np.asarray(v) for k, v in keep.items()})
    draw_flexible()


def draw_flexible():
    """Redraw flexible.png from the saved star fits (no refitting)."""
    keep = np.load(os.path.join(HERE, "flexible_star_fits.npz"))
    tgt, Ms = star(), (2, 3, 5, 9, 17)
    fig, ax = plt.subplots(2, 5, figsize=(12.5, 5.5))
    for r, (prefix, lab) in enumerate((("", "free length"), ("fixed_", "fixed length"))):
        for a, M in zip(ax[r], Ms):
            draw_strokes(a, tgt, keep[f"{prefix}M{M}"],
                         ("straight strokes" if M == 2 else f"{M - 1} pieces per stroke") if r == 0 else None)
        ax[r, 0].set_ylabel(lab, fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "flexible.png"), dpi=150)
    plt.close(fig)


def channel_run(kind, init, tgt, C):
    """Fit on a C-channel image: stroke i, and target stroke i, are drawn in channel i mod C.

    The loss is the ordinary single-channel loss applied to each channel and summed,
    as one would for an RGB image. It is never told which stroke is which.
    For W2 that is one matching in which ink may only be paired with ink of its own channel.
    """
    K, per = len(tgt), 40
    col = np.arange(K) % C
    chan, ty, onehot = np.repeat(col, per), stroke_points(tgt), jnp.array(np.eye(C)[col])
    if kind == "w2":
        forbid = 1e6 * (chan[:, None] != chan[None, :])

        def pre(th):
            x, y = np.asarray(stroke_points(th)), np.asarray(ty)
            return linear_sum_assignment(((x[:, None] - y[None]) ** 2).sum(-1) + forbid)[1]
        f = lambda th, perm: w2_sq(stroke_points(th), ty, perm)
    else:
        blurs = (0,) if kind == "pixel" else (0, 1, 2, 4, 8, 16)
        img = lambda s_: jnp.einsum("kxy,kc->cxy", jax.vmap(lambda a: soft_segment(P, a[0], a[1]))(s_), onehot)
        T, pre = img(tgt), None
        f = lambda th, _: sum(blurred_l2(img(th)[c], T[c], blurs) for c in range(C))
    return adam(jax.jit(jax.grad(f)), init, pre=pre)


def fig_colour():
    """Give the strokes colours: each loss applied channel by channel."""
    table, keep = {}, None
    for kind, Cs in (("w2", (1, 2, 3, None)), ("pixel", (None,)), ("blurred", (None,))):
        for C in Cs:
            errs = []
            for tname, tgt, starts in problems():
                for sname, init in starts:
                    h = channel_run(kind, init, tgt, C or len(tgt))
                    errs.append(centre_line_error(h[-1], tgt))
                    if (kind, C, tname, sname) == ("w2", None, "star", "tally"):
                        keep = h
            key = f"{kind}/{'one per stroke' if C is None else C}"
            table[key] = summarise(errs)
            print(key, table[key]["solved"], round(table[key]["median"], 2), flush=True)
    RES["colour"] = table

    tgt = star()
    cols = (0, 50, 150, 300, 600)
    fig, ax = plt.subplots(1, 5, figsize=(12.5, 2.9))
    for a, i in zip(ax, cols):
        show(a, np.ones((N, N, 3)), f"step {i}")
        for k in range(len(tgt)):
            a.plot(*np.asarray(tgt[k]).T, color=STROKE_COLS[k], lw=7, alpha=0.22, solid_capstyle="round")
            a.plot(*np.asarray(keep[i][k]).T, color=STROKE_COLS[k], lw=2.4, solid_capstyle="round")
        a.set_xlim(0, N), a.set_ylim(N, 0)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "colour.png"), dpi=150)
    plt.close(fig)


def gif(name, frames, scale=3, pad=6):
    out = []
    for panels in frames:
        big = [np.kron(p, np.ones((scale, scale, 1))) for p in panels]
        gap = np.ones((big[0].shape[0], pad, 3))
        row = np.concatenate(sum([[b, gap] for b in big], [])[:-1], 1)
        out.append((255 * np.clip(row, 0, 1)).astype(np.uint8))
    out += [out[-1]] * 15
    imageio.mimsave(os.path.join(OUT, name), out, duration=0.07, loop=0)


if __name__ == "__main__":
    import sys
    figs = dict(line=fig_line, blob=fig_blob, dots=fig_dots, strokes=lambda: fig_stalled(fig_strokes()),
                flexible=fig_flexible, colour=fig_colour, draw_flexible=draw_flexible)
    path = os.path.join(HERE, "results.json")
    names = sys.argv[1:] or [n for n in figs if n != "draw_flexible"]          # e.g. `python figures.py colour` redoes one part
    if sys.argv[1:] and os.path.exists(path):
        RES.update(json.load(open(path)))
    for n in names:
        figs[n]()
    with open(path, "w") as f:
        json.dump(RES, f, indent=1)
