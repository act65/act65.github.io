---
title: Plug-in guidance is overconfident
subtitle: What happens when you guide a flow with the likelihood of its own prediction, worked out exactly on one Gaussian and one mixture.
layout: post
categories:
    - research
description: "Guiding a flow-matching prior with grad log p(y | E[x1 | x_t]) is the standard trick for posterior sampling. On a one-dimensional Gaussian it shrinks the posterior variance from s^2/(1+s^2) to exp(-1/s^2), and it makes the ODE stiff in the middle of the path."
tags:
  - research
  - machine-learning
  - mathematics
  - flows
  - bayesian-inference
---

You have a flow trained on a prior $p(x_1)$, a likelihood $p(y \mid x_1)$ and an observation $y$, and you want samples from the posterior $p(x_1 \mid y)$ without training anything new. The usual move is guidance: add a likelihood gradient to the velocity while you integrate. The gradient you need is intractable, so everyone replaces it with the gradient of the likelihood at the flow's current guess of $x_1$. This post works out what that replacement does on two problems where everything can be computed exactly: a Gaussian prior, and a prior with two modes.

In short:
- The replacement overweights the likelihood by a factor $1 + \mathrm{Var}(x_1 \mid x_t)/\sigma^2$. The overweighting is worst in the middle of the path.
- On the Gaussian it shrinks the posterior variance from $\sigma^2/(1+\sigma^2)$ to $e^{-1/\sigma^2}$. At $\sigma = 0.3$ that is $1.5 \times 10^{-5}$ instead of $0.083$.
- It makes the ODE stiff in the middle of the path, with slope $1/\sigma^2$. The exact guided flow is stiff only near the end, with slope $1/(2\sigma)$.
- On the two-mode prior every sample lands at one point between the modes, where the prior has almost no mass.

