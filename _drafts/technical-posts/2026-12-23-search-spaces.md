---
title: Four ways to look for the same answer
subtitle: Solving one small MDP in value space, policy space, a factorised space and a quotient space
layout: post
categories:
  - research
description: "Value iteration, policy gradient, an over-parameterised model and a symmetry quotient all solve the same MDP. Each is a choice of search space, and each choice bends the path, rescales the step and trades something away."
takeaways:
  - "A search space is a map from parameters to value functions. A step in the parameters moves the value function by the same step multiplied by a matrix K, and K is where the spaces differ."
  - "Over-parameterisation looks 30 times faster at a fixed step size and is no faster once every method gets its own best step size (150 configurations). It mostly buys a bigger step and a narrower stable range."
  - "Plain value iteration is about 40% faster with a step size near 1.6 than with the textbook 1, on dense random MDPs."
  - "A symmetry quotient is exact and costs by the orbit, not the state. Averaging over orbits does nothing for exact backups and cuts sampling noise by the square root of the orbit size."
tags:
  - reinforcement-learning
  - optimisation
  - symmetry
license: CC-BY-4.0
---

<!-- Draft written in a Claude session, 2026-12-23, from the mdps repo (branch finish-tidy).

Yours, from your answers: the motivation (stumbled across the value polytope paper and liked
it), that you expected over-parameterisation to help, the reader (knows a Bellman operator),
"what can be gained / lost" as the frame, and that every open question is fair game.

Lines and choices I supplied, not you (cut what isn't yours):
- Title, subtitle, description, takeaways, tags, category (research? or play).
- The unifying formalism: a search space as a map f, and K = J J^T as the thing to compare.
  It is the tangent-kernel view that mdp/generalisation.py already takes, but the choice to
  hang the whole post on it is mine.
- "A bigger step, not a better direction" and the gained / lost table.
- The one sentence saying you expected over-parameterisation to help. Your heuristics say not
  to go over past beliefs, so cut it if it reads that way.
- All eight questions at the end. Reorder, cut, add.

Numbers: every number is from the repo's README and result files (figs/search_space/lr_sweep.json,
results/scaling_sweep/, results/two_factor_check/, figs/symmetry/quotient.json). Three are worth
your eye before publishing:
- "about 30 times" is one example MDP (roughly 40 iterations against 1300).
- The 8 "faster" value-iteration configurations in the scaling sweep are measured against
  tabular value iteration on a coarse step-size grid, which understates it. The post says so.
- "error falls roughly like 1/t" is read off the slope of the convergence plot, not fitted.

Check before publishing: the repo link (must be public, and finish-tidy merged); figures are
in assets/search-spaces/. -->

