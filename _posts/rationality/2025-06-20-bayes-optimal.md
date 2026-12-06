---
layout: post
title: In what sense is Bayesian updating optimal?
subtitle: Minimising surprise leads to Bayes' rule
permalink: /bayes-optimal/
categories:
    - tutorial
description: "Bayes' rule is optimal in one precise sense: it is the smallest change to your beliefs, measured by KL divergence, that makes you certain of what you observed. The size of that change is how surprised you were."
takeaways:
  - "Bayes' rule is the smallest KL change to your joint beliefs over parameters and data that makes you certain of what you observed, and the size of that change is the surprise of the data."
  - "Asking only to agree with the data on average gives a family of updates, the likelihood raised to a power, all equally coherent under sequential updating. Coherence alone does not pick out Bayes."
  - "A power above 1 sharpens towards the data, which is one way to read classifier-free guidance. A power below 1 tempers data you distrust, and for Gaussian noise it is exactly a noisier sensor."
tags:
  - tutorial
  - formalised
  - open-question
  - uncertainty
  - probability
  - information-theory
revisions:
  - "2025-07-04"
  - "2025-07-24"
license: CC-BY-4.0
---

You may have heard of Bayesian updating. We start with some prior beliefs $p(\theta)$, we observe some data $D$, and we update:

$$
q(\theta) = \frac{p(D\mid\theta)\,p(\theta)}{p(D)}
$$

You may also have heard that this is "optimal". If something is optimal, it must be the best by some measure. So what is Bayes' rule the best at?

It is not about the error of any one prediction. The principle is this. When you update your beliefs in light of new data, choose the new beliefs that fit the data while staying as close as possible to the old ones. Don't add any information beyond what the data forces on you.

To make that precise we need a measure of "close", and a statement of what it means to "fit the data". The post takes them in turn.

<div markdown="1" class="code">
**The running example.** There are three coins in a bag. They come up heads with probability 0.25, 0.5 and 0.75. You pull one out without looking and flip it. It lands heads. Which coin do you think you have?

Before the flip you believe each coin is equally likely: $(0.33, 0.33, 0.33)$. Bayes' rule gives $(0.17, 0.33, 0.50)$ after it.
</div>

## Background

### KL divergence

Say you believed $p(x)$ and now believe $q(x)$. The Kullback-Leibler divergence measures how far you moved:

$$
D_{KL}(q \parallel p) = \int q(x) \log\frac{q(x)}{p(x)}\,dx
$$

Look at the term $\log\frac{q(x)}{p(x)}$. Where $q(x) > p(x)$ you have raised your belief in $x$, and the term is positive. The KL divergence is the average of this, taken over your new beliefs. It is never negative, and it is zero only if $q = p$ everywhere. It is measured in nats, or in bits if the logarithm is base 2.

### Why KL?

There are many ways to measure the distance between two distributions. Everything below depends on choosing this one, so it is worth saying why.

**It has a meaning.** Suppose you designed the shortest possible code for outcomes that follow $p$, and the outcomes really follow $q$. Your messages come out longer than they needed to be. $D_{KL}(q \parallel p)$ is exactly how many extra bits you pay per outcome. So it is the cost of holding the old beliefs in a world described by the new ones.

**It doesn't depend on how you describe the outcomes.** Measure a length in metres or in feet and the KL divergence between two beliefs about it is the same. The obvious alternative, the squared difference between the two densities, changes when you change units.

**Independent things add.** If your beliefs are about two unrelated questions, the KL divergence for the pair is the sum of the two. More generally it obeys a chain rule: the change in your beliefs about $(a, b)$ is the change about $a$, plus the average change about $b$ given $a$. The second derivation below rests on this.

**The direction matters, and only one direction works.** KL is not symmetric. $D_{KL}(q \parallel p)$ averages over the new beliefs, and $D_{KL}(p \parallel q)$ averages over the old ones. Learning rules things out: after the flip, your new beliefs give zero probability to "tails", which the old ones thought possible. $D_{KL}(p \parallel q)$ is infinite whenever that happens. $D_{KL}(q \parallel p)$ stays finite. So the reverse direction can't be used to measure an update that learns anything for certain.

