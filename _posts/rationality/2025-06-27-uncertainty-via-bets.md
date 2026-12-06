---
title: The Price of Belief
subtitle: Probability as bets, with no frequencies and no beliefs
layout: post
categories:
    - play
description: "Probability is usually explained as a long-run frequency or as a degree of belief. There is another option: a probability is a price. The rules of probability are then the rules for prices that can't be exploited."
takeaways:
  - "A probability can be read as the price of a bet that pays 1 if the event happens."
  - "If an agent's prices can't be combined into a guaranteed loss, they must lie between 0 and 1, give 1 to a certain event, add up over exclusive events, and satisfy the product rule for conditional bets."
  - "This makes prices consistent with each other. It says nothing about whether they are right."
tags:
  - tutorial
  - formalised
  - open-question
  - uncertainty
  - probability
  - philosophy
license: CC-BY-4.0
---

Probability is usually explained in one of two ways.

1. **Frequentist.** A probability is a fact about the world: how often a coin lands heads in the long run.
2. **Bayesian.** A probability is a fact about a mind: how strongly someone believes something.

There is another option. A probability is a **price**.

The idea is old. It goes back to Ramsey and de Finetti, and it is usually filed under the Bayesian view as its foundation. [^1] I think it is worth looking at on its own, because it doesn't need frequencies and it doesn't need anyone's state of mind. It only needs bets, and one rule: don't set prices that let someone take your money for certain.

## The setup

For any event $E$ there is a share that pays 1 if $E$ happens and 0 if it doesn't.

An agent posts a price $p(E)$ for the share, and will **buy or sell** any number of them at that price.

A **Dutch book** is a set of trades with the agent that loses the agent money whatever happens. The agent's prices are **coherent** if no Dutch book can be made against them.

That is the whole setup. The rules of probability are what coherence forces.

<div markdown="1" class="code">
**The running example.** There is a football match tomorrow. The home team will win, draw or lose. It may also rain.

Alice posts prices on all of this, and will buy or sell at them. You are the bookie. Each time her prices break a rule, you take her money.
</div>

## Rule 1: prices are between 0 and 1

Suppose $p(E) = 1.1$. Sell the agent a share. They paid 1.1 and the most they can get back is 1, so they lose at least 0.1.

Suppose $p(E) = -0.1$. Buy a share from the agent. They pay you 0.1 to take it, and may owe you 1 later as well. They lose at least 0.1.

So

$$
0 \le p(E) \le 1
$$

<div markdown="1" class="code">
**Alice** is a fan, and prices a home win at 1.1. You sell her a share. If the home team wins she gets 1 back and is down 0.1. If it doesn't she is down 1.1.
</div>

## Rule 2: a certain event has price 1

Let $E$ be something that must happen. The share is worth exactly 1.

If $p(E) = 0.95$, buy it from the agent. You pay 0.95 and collect 1. They lose 0.05 for certain. A price above 1 is ruled out already. So

$$
p(\text{certain}) = 1
$$

<div markdown="1" class="code">
**Alice** prices "the match ends in a win, a draw or a loss" at 0.95. You buy the share from her for 0.95. Tomorrow she pays you 1, whatever the score.
</div>

## Rule 3: exclusive events add

Let $A$ and $B$ be events that can't both happen. Compare two portfolios.

| | Costs | A happens | B happens | Neither |
| :--- | :--- | :--- | :--- | :--- |
| One share of "A or B" | $p(A \text{ or } B)$ | 1 | 1 | 0 |
| One share of A and one of B | $p(A) + p(B)$ | 1 | 1 | 0 |

They pay the same in every case. If the agent prices them differently, buy the cheap one from the agent and sell them the dear one. The payouts cancel and you keep the difference. So

$$
p(A \text{ or } B) = p(A) + p(B)
$$

<div markdown="1" class="code">
**Alice** prices a win at 0.5, a draw at 0.3, and "a win or a draw" at 0.7.

You buy "a win or a draw" from her for 0.7. You sell her a win share and a draw share for 0.8. You are 0.1 up.

| Result | She owes you | You owe her | Alice, overall |
| :--- | :--- | :--- | :--- |
| Win | 1 | 1 | -0.1 |
| Draw | 1 | 1 | -0.1 |
| Loss | 0 | 0 | -0.1 |

Her prices would have been coherent with "a win or a draw" at 0.8.
</div>

One consequence, used below. $B$ and "not $B$" are exclusive, and one of them is certain, so $p(B) + p(\text{not } B) = 1$.

## Rule 4: conditional bets multiply

Now a new kind of share: "$A$ given $B$". It pays 1 if $A$ and $B$ both happen. If $B$ doesn't happen, the bet is called off and the price is refunded. Call its price $p(A \mid B)$, and write $q$ for it.

Compare two portfolios again.

| | Costs | A and B | B but not A | Not B |
| :--- | :--- | :--- | :--- | :--- |
| One share of "A given B" | $q$ | 1 | 0 | $q$ (the refund) |
| One share of "A and B", and $q$ shares of "not B" | $p(A \text{ and } B) + q\,p(\text{not } B)$ | 1 | 0 | $q$ |

The same payouts, so the same cost:

$$
q = p(A \text{ and } B) + q\,\bigl(1 - p(B)\bigr)
$$

which rearranges to

$$
p(A \text{ and } B) = p(A \mid B)\,p(B)
$$

That is the product rule.

<div markdown="1" class="code">
**Alice** thinks the home team plays well in the wet. She prices rain at 0.4, "a win and rain" at 0.1, and "a win, given rain" at 0.5.

You sell her one "win, given rain" share for 0.5. You buy from her one "win and rain" share for 0.1, and half a share of "no rain" for 0.3 (its price is 0.6, by rule 3). You are 0.1 up.

| Tomorrow | She owes you | You owe her | Alice, overall |
| :--- | :--- | :--- | :--- |
| Rain, and a win | 1 | 1 | -0.1 |
| Rain, and no win | 0 | 0 | -0.1 |
| No rain | 0.5 | 0.5 (the refund) | -0.1 |

Her prices would have been coherent with "a win, given rain" at $0.1 / 0.4 = 0.25$.
</div>

Write the product rule the other way round as well, $p(A \text{ and } B) = p(B \mid A)\,p(A)$, set the two equal, and you have Bayes' rule:

$$
p(A \mid B) = \frac{p(B \mid A)\,p(A)}{p(B)}
$$

## What this gives

Four rules, from bets and nothing else. Prices that break any of them can be turned into a guaranteed loss. So the rules of probability are the rules for prices that can't be exploited.

This makes an agent's prices consistent with each other. It doesn't make them right. Alice could price a home win at 0.01 against a team that has not lost all season, and as long as her other prices fit around it, nobody can make a Dutch book against her.

## Questions

- What pushes coherent prices towards being right?
- If a coin lands heads half the time in the long run, why should my price for heads be 0.5? Coherence alone doesn't say. What connects a price to a frequency?
- Rule 4 is about bets made now. Does anything force me to move my price for $A$ to $p(A \mid B)$ after I learn $B$?
- What about events that are never settled, so no share ever pays out?
- Rule 3 covers two events, and so any finite number. Does anything force it for infinitely many?
- If a probability is a price, is a market price a probability?

***

[^1]: Ramsey, F. P. (1926). Truth and Probability. De Finetti, B. (1937). La prévision: ses lois logiques, ses sources subjectives. *Annales de l'Institut Henri Poincaré, 7*, 1-68.