I stumbled across [The Value Function Polytope in Reinforcement Learning](https://arxiv.org/abs/1901.11524)
and liked it. It draws the set of all value functions an MDP can have as a shape, and once
there is a shape you can watch algorithms move around on it. So I built a
[small repo](https://github.com/act65/mdps) to do that.

The thing I ended up caring about is not any one algorithm. It is that value iteration,
policy gradient, an over-parameterised network and a symmetry-reduced model are all looking
for the same answer in different **search spaces**, and the choice of space decides the path,
the speed and what can go wrong.

## The setting

A tabular MDP with transitions $P$, rewards $r$ and discount $\gamma$. Every policy $\pi$
has a value function $V^\pi = (I - \gamma P_\pi)^{-1} r_\pi$, and we want
$V^\* = \max_\pi V^\pi$, the fixed point of the Bellman optimality operator $T$.

With two states a value function is a point in the plane, so everything can be drawn. The
grey region below is the **value polytope**, the set $\\{V^\pi\\}$ over all policies. Its
corners are the deterministic policies. The star is $V^\*$.

![Value iteration, policy iteration and policy gradient from the same six starting policies on the value polytope of a two-state MDP, and their distance to the optimum against iteration]({{ site.baseurl }}/assets/search-spaces/paths.png)

Three algorithms, one answer, three very different routes. That is the puzzle in one picture.

## A search space is a map

Pick parameters $\theta$ and a map $f$ that turns them into a value function, $V = f(\theta)$.
That pair is the search space. An algorithm then picks a direction $g$ it would like $V$ to
move in, and takes a step in the parameters:

$$
\theta \leftarrow \theta + \eta \, J^\top g, \qquad J = \frac{\partial f}{\partial \theta}.
$$

To first order the value function moves by

$$
V \leftarrow V + \eta \, K g, \qquad K = J J^\top .
$$

So every search space comes with a matrix $K$ that sits between the step you asked for and
the step you get. Its size rescales the step. Its shape bends the path. Where it vanishes,
you stall. The four spaces in this post are four choices of $K$.

| search space | parameters | $K$ |
|---|---|---|
| values | $V$ itself | $I$ |
| policies | logits, $\pi = \mathrm{softmax}(\theta)$ | $\partial V^\pi / \partial \theta$, squared; shrinks to zero at the corners |
| factorised | $V = W_1 W_2 \cdots W_N$ | depends on the size of the factors; grows with them |
| quotient | one value per orbit of a symmetry | orbit size $\times$ averaging over the orbit |

## Values

The naive space: search over $V$ directly, with $g = TV - V$. That is value iteration,
$V \leftarrow V + \eta\,(TV - V)$, and $K = I$.

What you gain is a contraction. The error shrinks geometrically, at rate $\gamma$ when
$\eta = 1$. What you give up is meaning: an iterate $V_t$ is an estimate, not the value of
any policy, so the path is free to leave the polytope, and in the picture above it does.

Drawn as a vector field, $TV - V$ is defined on the whole plane. It is piecewise linear, with
kinks where the greedy action changes.

![The three update rules as vector fields on value space: value iteration's field covers the plane, policy gradient's exists only on the polytope and slows near its corners, policy iteration sends every policy to a corner]({{ site.baseurl }}/assets/search-spaces/fields.png)

One thing I did not expect. The textbook step size is $\eta = 1$. On dense random MDPs a step
size near 1.6 is about 40% faster (roughly 40 iterations against 65 at $\gamma = 0.9$, and
500 against 900 at $\gamma = 0.99$). More on why that matters below.

## Policies

Search over policies and report $V^\pi$. Now every iterate is the value of a real policy, so
the path can never leave the polytope and never overshoots $V^\*$.

Policy iteration uses the corners only. It evaluates the current policy exactly and jumps to
the greedy one. In the two-state example it is done in one or two steps, and which corner a
policy jumps to depends only on $V(s_1) - V(s_2)$, which is why the right-hand panel above is
split into bands.

Policy gradient uses the interior, with $\theta$ the logits of a softmax policy. Here $K$ is
not constant. As a policy approaches a corner its softmax gradient vanishes, and $K$ with it.
The optimum is a corner. So policy gradient slows down exactly as it arrives, and its error
falls roughly like $1/t$ where value iteration's falls like $\gamma^t$.

You can fight that with a very large step size. With $\eta$ in the tens, policy gradient
behaves much like policy iteration and solves small random MDPs in a handful of steps. But
then a fifth or more of problems do not converge at all within the budget I gave them.

## Factorised

Now write the thing being optimised as a product of matrices, $V = W_1 W_2 \cdots W_N$ (or
the same for the logits), and take gradient steps on the factors. Nothing new can be
represented. Only the search space has changed. I expected this to help, following
[Implicit Acceleration by Overparameterization](https://arxiv.org/abs/1802.06509).

At first sight it does. Same starting points, same step size:

![Tabular and over-parameterised value iteration and policy gradient from the same starts with the same step size: the over-parameterised paths bend away from the tabular ones]({{ site.baseurl }}/assets/search-spaces/factorised-paths.png)

The factorised paths bend, and they arrive about 30 times sooner (roughly 40 iterations
against 1300 here). But $K$ explains most of it before any experiment: the factors multiply
into $K$, so the same $\eta$ is a much larger step. The honest comparison gives every method
its own best step size.

![Iterations to converge against step size for eight search spaces on 64 random MDPs: the over-parameterised curves are the tabular curves shifted to smaller step sizes]({{ site.baseurl }}/assets/search-spaces/step-size-sweep.png)

The factorised curves are the tabular curves, shifted left by a factor of about 100, with a
narrower stable range. At their best step sizes on these 64 MDPs (4 states, 3 actions,
$\gamma = 0.9$): value iteration needs 64 iterations and its factorised version 82; policy
gradient needs 4 and its factorised version 11.

I repeated that over 2 to 32 states, three discounts and 2 to 6 factors. Of 60 factorised
policy-gradient configurations, one was faster than tabular, 30 were slower and 27 had no
step size at which three quarters of the MDPs converged. Value iteration looked better: 8
faster, 14 about the same, 23 slower, 15 not converging. Five of the 8 had two factors,
and the clearest was two factors at $\gamma = 0.9$, at about half the iterations.

That one is worth a closer look because $K$ can be written down. With $V = A b$ and $A$
orthogonal, a step moves $V$ by

$$
\eta \,(1 + \lVert b \rVert^2)\,(TV - V),
$$

a scalar multiple of the tabular step. So a two-factor model is, at least to begin with,
value iteration with a different step size. And tabular value iteration with a step size of
1.6 turns out to be just as fast:

![Two-factor value iteration against tabular value iteration on fine step-size grids: tabular at its best step size matches or beats two factors at every size]({{ site.baseurl }}/assets/search-spaces/two-factors.png)

The speed-up was over-relaxation. My coarse grid had offered tabular value iteration a step
size of 1 or 1.78, and 1.78 was too much for some MDPs. So I now read the 8 "faster" cases as
a statement about my grid.

What over-parameterisation gained, in everything I tried: a bigger step, not a better
direction. What it lost: stability. I have only tried dense random MDPs and deep *linear*
models, so that is where the claim stops.

## Quotient

The last space comes from structure in the problem and not from the optimiser. A symmetry of
an MDP is a relabelling of states that leaves $P$ and $r$ unchanged. States in the same orbit
are interchangeable, $V^\*$ is constant on each orbit, and so you only need one number per
orbit. That is the quotient MDP.

![Solving a symmetric MDP through its quotient: cost against number of states, the error of the lifted solution, and policy gradient iterations on the full and quotient problems]({{ site.baseurl }}/assets/search-spaces/quotient.png)

What you gain is dimension, exactly. The quotient's solution, copied back to every state in
each orbit, matches the full solution to about $10^{-15}$. Its cost goes with the number of
orbits: with 6 orbits, value iteration on 600 states takes about 30 times longer than on the
quotient.

Here $K$ is the orbit size times an average over the orbit. The "orbit size" part is a step
size again: policy gradient on the quotient needs about 75 iterations whatever the orbit
size, while on the full problem it needs more in proportion (615 at orbits of 8). The
"average" part is more interesting. You can keep the full state space and just average each
update over the orbits. Does that speed things up?

![Averaging updates over orbits: no change to the rate with exact backups, a lower noise floor with sampled backups]({{ site.baseurl }}/assets/search-spaces/pooling.png)

With exact Bellman backups, no. Both versions contract at exactly $\gamma$. Value iteration
removes the asymmetric part of its error in a few steps by itself; the slow part is already
symmetric, and averaging does not touch it. With *sampled* backups, yes: every state in an
orbit contributes a sample to the same estimate, and the error floor of Q-learning drops by
the square root of the orbit size (I measured 2.84 for orbits of 8; $\sqrt 8 = 2.83$).

What you lose is generality. The quotient needs the symmetry handed to it. If the symmetry is
only approximate it degrades gently: the value error grows in proportion to how badly the
symmetry is broken, and the policy stays exactly optimal until the break is large enough to
flip an action. But finding a symmetry from $P$ and $r$ alone is, in my code, brute force
over permutations, and I stop it at 9 states.

## Gained and lost

| search space | gained | lost |
|---|---|---|
| values | geometric convergence, a field defined everywhere | iterates are not the value of any policy |
| policies (iteration) | a few exact jumps between corners | a full policy evaluation per jump |
| policies (gradient) | every iterate is a real policy, smooth paths | speed near the optimum, where $K \to 0$ |
| factorised | a larger effective step | stability; no speed once the step size is tuned |
| quotient | dimension, exactly; less sampling noise | you must already know the symmetry |

## Questions

- Two factorisations of the same matrix have different $K$. Is there one whose *shape*, and
  not just its size, helps value iteration or policy gradient at the best step size?
- Everything here is a deep linear model. Does a nonlinearity change the answer, or only
  make $K$ harder to write down?
- Why is 1.6 a good step size for value iteration on dense random MDPs, and what is it on
  sparse or structured ones?
- Policy gradient with a very large step is fast when it works. What decides which problems
  it stalls on?
- Momentum did not help value iteration and helped policy gradient only by widening the
  range of usable step sizes. Is that general?
- Can a symmetry be found from samples, or approximately, for less than it saves?
- Averaging over orbits helps exactly when there is noise. Is "use structure to share
  samples, not to speed up iterations" the right way to think about abstraction in RL more
  widely?
- What is the search space with the best $K$? Natural gradient is one answer for policies.
  Is there a value-space version worth drawing?
