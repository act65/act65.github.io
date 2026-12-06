---
cite: true
layout: post
title: "Why discount the future?"
subtitle: A Bayesian argument for discounting via uncertainty
categories:
    - research
description: "One way to derive the discount factor: a future reward is worth less because the agent may be wrong about the world between here and there. The discount can be read off the agent's posterior."
takeaways:
  - "A discount can be derived as the posterior probability that the agent's plan to reach a reward actually works."
  - "If each step of a plan is right with probability q, the discount factor is q: the less the agent knows, the more it discounts, and exploring raises it."
  - "If the agent doesn't know how reliable its model is, the discount becomes hyperbolic, and the agent grows more patient with every step that goes as predicted."
tags:
  - research
  - formalised
  - open-question
  - uncertainty
  - reinforcement-learning
  - probability
license: CC-BY-4.0
---

The discount factor $\gamma$ is one of the first things you meet in reinforcement learning. A reward $t$ steps away is multiplied by $\gamma^t$, so the future counts for less.

Two reasons are usually given. It keeps infinite sums finite. And the agent might die, with $\gamma$ the chance it survives each step.

Here is another way of deriving it. I don't claim it is *the* way. The agent doesn't have to die for a future reward to be lost. It only has to be wrong about the world. The corridor it was counting on turns out to be a wall, and the **reward opportunity** is gone.

<div markdown="1" class="code">
**The running example.** An agent is in a maze it has only partly explored. It knows of two rewards.

- A small one, worth 10, two corridors away. It has walked that route before.
- A large one, worth 36, twenty corridors away, along a route it believes is there.

Which should it go for?
</div>

![A partly explored maze. The agent is at the bottom left. A reward of 10 is two corridors away along a walked route. A reward of 36 is twenty corridors away; the last five corridors of that route are unexplored.]({{ site.baseurl }}/assets/discounting-via-uncertainty/maze.svg)

*The maze after the agent has walked the first 15 corridors of the long route. The grey part is what it believes is there.*

## The discount is the chance the plan works

A Bayesian agent doesn't know which maze it is in. It keeps a posterior $p(M \mid \mathcal{D})$ over the mazes consistent with the data $\mathcal{D}$ it has seen.

It makes a plan to reach a reward $R$. In some of those mazes the plan works. In others it hits a wall. So the reward is worth

$$
D \cdot R, \qquad D = \sum_{M} p(M \mid \mathcal{D})\;\mathbb{1}[\text{the plan works in } M]
$$

$D$ is the discount. It is the posterior probability that the plan works.

This can be read straight off the posterior. Thompson sampling already draws mazes from it. Draw many, and $D$ is the fraction in which the plan reaches the reward.

## Why it grows with distance

A plan of $t$ steps relies on $t$ predictions, one per step. Write $\gamma(s, a)$ for the posterior probability that taking action $a$ in state $s$ leads where the plan expects, given that the plan has worked so far. Then

$$
D = \gamma(s_0, a_0)\;\gamma(s_1, a_1)\cdots\gamma(s_{t-1}, a_{t-1})
$$

Each $\gamma(s,a)$ is at most 1, so a longer plan is worth less. There are more places to be wrong.

The simplest case: every corridor the agent has walked is known, with $\gamma = 1$, and every corridor it hasn't is open with probability $q$. A plan that crosses $t$ unexplored corridors has

$$
D(t) = q^t
$$

This is ordinary exponential discounting, with $\gamma = q$. The discount factor is how far the agent can trust its map for one step.

<div markdown="1" class="code">
**The maze.** Take $q = 0.9$. The near reward is along a known route, so it is worth the full 10. The far reward depends on how much of its route is unexplored.

| The agent has explored | Unexplored corridors | Chance the plan works | The far reward is worth |
| :--- | ---: | ---: | ---: |
| None of the route | 20 | 0.12 | 4.4 |
| The first 15 corridors | 5 | 0.59 | **21** |
| All of it | 0 | 1 | **36** |

New to the maze, the agent should take the near reward. Once it knows most of the route, it should go for the far one.
</div>

So when the agent knows little, it discounts heavily. As it explores, the discount relaxes. And where it knows the maze completely there is no discount at all, which is as it should be. If you are certain about the future, why would you discount it?

There is a result that points the same way. When a model has been learned from limited data, planning with a *shorter* horizon than the true one gives better behaviour, and the best horizon grows as the data does. [^1]

## Not knowing how good the map is

So far the agent knew $q$. Suppose it doesn't. It has a prior over $q$ and averages:

$$
D(t) = \mathbb{E}\left[q^t\right]
$$

With a uniform prior on $q$ this is

$$
D(t) = \frac{1}{1 + t}
$$

That is hyperbolic discounting. A prior that leans towards a good map gives $1/(1 + t/a)$ with a larger $a$. The same result is known for an unknown hazard rate, where it is offered as an explanation of why people and animals discount hyperbolically. [^2]

Something else happens here. Each corridor that turns out to be open is evidence that the map is good. Starting from the uniform prior, after $n$ open corridors the chance that the next one is open is

$$
\frac{n+1}{n+2}
$$

That is 0.5 at the start, 0.86 after five and 0.95 after twenty. The agent gets more patient as its plan keeps working. One wall, and it gets less patient again.

## Other shapes

| What the agent believes | $D(t)$ | Known as |
| :--- | :--- | :--- |
| Each unexplored step works with a known probability $q$ | $q^t$ | Exponential |
| The same, with $q$ unknown, uniform prior | $1/(1+t)$ | Hyperbolic |
| The same, with $q$ unknown, a Beta prior | falls like a power of $t$ | Power law |
| Small errors grow with every step (chaos) | 1 up to a horizon, then 0 | Finite horizon |

The last row is the weather. A small error in what you know now grows until the forecast is useless, at about two weeks. Knowing the present more precisely pushes the horizon out only slowly.

## What I take from it

If we are being Bayesian, I think the discount should come from the model's uncertainty. In times of high uncertainty about the world, the agent should discount the future heavily. In times of low uncertainty, it can look further ahead.

A single fixed $\gamma$ says the agent trusts its map equally everywhere, and always will.

## Questions

- A discount that depends on where you are and what you know breaks the usual Bellman equation, which needs the same $\gamma$ at every step. What replaces it? Hyperbolic discounting is an average of exponentials, so one approach is to learn a value function for each of several $\gamma$ and combine them. [^3]
- $\sum_t 1/(1+t)$ diverges. So the convenience reason for discounting comes back: when the agent doesn't know $q$, an endless stream of reward has infinite value.
- Does this make an agent explore? The far reward becomes worth more once the route is known, so there is value in walking it.
- If the reward is lost because the world changes, and not because the agent was wrong, is that the same arithmetic?

***

[^1]: Jiang, N., Kulesza, A., Singh, S., & Lewis, R. (2015). The Dependence of Effective Planning Horizon on Model Accuracy. *Proceedings of AAMAS 2015*, 1181-1189.
[^2]: Sozou, P. D. (1998). On hyperbolic discounting and uncertain hazard rates. *Proceedings of the Royal Society B, 265*(1409), 2015-2020.
[^3]: Fedus, W., et al. (2019). [Hyperbolic Discounting and Learning over Multiple Horizons](https://arxiv.org/abs/1902.06865).