**There is an argument that it is the only choice.** Shore and Johnson set out a few requirements that any method of updating should meet, such as giving the same answer however the problem is described, and treating independent systems independently, and argued that minimising this divergence is the only method that meets them all.[^shore] The argument has been criticised: a hidden assumption has been pointed out, and without it a wider class of measures qualifies. So I'd call it support and not a proof.

So the answer to "optimal in what sense" will be "optimal for KL". With a different measure of distance you would get a different update rule.

### Lagrange multipliers

To find the minimum of a function $f(x)$ among only those $x$ that satisfy a constraint $g(x) = 0$, introduce a new variable $\lambda$ and form

$$
\mathcal{L}(x, \lambda) = f(x) + \lambda\,g(x)
$$

The constrained minimum is at a point where the gradient of $\mathcal{L}$ is zero in both $x$ and $\lambda$. Setting the gradient in $\lambda$ to zero recovers the constraint, and setting the gradient in $x$ to zero balances $f$ against it. Below, the thing being chosen is a whole function $q(\theta)$, and the same recipe applies with derivatives taken with respect to $q$.

## First attempt: agree with the data on average

**Objective.** Find the $q(\theta)$ that minimises $D_{KL}(q \parallel p)$.

**Constraints.**

1. $q$ is a probability distribution: $\int q(\theta)\,d\theta = 1$.
2. $q$ is consistent with the data. As a first attempt, ask that the average log-likelihood of the data under the new beliefs reach some level $L_D$:

$$
\int q(\theta) \log p(D\mid\theta)\,d\theta = L_D
$$

The Lagrangian, with multipliers $\lambda$ and $\gamma$, is

$$
\mathcal{L} = \int q \log\frac{q}{p}\,d\theta + \lambda\left(\int q\,d\theta - 1\right) - \gamma\left(\int q \log p(D\mid\theta)\,d\theta - L_D\right)
$$

Take the derivative of what is inside the integrals with respect to $q$ and set it to zero:

$$
\log q + 1 - \log p + \lambda - \gamma \log p(D\mid\theta) = 0
$$

Solve for $q$:

$$
q(\theta) = p(\theta)\,p(D\mid\theta)^{\gamma}\,e^{-(1+\lambda)}
$$

The last factor is a constant, fixed by the requirement that $q$ integrates to 1. So

