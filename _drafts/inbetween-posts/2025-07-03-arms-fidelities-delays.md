---
layout: post
title: Committed to Fidelity
subtitle: A small model of what to test, and in what order, in drug discovery
categories: research
description: "A drug company can test a candidate with a cheap simulation, an animal study or a human trial. Better tests cost more and take longer. A small model of what to test, in what order, and when to stop."
takeaways:
  - "A test can be described by three numbers: what it costs, how long it commits you for, and how noisy its answer is."
  - "In a worked example, sending every candidate straight to a human trial loses money, and a funnel of cheap tests first makes money, while dropping about 70% of the candidates that were actually good."
  - "Time is a cost of its own: the same funnel is worth six times more with a 3-year trial than with a 10-year one."
tags:
  - research
  - formalised
  - open-question
  - uncertainty
  - measurement
  - reinforcement-learning
  - probability
---

<!-- Unpublished 2026-12-02. This is the December 2026 redraft, built on code/drug-pipeline/pipeline.py; the version published in 2025 is in git history. -->

A pharmaceutical company has a candidate drug and wants to know if it works. It has several ways to find out.

- A **computer simulation** is cheap and fast, and not very accurate.
- An **animal study** costs more, takes longer, and is more accurate.
- A **human trial** is very expensive, takes years, and gives the best answer there is.

What should it run, in what order, and when should it stop? I want an abstract way of thinking about that choice. This post is a first attempt, with a small model and some worked numbers.

## The model

A candidate has a true value $\mu$: what it would earn if it were launched today. Nobody knows $\mu$. The company starts with a prior, $\mu \sim \mathcal{N}(m_0, s_0^2)$.

A **test** is a noisy look at $\mu$. It returns $\mu$ plus noise, and it is described by three numbers:

- its **cost** $c$,
- its **commitment** $l$, how long it takes,
- its **noise** $v$, the standard deviation of its error. Low noise is high fidelity.

In drug discovery the three go together. The better the test, the more it costs and the longer you are committed to it.

Time matters because a patent runs out. If the patent lasts $T$ years, a drug launched after $t$ years of testing earns

$$
\mu\left(1 - \frac{t}{T}\right)
$$

After each test the company updates its belief about $\mu$ and chooses: run another test, drop the candidate, or launch.

<div markdown="1" class="code">
**The numbers.** Money is in millions and time in years. They are made up, though I tried to keep the proportions sensible.

The prior is $m_0 = -500$ and $s_0 = 1000$: most candidates would lose money, and about 31% are worth launching. The patent lasts 20 years.

| Test | Cost | Years | Noise |
| :--- | ---: | ---: | ---: |
| Simulation | 0.1 | 0.1 | 2000 |
| Animal study | 5 | 1 | 1000 |
| Human trial | 300 | 6 | 150 |

With no testing the company would not launch, and earns 0. If it knew $\mu$ exactly, for free and at once, it would launch the good 31% and earn 198 per candidate on average. That is the most any amount of testing can be worth.
</div>

## Scenario 1: one test, then decide

Suppose the company may run one test and then launch or drop.

Before the test, it can already work out how much its estimate is likely to move. A test with noise $v$ moves the estimate by a random amount with standard deviation

$$
\tilde{s} = \frac{s_0^2}{\sqrt{s_0^2 + v^2}}
$$

After the test it launches if its new estimate is positive. So the test is worth

$$
\left(1 - \frac{l}{T}\right)\,\mathbb{E}\left[\max(0, X)\right] - c, \qquad X \sim \mathcal{N}(m_0, \tilde{s}^2)
$$

<div markdown="1" class="code">

| Test | Information alone | Less its cost | Less cost and delay |
| :--- | ---: | ---: | ---: |
| Simulation | 30 | 30 | 29 |
| Animal study | 100 | 95 | **90** |
| Human trial | 194 | -106 | -164 |

</div>

The human trial tells you almost everything (194 of a possible 198). It is still the worst choice, because it costs more than the information is worth. The delay alone takes another 58: six years is 30% of the patent.

