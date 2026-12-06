---
title: The Bayesian Computation Wishlist
subtitle: What a Bayesian wants to compute, and the one integral in the way
layout: post
categories:
    - proposal
description: "A list of the things a Bayesian wants to compute, organised by what makes each one hard: two primitives, one integral, the things samples give you for free, and the things that hit the same integral again."
takeaways:
  - "Bayesian computation rests on two primitives, evaluating a likelihood and drawing samples, and is blocked by one integral, the evidence."
  - "Anything that is an average of a known function over the posterior is cheap once you can sample. Entropy, KL divergence, Bayes factors and expected information gain are each an easy average plus the log evidence, so they are the same wall again."
  - "The most probable value and the score (the gradient of the log density) need neither samples nor the evidence, because the evidence does not depend on the parameters."
tags:
  - notes
  - formalised
  - open-question
  - uncertainty
  - probability
  - machine-learning
license: CC-BY-4.0
---

This is a list of the things a Bayesian wants to compute. It is a wishlist because most of them can't be computed directly. I wrote it as an organising principle for myself, and it is aimed at other machine learning researchers. It is about what we want, and it stays away from particular methods.

I hold that Bayesian reasoning is what coherent reasoning under uncertainty is. There are arguments for that: if your betting prices break the rules of probability, someone can take your money for certain, [which I wrote about here]({{site.baseurl}}/uncertainty-via-bets/), and Cox's theorem gets to probability from a few requirements of consistency, though with known gaps. [^cox] I won't defend the position further here. The question for this post is what it costs.

## One equation

$$
p(\theta \mid D) = \frac{p(D \mid \theta)\,p(\theta)}{p(D)}, \qquad p(D) = \int p(D \mid \theta)\,p(\theta)\,d\theta
$$

$\theta$ is what we don't know, $D$ is the data, $p(\theta)$ is the prior and $p(\theta \mid D)$ is the posterior. Everything on the list follows from this equation. Everything hard on the list comes from its denominator, $p(D)$, called the evidence. It is an integral over every possible $\theta$.

## How the list is organised

- **Two primitives.** Evaluating a likelihood, and drawing samples.
- **One wall.** The evidence.
- **The free tier.** Anything that is the average of a function you can evaluate. Once you have samples from the posterior, it is an average over them.
- **Around the wall.** Two things that need neither samples nor the evidence, because the evidence doesn't depend on $\theta$.
- **The wall again.** Anything that needs the posterior's density with its normalising constant. Samples don't give you these.

| | Want | What it needs |
| :--- | :--- | :--- |
| 1 | Evaluate the likelihood $p(D \mid \theta)$ | A model you can write down |
| 2 | Draw samples | A sampler |
| 3 | The evidence $p(D)$ | The integral |
| 4 | The posterior $p(\theta \mid D)$ | Samples, without the integral |
| 5 | Expectations, means, variances | Posterior samples |
| 6 | Marginals | Posterior samples |
| 7 | Credible intervals | Posterior samples |
| 8 | Predictions | Posterior samples |
| 9 | The most probable $\theta$ | Optimisation only |
| 10 | The score, $\nabla_\theta \log p(\theta \mid D)$ | Gradients of the likelihood and prior |
| 11 | Entropy of the posterior | An average, plus the evidence |
| 12 | How much the data taught us (KL divergence) | An average, minus the evidence |
| 13 | Comparing models (Bayes factors) | The evidence, twice |
| 14 | What to measure next (expected information gain) | The evidence, for every possible outcome |

<div markdown="1" class="code">
**A running example where nothing is hard.** One unknown number $\theta$, with prior $\mathcal{N}(0, 1)$. Ten noisy readings of it, each $\mathcal{N}(\theta, 1)$, averaging 0.8.

This model is simple enough that every item on the list has a formula. So it can show what each item is, and check the claims below. Real models are not like this.
</div>

## The primitives

**1. Evaluating the likelihood.** Given one setting of $\theta$, compute how probable the data is. This is how data gets to influence beliefs.

Some models can't do this. A climate model or an epidemic simulator is a piece of code: you can run it to produce data for a given $\theta$, but you can't write down the probability of the data you saw. That is its own field, simulation-based inference. [^sbi]

**2. Drawing samples.** Produce values that follow a given distribution. If you can sample from a distribution you can estimate most things about it by averaging, with the exceptions in the last tier.

## The wall

**3. The evidence.** $p(D)$ is the probability of the data under the model, averaged over everything $\theta$ might be. It is hard because the integral is over all of $\theta$, and almost all of its value comes from a tiny region you have to find.

**4. The posterior.** This is the goal: what we believe about $\theta$ after seeing $D$. It has the evidence in its denominator. But the evidence is a constant, and methods for drawing samples only need the posterior up to a constant. So we can often get samples from the posterior without ever computing $p(D)$. That is why Bayesian inference is practical at all.

<div markdown="1" class="code">
**The example.** The posterior is $\mathcal{N}(0.73, 0.30^2)$. The log evidence is $-13.4$.
</div>

## Free once you can sample

Each of these is $\mathbb{E}[f(\theta)]$ for an $f$ you can evaluate. With samples $\theta_1, \dots, \theta_N$ from the posterior it is $\frac{1}{N}\sum_i f(\theta_i)$.

**5. Expectations.** The mean is $f(\theta) = \theta$. The variance and any other summary work the same way.