$$
q(\theta) = \frac{p(\theta)\,p(D\mid\theta)^{\gamma}}{\int p(\theta')\,p(D\mid\theta')^{\gamma}\,d\theta'}
$$

This is Bayes' rule with the likelihood raised to a power $\gamma$. With $\gamma = 1$ it is Bayes' rule, and the denominator is the evidence $p(D)$. With $\gamma = 0$ nothing is learned. Each value of the target $L_D$ gives a different $\gamma$, and nothing so far says what $L_D$ should be.

<div markdown="1" class="code">
**The coins, after one head.**

| $\gamma$ | Belief in each coin (0.25, 0.5, 0.75) | Average log-likelihood | KL from the prior |
| ---: | :--- | ---: | ---: |
| 0 | 0.333, 0.333, 0.333 | $-0.789$ | 0 |
| 0.5 | 0.241, 0.341, 0.418 | $-0.691$ | 0.024 |
| 1 | 0.167, 0.333, 0.500 | $-0.606$ | 0.087 |
| 2 | 0.071, 0.286, 0.643 | $-0.482$ | 0.268 |
| 7.5 | 0.000, 0.046, 0.954 | $-0.306$ | 0.911 |

A larger $\gamma$ fits the data better and moves further from the prior. Bayes is one row among many.
</div>

## Does coherence pick out $\gamma$?

The obvious extra principle is coherence. If the data arrives in two batches, $D_1$ then $D_2$, you should end up in the same place whether you update twice or once.

Updating twice:

$$
q(\theta) \propto p(\theta)\,p(D_1\mid\theta)^{\gamma}\,p(D_2\mid\theta)^{\gamma}
$$

Updating once:

$$
q(\theta) \propto p(\theta)\,p(D_1, D_2\mid\theta)^{\gamma}
$$

If the batches are independent given $\theta$, which is the usual assumption, then $p(D_1, D_2\mid\theta) = p(D_1\mid\theta)\,p(D_2\mid\theta)$, and the two agree. But they agree for *every* $\gamma$, because $(ab)^\gamma = a^\gamma b^\gamma$. Coherence rules out plenty of update rules. It doesn't rule out any member of this family.[^bissiri]

<div markdown="1" class="code">
**The coins, after a head and then a tail.**

| $\gamma$ | Two steps | One step |
| ---: | :--- | :--- |
| 0.5 | 0.317, 0.366, 0.317 | 0.317, 0.366, 0.317 |
| 1 | 0.300, 0.400, 0.300 | 0.300, 0.400, 0.300 |
| 2 | 0.265, 0.471, 0.265 | 0.265, 0.471, 0.265 |

</div>

## Second attempt: be certain of what you saw

The free parameter came from the constraint. Asking only to agree with the data *on average* is too weak.

Here is a stronger version. Hold beliefs about the parameters and the data together. Before the observation the joint belief is $p(\theta, D) = p(\theta)\,p(D\mid\theta)$. After observing $D_{obs}$, the new joint belief $q(\theta, D)$ should be certain of what was seen: $q(D_{obs}) = 1$. (Take the data to be discrete, to keep this clean.) Now minimise $D_{KL}(q(\theta, D) \parallel p(\theta, D))$ subject to that.

The chain rule for KL splits the objective in two:

$$
D_{KL}\big(q(\theta, D) \parallel p(\theta, D)\big) = D_{KL}\big(q(D) \parallel p(D)\big) + \mathbb{E}_{q(D)}\Big[D_{KL}\big(q(\theta\mid D) \parallel p(\theta\mid D)\big)\Big]
$$

The first term is fixed by the constraint. Since $q(D)$ puts all its weight on $D_{obs}$, it equals $-\log p(D_{obs})$. There is nothing to choose there.

The second term is never negative, and it is zero exactly when $q(\theta \mid D_{obs}) = p(\theta \mid D_{obs})$. So the minimum is at

$$
q(\theta) = p(\theta\mid D_{obs}) = \frac{p(D_{obs}\mid\theta)\,p(\theta)}{p(D_{obs})}
$$

This is Bayes' rule, with no free parameter.[^williams][^caticha]

It also says how big the smallest change is:

$$
\min_q D_{KL}\big(q(\theta, D) \parallel p(\theta, D)\big) = -\log p(D_{obs})
$$

That is the surprise of the data: how improbable you thought it was. Bayes' rule moves your beliefs by exactly as much as you were surprised, and no further.

<div markdown="1" class="code">
**The coins.** You gave heads a probability of 0.5, so the surprise is $-\log 0.5 = 0.693$ nats. Among joint beliefs that are certain of heads:

| Belief about the coin | KL from the prior joint belief |
| :--- | ---: |
| Bayes, $\gamma = 1$ | 0.693 |
| $\gamma = 0.5$ | 0.715 |
| $\gamma = 2$ | 0.750 |
| The best of 200,000 beliefs drawn at random | 0.693 |

Nothing beats Bayes, and Bayes costs exactly the surprise.
</div>

So this is the sense in which Bayesian updating is optimal. It is the smallest change, measured by KL divergence, to your joint beliefs about parameters and data that makes you certain of what you observed. The other values of $\gamma$ come from the weaker constraint.

## Away from $\gamma = 1$

If $\gamma = 1$ is optimal in that sense, why would anyone use another value? In machine learning people do.

### Sharpening: $\gamma > 1$

A text-to-image model has to balance two things: what natural images look like, which is its prior, and how well an image matches the prompt, which is the likelihood. With $\gamma = 1$ the images tend to be plausible and a loose match to the prompt. Raising $\gamma$, to 7.5 say, makes the model attend much more to the prompt, at some cost in variety. This is classifier-free guidance.[^ho][^saharia]

Reading guidance as a Bayes update with $\gamma > 1$ is one way to view it. It fits the equations, and the interpretation makes sense there: the prompt is treated as stronger evidence than the model's own likelihood says it is.

### Tempering: $0 < \gamma < 1$

In the other direction, $\gamma < 1$ trusts the data less than the likelihood says to. You might want that when:

- the data comes from a noisy sensor,
- you suspect the data was chosen by someone trying to fool you,
- your likelihood is known to be wrong, or too confident.

I think this is an interesting direction, and I hold it as a conjecture: that tempering is the right response to data you distrust. Two things I can say for it.

For Gaussian noise it is exact. If a reading has noise variance $\sigma^2$, raising its likelihood to the power $\gamma$ gives the same posterior as an untempered reading with noise variance $\sigma^2 / \gamma$. Tempering by $\gamma = 0.5$ is believing the sensor is twice as noisy as it claims.

And it is studied. Updates of this form, with $\gamma$ called a learning rate, have been proposed for exactly the case where the model is wrong, along with a method for choosing the rate from the data.[^grunwald]

One thing against it. The joint derivation above suggests a different way of trusting the data less: be only partly certain of what you saw. If you are 80% sure the coin landed heads, the smallest change gives a *mixture* of the two posteriors, 80% of the one for heads and 20% of the one for tails. That is not the same as tempering.

<div markdown="1" class="code">
**The coins, trusting the flip less.**

| | Belief in each coin |
| :--- | :--- |
| 80% sure it was heads (mixture) | 0.233, 0.333, 0.433 |
| Tempering, $\gamma = 0.5$ | 0.241, 0.341, 0.418 |

Close here, and not the same.
</div>

## Questions

- Which is the right way to distrust data: a mixture or a power? Do they answer different kinds of distrust, a reading that might be a mistake against a sensor that is noisier than advertised?
- What constraint, in the joint picture, gives the power update? Is there a statement like "be certain of what you saw" that leads to $\gamma \ne 1$?
- How should $\gamma$ be chosen for data from an adversary?
- Guidance works well in practice with $\gamma$ far above 1. Is that telling us the likelihoods these models learn are too weak?
- What update rule comes out if "close" is measured by something other than KL?
- Bayes' rule can also be reached from consistency requirements on reasoning, and from [betting]({{site.baseurl}}/uncertainty-via-bets/). Do those routes say anything about $\gamma$?

The code for the coins is [here](https://github.com/act65/act65.github.io/blob/master/code/bayes-optimal/three_coins.py).

***

[^shore]: Shore, J. E., & Johnson, R. W. (1980). Axiomatic derivation of the principle of maximum entropy and the principle of minimum cross-entropy. *IEEE Transactions on Information Theory, 26*(1), 26-37.
[^bissiri]: Bissiri, P. G., Holmes, C. C., & Walker, S. G. (2016). A general framework for updating belief distributions. *Journal of the Royal Statistical Society: Series B, 78*(5), 1103-1130.
[^williams]: Williams, P. M. (1980). Bayesian conditionalisation and the principle of minimum information. *The British Journal for the Philosophy of Science, 31*(2), 131-144.
[^caticha]: Caticha, A., & Giffin, A. (2006). Updating probabilities. *AIP Conference Proceedings, 872*, 31-42. arXiv:physics/0608185.
[^ho]: Ho, J., & Salimans, T. (2022). Classifier-Free Diffusion Guidance. arXiv:2207.12598.
[^saharia]: Saharia, C., et al. (2022). Photorealistic Text-to-Image Diffusion Models with Deep Language Understanding. arXiv:2205.11487.
[^grunwald]: Grünwald, P., & van Ommen, T. (2017). Inconsistency of Bayesian Inference for Misspecified Linear Models, and a Proposal for Repairing It. *Bayesian Analysis, 12*(4), 1069-1103.