## Scenario 2: the regulator

In practice a drug can't be launched without a human trial. So the earlier tests have a different job. They decide which candidates are worth a trial.

The simplest policy is to trial every candidate.

<div markdown="1" class="code">
**Trial everything.** Each candidate costs 300 and six years. On average the company loses **164** per candidate.
</div>

## Scenario 3: the funnel

Now run cheap tests first, and only continue with candidates that look good enough. Each stage has a bar. I searched over the bars to find the best ones.

<div markdown="1" class="code">

| Pipeline | Profit per candidate | Spent per candidate | Launched |
| :--- | ---: | ---: | ---: |
| Trial everything | -164 | 300 | 31% |
| Simulation, then trial | 6 | 18 | 4% |
| Animal study, then trial | 17 | 35 | 8% |
| Simulation, animal study, then trial | **21** | 35 | 9% |

In the last pipeline, of every 100 candidates, 59 pass the simulation, about 10 go on to a human trial and 9 are launched.
</div>

The funnel turns a loss into a profit. The cheap, noisy tests are worth having even though none of them could justify a launch on its own.

It also throws a lot away. In that last pipeline only 29% of the candidates that were actually good get launched. The other 71% were dropped at an early stage, because a human trial is too expensive to spend on a maybe.

## Scenario 4: the clock

How much does the length of the trial matter? Keep its cost and accuracy the same and change only how long it takes.

<div markdown="1" class="code">

| Human trial takes | Best pipeline earns | Launched |
| :--- | ---: | ---: |
| 3 years | 37 | 13% |
| 6 years | 21 | 9% |
| 10 years | 6 | 6% |

</div>

A slower trial doesn't only delay the money. It raises the bar at every earlier stage, so fewer candidates get through at all. This is what I mean by commitment: the cost of a test is partly the time you are locked into it.

## Where this sits

The setting where you choose which option to test and how accurately is the multi-fidelity bandit. [^1] There is related work on paying for a look before you choose, [^2] on finding the best option when tests come at several fidelities, [^3] and on finding the best option when results arrive late. [^4]

What I am adding is small: treating how long a test takes as part of the choice, alongside what it costs and how accurate it is, and letting the clock do the work of an opportunity cost.

## What this leaves out

- **More than one candidate.** A real company has many, and limited capacity for trials. Then the question is which candidate to test next, and that is the bandit problem proper. I have not worked it through.
- **Bias.** An animal study isn't only a noisy human trial. It can be wrong in a consistent direction. Noise can be averaged away and bias can't.
- **Real numbers.** Mine are invented.

## Questions

- The funnel drops most of the good candidates. Is that a failure, or the right answer to an expensive trial? Who would pay to rescue them?
- What is the best use of a cheaper or faster trial: more candidates, or lower bars?
- Is "what you would have earned in the time" the right way to price being committed? Or should it be what else the lab could have tested?
- How should the bars be set when the candidates are related, so that one result tells you about the others?
- Does the same model describe other staged decisions, like testing a product idea with a landing page before building it?

The code for the numbers is [here](https://github.com/act65/act65.github.io/blob/master/code/drug-pipeline/pipeline.py).

***

[^1]: Kandasamy, K., Dasarathy, G., Oliva, J. B., & Schneider, J. (2016). The Multi-fidelity Multi-armed Bandit. *Advances in Neural Information Processing Systems 29*.
[^2]: Elumar, E. C., Tekin, C., & Yağan, O. (2025). Multi-Armed Bandits With Costly Probes. *IEEE Transactions on Information Theory, 71*(1), 618-643.
[^3]: Poiani, R., Degenne, R., Kaufmann, E., Metelli, A. M., & Restelli, M. (2024). [Optimal Multi-Fidelity Best-Arm Identification](https://arxiv.org/abs/2406.03033). *NeurIPS 2024*.
[^4]: Grover, A., et al. (2018). [Best arm identification in multi-armed bandits with delayed feedback](https://proceedings.mlr.press/v84/grover18b.html). *AISTATS 2018*.