**6. Marginals.** If $\theta$ has a million components and you care about one, keep that component of each sample and ignore the rest. This gives samples from the marginal. It doesn't give its density.

**7. Credible intervals.** A 95% interval runs from the 2.5th to the 97.5th percentile of the samples.

**8. Predictions.** For each posterior sample, generate new data from the model. The spread of the results includes our uncertainty about $\theta$.

"Once you can sample" hides a lot. Sampling the posterior is primitive 2 applied to the hardest distribution in the problem, and the error falls only as $1/\sqrt{N}$ in the number of independent samples.

<div markdown="1" class="code">
**The example.** The posterior mean is 0.73 and the 95% interval is 0.14 to 1.32.
</div>

## Around the wall

The evidence is a constant: it doesn't depend on $\theta$. So anything that only asks how the posterior *changes* with $\theta$ never meets it.

**9. The most probable $\theta$.** Finding the peak of the posterior needs no samples and no evidence, only optimisation. It is the cheapest item here and it is what most of machine learning does. It is also the least trustworthy summary: in high dimensions the peak is usually nowhere near where most of the probability is. I wrote about why [here]({{site.baseurl}}/typicality/).

**10. The score.** The gradient of the log posterior with respect to $\theta$:

$$
\nabla_\theta \log p(\theta \mid D) = \nabla_\theta \log p(D \mid \theta) + \nabla_\theta \log p(\theta)
$$

The $\log p(D)$ term has gone, because its gradient is zero. The score says which way is uphill from any $\theta$, and many samplers are built on it. It is the one widely useful quantity about the posterior that is cheap for any model you can differentiate.

<div markdown="1" class="code">
**The example.** The score is $8 - 11\theta$. It is zero at the peak, $\theta = 0.73$, and at $\theta = 0$ it is 8: move right.
</div>

## The wall again

These need the logarithm of the posterior density itself, constant included.

But we can evaluate the posterior up to its constant, since $p(\theta \mid D)\,p(D) = p(D \mid \theta)\,p(\theta)$ and both factors on the right are computable. So each of these splits into a free average and the log evidence.

**11. Entropy.** How spread out our beliefs are.

$$
H = -\mathbb{E}\left[\log p(\theta \mid D)\right] = \underbrace{-\mathbb{E}\left[\log p(D \mid \theta) + \log p(\theta)\right]}_{\text{free}} + \log p(D)
$$

**12. KL divergence from prior to posterior.** How much the data taught us.

$$
D_{KL} = \mathbb{E}\left[\log \frac{p(\theta \mid D)}{p(\theta)}\right] = \underbrace{\mathbb{E}\left[\log p(D \mid \theta)\right]}_{\text{free}} - \log p(D)
$$

**13. Bayes factors.** To compare two models, take the ratio of their evidences, $p(D \mid M_1) / p(D \mid M_2)$. A model that spreads its predictions thinly over many possible datasets gets a low evidence for any one of them, so this penalises complexity without being told to. [^mackay] It is two evidence calculations. It is also sensitive to the prior in a way the posterior isn't. [^kass]

**14. Expected information gain.** How much we expect to learn from an experiment $d$ before running it: the expected KL divergence from our current beliefs to our beliefs after seeing its outcome $x$.

$$
\text{EIG}(d) = \mathbb{E}_{x \sim p(x \mid d)}\left[D_{KL}\big(p(\theta \mid x, d)\,\|\,p(\theta)\big)\right]
$$

This is the formal answer to "what should I do next". It is also the worst item on the list. It needs the evidence of every outcome the experiment might have, and that for every experiment being considered. [^eig]

So this tier is not a second kind of difficulty. It is the same wall, met once, twice or many times.

<div markdown="1" class="code">
**The example.**

| | Free average | Log evidence | Result | Formula |
| :--- | ---: | ---: | ---: | ---: |
| Entropy | 13.646 | $-13.426$ | 0.220 | 0.220 |
| KL divergence | $-12.417$ | $-13.426$ | 1.009 | 1.009 |

The data favour this model over "$\theta$ is exactly 0" by a Bayes factor of 5.5. One more reading is expected to teach us 0.044 nats. A reading from an instrument three times noisier is expected to teach 0.005, so it is worth about a ninth as much.
</div>

The code for the example is [here](https://github.com/act65/act65.github.io/blob/master/code/bayes-wishlist/example.py).

***

[^cox]: Cox, R. T. (1946). Probability, frequency and reasonable expectation. *American Journal of Physics, 14*(1), 1-13. For the gaps, Halpern, J. Y. (1999). A counterexample to theorems of Cox and Fine. *Journal of Artificial Intelligence Research, 10*, 67-85.
[^sbi]: Cranmer, K., Brehmer, J., & Louppe, G. (2020). The frontier of simulation-based inference. *Proceedings of the National Academy of Sciences, 117*(48), 30055-30062.
[^mackay]: MacKay, D. J. C. (2003). *Information Theory, Inference, and Learning Algorithms*, chapter 28. Cambridge University Press.
[^kass]: Kass, R. E., & Raftery, A. E. (1995). Bayes factors. *Journal of the American Statistical Association, 90*(430), 773-795.
[^eig]: Rainforth, T., Foster, A., Ivanova, D. R., & Bickford Smith, F. (2024). Modern Bayesian experimental design. *Statistical Science, 39*(1), 100-114.
