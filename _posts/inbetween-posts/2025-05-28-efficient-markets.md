---
title: Is the Efficient Market Hypothesis true?
subtitle: What a price can and can't add up
layout: post
categories:
    - economic
description: "The efficient market hypothesis says prices reflect what traders know. There is a clean example where traders together know the answer for certain and the price never shows it."
takeaways:
  - "In a simple model of a market, prices are guaranteed to reveal the traders' pooled knowledge only when the value is a weighted threshold function of what they know (Feigenbaum, Fortnow, Pennock and Sami, 2005)."
  - "XOR is the counterexample: two traders who together know the value for certain leave the price stuck at 0.5 forever."
  - "A weighted threshold function is a perceptron, so a single market computes what a single-layer perceptron can; and even the positive result assumes perfectly precise prices and unbounded computation."
tags:
  - essay
  - formalised
  - open-question
  - aggregation
  - uncertainty
  - economics
  - probability
license: CC-BY-4.0
---

The efficient market hypothesis (EMH) says that market prices reflect all available information. [^1] I think it leaves plenty of room for a price to be badly wrong, in certain cases, and there is a result that says which cases.

## What is a market?

Take the market for copper. Its price depends on new mines, industrial demand, construction, politics in the countries that produce it, the cost of the energy to refine it.

1. **Everyone knows something.** A mining executive knows about production yields. A purchasing manager can see demand rising in their sector. Nobody knows everything.
2. **Everyone forms an estimate.** From their own piece, each trader works out what they think copper is worth.
3. **Everyone acts on it.** If the price is below your estimate you buy, and if it is above you sell.
4. **The price adds it up.** More buying than selling pushes the price up, and more selling pushes it down.

So a market is a decentralised way of combining what many people know into one number. [^2] The strongest form of the EMH says the number ends up reflecting everything the traders know between them, private information included.

The question for this post: is that always possible? Can the price always add up what the traders know?

## A toy market

Here is a model small enough to work through by hand. It is from Feigenbaum, Fortnow, Pennock and Sami. [^3]

- There are $n$ traders. Each one privately knows one bit: one yes-or-no fact.
- There is a security that pays 1 if some function of all the bits is true, and 0 otherwise. Everyone knows the function.
- Trading happens in rounds. In each round every trader bids what they currently think the security is worth.
- The price is the average bid, and it is announced to everyone.
- Traders update on the price, and bid again.

The price has converged when it stops moving. The market has worked if it stops at the true value.

## A market that works: AND

Three traders, and the security pays 1 only if all three bits are 1. Each bit is a fair coin flip. Suppose all three bits are in fact 1.

In round one, each trader sees their own 1 and thinks: it pays if the other two are also 1, which is a one in four chance. So everyone bids 0.25.

A trader holding a 0 would know the security is worthless and bid 0. So the round-one price tells everyone how many 1s there are:

| Number of 1s | Round-one price |
| :--- | ---: |
| 0 | 0 |
| 1 | 0.083 |
| 2 | 0.167 |
| 3 | 0.25 |

The price comes out at 0.25, everyone learns that nobody holds a 0, and in round two everyone bids 1. The price started wrong and finished right. The traders never told each other anything. They only read the price.

## A market that doesn't: XOR

Two traders, and the security pays 1 if their bits are different.

Whatever bit I hold, the other trader's bit is a coin flip, so I think the security is worth 0.5. So does the other trader. The price is 0.5.

Now I read the price. It is 0.5, which is what it would have been whichever bit the other trader held. I have learned nothing, and neither have they. Round two is the same as round one, and so is every round after it.

Between them, the two traders know the value for certain. The price sits at 0.5 forever.

## Which securities work?

The paper gives the whole answer. Call a function a *weighted threshold function* if you can compute it by giving each bit a weight, adding up the weights of the bits that are 1, and checking whether the total passes a bar:

$$
f(x) = 1 \iff \sum_{i=1}^n w_i x_i \ge 1
$$

AND is one of these. So is OR, and so is "at least 9,900 of these 10,000 things are true". XOR is not.

- If the security is a weighted threshold function, the price converges to the true value, whatever the traders believed beforehand, in at most $n$ rounds. Some need at least $n/2$.
- If it is not, there are prior beliefs for which the price never gets there.

## A market is a perceptron

A weighted threshold function is exactly what a single perceptron computes: a weighted sum and a cutoff. Geometrically, these are the functions where one flat plane separates the cases that pay from the cases that don't. XOR is the standard example of a function a single perceptron can't represent. [^4]

So one market, trading one security, can add up what a one-layer network can.

The paper pushes the analogy one step further. You can build a non-threshold function out of several threshold securities stacked in layers, which is a neural network made of markets. Finding the smallest stack that does the job is NP-hard.

## What the model assumes

The good news for markets (threshold securities always converge) leans on some strong assumptions, which the authors list themselves:

- The price is known with unlimited precision, and nothing moves it except these traders.
- Traders bid what they honestly believe each round, and don't try to mislead each other.
- Everyone starts from the same prior beliefs.
- Traders can do any amount of computation between rounds.

Here is a case where the first one matters. Take 10,000 traders, and a security that pays only if all 10,000 bits are 1, where each bit is 1 with probability 0.9. This is AND, so in the model it converges. But the round-one bid of a trader holding a 1 is $0.9^{9999}$, about $10^{-458}$. To learn anything from the price, traders have to tell that number apart from one slightly smaller. I don't think any real market does that.

## Questions

- How precise does a price need to be? With noise, or a minimum tick size, which threshold securities still converge?
- How common is XOR-like value in real assets? A company that is worth a lot if exactly one of two rival technologies wins looks like one.
- The negative result is a worst case: there *exist* prior beliefs for which the price fails. How often does it fail for typical ones?
- What happens when traders bid strategically, and not honestly?
- What happens when traders can't do the computation between rounds? I'd guess this is where most real failures live.
- "If something were more accurate than the market, it would trade, and so become part of the market." Does that rescue the EMH? In the XOR case nobody is more accurate. The answer only exists if the traders pool what they know, and the price doesn't make them.
- If stacking securities is like adding layers, could we design markets the way we design networks? What would training one mean?
- All of this is about private information spread across traders. Is there a similar limit for public information that is just too expensive to compute with?

***

[^1]: Fama, E. F. (1970). Efficient Capital Markets: A Review of Theory and Empirical Work. *The Journal of Finance, 25*(2), 383-417.
[^2]: Hayek, F. A. (1945). The Use of Knowledge in Society. *The American Economic Review, 35*(4), 519-530.
[^3]: Feigenbaum, J., Fortnow, L., Pennock, D. M., & Sami, R. (2005). Computation in a distributed information market. *Theoretical Computer Science, 343*(1-2), 114-132.
[^4]: Minsky, M., & Papert, S. (1969). *Perceptrons*. MIT Press.