The code for every number and figure is in [`code/guidance-overconfidence/figures.py`](https://github.com/act65/act65.github.io/blob/master/code/guidance-overconfidence/figures.py). There are no neural networks in it; all scores and denoisers are closed form.

## Exact guidance for a flow

Take the flow-matching interpolant with a Gaussian source,

$$ x_t = (1-t)\,x_0 + t\,x_1, \qquad x_0 \sim \mathcal N(0, I), \quad x_1 \sim p(x_1). $$

Write $s(x,t) = \nabla_x \log p_t(x)$ for the score of $x_t$. Because $x_0$ is Gaussian, Tweedie's formula gives $\mathbb E[x_0 \mid x_t = x] = -(1-t)\,s(x,t)$. Since $x_1 = (x_t - (1-t)x_0)/t$, the velocity $b(x,t) = \mathbb E[x_1 - x_0 \mid x_t = x]$ is

$$ b(x,t) = \frac{x}{t} + \frac{1-t}{t}\, s(x,t). $$

Now condition on $y$. The source $x_0$ is independent of $(x_1, y)$, so the posterior flow uses the same interpolant with $x_1 \sim p(x_1 \mid y)$, and the identity above holds with the posterior score. By Bayes' rule, $\nabla_x \log p_t(x \mid y) = s(x,t) + \nabla_x \log p(y \mid x_t = x)$, so

$$ b(x, t \mid y) = b(x,t) + \frac{1-t}{t}\, \nabla_x \log p(y \mid x_t = x). $$

This is exact, and it holds for a deterministic ODE flow; no noise needs to be injected. The only hard part is the likelihood of $y$ given the *intermediate* state:

$$ p(y \mid x_t) = \int p(y \mid x_1)\, p(x_1 \mid x_t)\, dx_1 . $$

## The plug-in approximation

The standard fix replaces $p(x_1 \mid x_t)$ by a point mass at the denoiser $\hat x_1(x_t) = \mathbb E[x_1 \mid x_t]$:

$$ \nabla_x \log p(y \mid x_t) \;\approx\; \nabla_x \log p\big(y \mid \hat x_1(x_t)\big). $$

This is the approximation behind diffusion posterior sampling ([DPS, Chung et al., ICLR 2023](https://arxiv.org/abs/2209.14687)). DPS itself rescales the gradient with a step size tuned by hand. Below I keep the weight $(1-t)/t$ that the exact flow uses, so that the only change from exact guidance is the point mass.

## A Gaussian prior

Let the prior be $x_1 \sim \mathcal N(0,1)$ and the likelihood be $y \mid x_1 \sim \mathcal N(x_1, \sigma^2)$. With $v_t = (1-t)^2 + t^2$, the variance of $x_t$, the conditional of $x_1$ is

$$ x_1 \mid x_t \sim \mathcal N\big(k_t x_t,\; r_t\big), \qquad k_t = \frac{t}{v_t}, \qquad r_t = \frac{(1-t)^2}{v_t}. $$

The two likelihoods differ only in their variance:

$$ \text{exact: } p(y \mid x_t) = \mathcal N\big(y;\, k_t x_t,\; \sigma^2 + r_t\big), \qquad \text{plug-in: } \mathcal N\big(y;\, k_t x_t,\; \sigma^2\big). $$

The plug-in drops $r_t$, the uncertainty about where $x_t$ will end up. Both gradients point the same way, but the plug-in one is larger by the factor

$$ 1 + \frac{r_t}{\sigma^2} = 1 + \frac{\mathrm{Var}(x_1 \mid x_t)}{\sigma^2}. $$

This factor is 1 at $t = 1$, where the flow knows its endpoint. Earlier in the path, and especially when $\sigma$ is small, it is large.

Every velocity here is linear in $x$, so a Gaussian stays Gaussian and the final mean and variance follow from two scalar ODEs. Exact guidance returns the true posterior $\mathcal N\big(y/(1+\sigma^2),\, \sigma^2/(1+\sigma^2)\big)$ to solver precision. With plug-in guidance the variance obeys $\dot V = 2a(t)V$. The prior part of $a$ maps $\mathcal N(0,1)$ to itself, so it contributes nothing over the whole path. The guidance part contributes $-2\int_0^1 \frac{t(1-t)}{v_t^2\,\sigma^2}\,dt$, and the integral equals $\tfrac12$. So

$$ \mathrm{Var}_{\text{plug-in}} = e^{-1/\sigma^2} \qquad\text{against}\qquad \mathrm{Var}_{\text{true}} = \frac{\sigma^2}{1+\sigma^2}. $$

The true variance shrinks like $\sigma^2$, but the plug-in variance shrinks exponentially in $1/\sigma^2$. The mean is wrong too: it is pushed past the observation.

![Gaussian prior: true posterior vs plug-in guidance]({{ site.baseurl }}/assets/guidance-overconfidence/gaussian.png)

> Left: prior $\mathcal N(0,1)$, observation $y = 1.5$, likelihood width $\sigma = 0.7$. The true posterior is $\mathcal N(1.01, 0.33)$; plug-in guidance gives $\mathcal N(1.63, 0.13)$, centred beyond $y$. Right: plug-in mean and variance divided by the true ones, across $\sigma$. Below $\sigma \approx 0.3$ the variance is effectively zero.

## Stiffness

The same factor sets how hard the guided ODE is to integrate. The slope $\lvert \partial b / \partial x \rvert$ bounds how fast nearby trajectories can pull apart or squeeze together, and an explicit solver needs steps smaller than about the inverse of it.

- **Plug-in.** The guidance adds $t(1-t)/(v_t^2\sigma^2)$ to the slope. This peaks at $t = \tfrac12$ with value $1/\sigma^2$.
- **Exact.** The added slope is $t(1-t)/\big(v_t^2(\sigma^2 + r_t)\big)$. While $r_t \gg \sigma^2$ it stays of order one. It only becomes large where $1 - t \approx \sigma$, near the end, and there it peaks at $1/(2\sigma)$.

![Stiffness of exact vs plug-in guidance]({{ site.baseurl }}/assets/guidance-overconfidence/stiffness.png)

> Left: $\lvert \partial b/\partial x\rvert$ along the path for three likelihood widths. The exact flow (blue) gets stiff late; the plug-in flow (red) is stiffest in the middle. The dips are where the slope changes sign. Right: the worst case over $t$ scales as $1/(2\sigma)$ for exact guidance and $1/\sigma^2$ for plug-in.

Sharp evidence makes any posterior flow somewhat stiff, because the flow has to squeeze the prior into a small region. But the exact flow does the squeezing late, once the trajectory has mostly settled. The plug-in flow applies the full sharpness of the likelihood halfway through, while $x_t$ still says little about $x_1$. Much of the step-size sensitivity of guided samplers comes from the approximation, not from the posterior.

## A prior with two modes

Now let the prior be an equal mixture of $\mathcal N(-2, 0.3^2)$ and $\mathcal N(2, 0.3^2)$, and observe $y = 0.5$ with $\sigma = 0.5$. The true posterior puts 99.7% of its mass on the right mode, centred near 1.6. Each mixture component is Gaussian, so the exact $p(y \mid x_t)$ is still closed form: it is a mixture over components. I integrated 20,000 particles with RK4 under each guidance rule.

![Two-mode prior: trajectories and final samples]({{ site.baseurl }}/assets/guidance-overconfidence/mixture.png)

> Left: 60 trajectories from the same starting points under exact (blue) and plug-in (red) guidance. Right: samples at $t = 1$. Exact guidance matches the true posterior (right-mode weight 0.996 vs 0.997). Plug-in guidance sends every particle to $x \approx 0.54$, standard deviation 0.02, between the two modes where the prior has almost no mass.

Here is why. Midway along the path, a particle near $x_t = 0$ could end up in either mode, so the denoiser $\hat x_1(x_t)$ is the average of the two: close to 0, a value the prior almost never produces. The plug-in rule pulls this average towards $y$ and stops when it gets there. The particles merge into one trajectory, and as $t \to 1$ the average becomes the endpoint itself. Bayes' rule can only reweight the prior, so a posterior cannot put mass where the prior has none. Plug-in guidance does exactly that.

## What fixes it, and what this does not show

The Gaussian case says what is missing: the variance $r_t$ of $p(x_1 \mid x_t)$. Keeping a Gaussian approximation of $p(x_1 \mid x_t)$ with both its mean and its variance, as [ΠGDM (Song et al., ICLR 2023)](https://mlanthology.org/iclr/2023/song2023iclr-pseudoinverseguided) does, makes guidance exact on the Gaussian prior, provided the variance used is the true $r_t$. On the mixture, $p(x_1 \mid x_t)$ is bimodal in the middle of the path, so no single Gaussian can be exact. This is the case where guidance needs either a better model of $p(x_1 \mid x_t)$ or a flow trained on the posterior directly.

These are one-dimensional toys with exact denoisers. They do not cover learned denoisers, high dimensions, or the hand-tuned step sizes that DPS uses in practice, which partly compensate for the overweighting. What they do show is that the error comes from the approximation itself, before any network enters: it is in the direction of overconfidence, and it can be exponentially large.
