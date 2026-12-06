---
layout: post
title: Luck vs skill in poker and life
subtitle: Why does poker have many rounds?
permalink: /poker-eval/
categories:
  - "philosophy"
description: "Imagine the World Series of Poker had one round. In a small version of poker, a better player wins no more hands than a worse one, and needs hundreds or thousands of deals to be reliably ahead. Life is one deal."
takeaways:
  - "In Kuhn poker a better player wins no more deals than a worse one. They win more chips, and against a beginner they need about 390 deals to be ahead 99 times in 100."
  - "Halving the gap in skill quadruples the deals needed: 390, then 1,635, then 6,678."
  - "Life is one-round poker, so behind Rawls' veil we would choose systems that share out luck: more rounds, shared stakes and insurance."
tags:
  - essay
  - formalised
  - luck
  - measurement
  - probability
  - ethics
revisions:
  - "2025-02-02"
  - "2025-03-11"
license: CC-BY-4.0
---

Imagine that the [World Series of Poker](https://www.wsop.com/), with a first prize of around ten million dollars, only had 1 round.
Here we are playing Texas Hold'em, with 8 players.

You have paid the ten thousand dollar entry. You've scraped and saved for this moment. You are confident in your ability to read the other players, to bluff, to know when to fold, when to raise.

Here comes your hand; you are dealt 2 clubs and 7 spades (the worst hand possible).

![]({{ site.baseurl }}/assets/poker-eval/2_of_clubs.png){:width="100px"}
![]({{ site.baseurl }}/assets/poker-eval/7_of_spades.png){:width="100px"}

And the flop is 3 clubs, J hearts, 10 clubs. The turn and river are; J spades, 9 hearts.

![]({{ site.baseurl }}/assets/poker-eval/3_of_clubs.png){:width="100px"}
![]({{ site.baseurl }}/assets/poker-eval/jack_of_hearts.png){:width="100px"}
![]({{ site.baseurl }}/assets/poker-eval/10_of_clubs.png){:width="100px"}
![]({{ site.baseurl }}/assets/poker-eval/jack_of_spades.png){:width="100px"}
![]({{ site.baseurl }}/assets/poker-eval/9_of_hearts.png){:width="100px"}

SHIT.

You lose the hand and are out of the tournament (remember, it's only 1 round).

The winner, who had the Queen of clubs and the 10 of hearts, takes home the ten million.

__The end.__

***

Many would consider this, 1-round poker, to be an unfair game. It is based, __too much__, on chance.
Whoever was dealt a good hand has a BIG advantage.

Instead, poker is played over many rounds. _But how many rounds should be played?_

The answer depends on the chance we are willing to take that the best player does not win.

## A small poker

To work this out we need a version of poker small enough to calculate exactly. Kuhn poker is the simplest one that keeps the interesting parts of the real game: you don't know the other player's card, and you can bluff.

- Cards: J, Q, K (ranked low to high)
- Players: 2
- Each puts in 1 chip, and each is dealt 1 card. The third card is not used.
- Player 1 acts first: check, or bet 1.
    - If player 1 checks, player 2 can check (showdown), or bet 1. Then player 1 can fold or call.
    - If player 1 bets, player 2 can fold or call.
- At a showdown the higher card takes the pot. If someone folds, the other player takes it.

So a deal ends with one player up 1 chip, or up 2 if a bet was called.

![]({{ site.baseurl }}/assets/poker-eval/Kuhn_poker_tree.svg){:width="200%"}
By Petr Kadlec - Own work, CC BY-SA 4.0, https://commons.wikimedia.org/w/index.php?curid=48757606

## What a strategy is

A player has four decisions to make, and each depends on the card they hold:

- as player 1, whether to open with a bet;
- as player 1, whether to call if they checked and were bet at;
- as player 2, whether to bet after a check;
- as player 2, whether to call a bet.

A strategy is a probability for each. Betting with a jack, the worst card, is a bluff.

```python
# One probability per card: J, Q, K
GOOD = dict(
    open_bet  = [1/3, 0,   1],   # bluff a third of the time with a jack
    call_late = [0,   2/3, 1],
    bet_after = [1/3, 0,   1],
    call_bet  = [0,   1/3, 1],   # never call with a jack, always with a king
)
```

This one is an *equilibrium* strategy: no other strategy can beat it on average. It is the good player.

<div class="code" markdown="1">

Note. A strategy here is fixed and mixed.

- Fixed: it does not change during the game or between deals.
- Mixed: it is a probability over the possible actions.

This is a simplification. A real player adapts to their opponent.

</div>

The weaker players make mistakes. For some share of their decisions they flip a coin. A beginner flips a coin every time, which means folding kings and calling with jacks half the time.

## Working it out

Given two strategies, we can list every way a deal can go, with its probability and what the first player wins.

```python
def deal_outcomes(first, second):
    """Every way one deal can go: (probability, chips won by the first player)."""
    out = []
    for c1, c2 in permutations([J, Q, K], 2):          # 6 ways to deal the cards
        deal = 1 / 6
        higher = 1 if c1 > c2 else -1
        b = first["open_bet"][c1]
        # first player bets: second folds, or calls
        out.append((deal * b * (1 - second["call_bet"][c2]), +1))
        out.append((deal * b * second["call_bet"][c2], 2 * higher))
        # first player checks: second checks, or bets and first folds or calls
        ba = second["bet_after"][c2]
        out.append((deal * (1 - b) * (1 - ba), higher))
        out.append((deal * (1 - b) * ba * (1 - first["call_late"][c1]), -1))
        out.append((deal * (1 - b) * ba * first["call_late"][c1], 2 * higher))
    return out
```

Who goes first matters, so the seats are decided by a coin flip each deal. A check on the code: with two good players, the first player loses 1/18 of a chip per deal on average, which is the known value of the game.

| The opponent | Deals the good player wins | Chips won per deal | Deals to be ahead 99 times in 100 |
| :--- | ---: | ---: | ---: |
| Flips a coin for every decision | 50.0% | 0.167 | 390 |
| Flips a coin half the time | 49.9% | 0.080 | 1,635 |
| Flips a coin a quarter of the time | 49.9% | 0.039 | 6,678 |
| Is also a good player | 50.0% | 0 | never |

Two things stand out.

**The good player doesn't win more deals.** Against a complete beginner they win half. What they win is more chips: they fold their bad cards cheaply and get paid on their good ones. After one deal the good player is ahead exactly half the time. That is 1-round poker.

**Skill takes a long time to show, and longer the closer the players are.** The winnings from one deal have an average $\mu$ and a spread $\sigma$. After $n$ deals the average total is $n\mu$ and the spread is $\sigma\sqrt{n}$. For the good player to be ahead 99 times in 100, the average has to be about 2.33 spreads above zero:

$$
n \approx \left(\frac{2.33\,\sigma}{\mu}\right)^2
$$

Against the beginner $\mu = 0.167$ and $\sigma = 1.40$, which gives about 380, close to the exact 390. Halve the gap in skill and $\mu$ halves, so the number of deals needed goes up four times.

![]({{ site.baseurl }}/assets/poker-eval/poker-n-rounds.png){:width="100%"}

***

Philosophical aside:

> How should we deal with the inherent randomness of life?

Life is like poker with only 1 round. You get dealt a hand;

- your genes. Huntington's disease comes from a single gene. If one of your parents has it, a coin flip decides whether you do.
- when you were born. Before 1955 there was no polio vaccine.
- your parents,
- your socio-economic status,
- a crazy investor,
- cancer.

If it's a bad hand, tough luck. You lose.

__The end.__

There are two attitudes we can take to this.

1. Acceptance: that's the hand you are dealt. Do your best.
2. Mitigation: try to reduce the effects of luck.

Acceptance dominates self-help. "You make your own luck." "Life is unfair, but if you work hard you can overcome it." "Hard work beats talent." These imply that outcomes are earned, and ignore how a single bad flop, like poverty or illness, can derail even the most skilled player.

Mitigation is less popular and more realistic. It asks: how can we reduce the stakes of bad luck? It accepts that no amount of skill overcomes certain starting conditions.

***

Earlier we asked how many rounds poker should have. The deeper question is who gets to decide.

John Rawls suggested deciding from behind a veil of ignorance. Imagine designing the rules of poker, or of a society, without knowing what hand you will be dealt. You might be the pro with a good run of cards, or the novice holding 2-7 off-suit. You might inherit wealth, or be born sick.

Behind the veil, nobody would agree to stake everything they have on one round of Texas Hold'em. A single bad deal could ruin them. They would ask for:

- more rounds, so that skill has time to show,
- shared stakes,
- insurance against ruin.

These are progressive taxation, public education and healthcare. I have little doubt about this argument. We should build the systems we would accept if we might be the unluckiest player at the table.

***

Many rounds take the luck out of poker. Life can't be played many times. So what would a fair game of 1-round poker look like?

Here is one to imagine. In ordinary poker, luck is kept: if you are dealt a royal flush, all of its power is yours. Suppose that after the river every player had to put one card into a shared community deck, and anyone dealt a historically bad hand, like 2-7 off-suit, could draw from it.

- Progressive taxation is the discard. Those with good hands put more into the shared deck.
- Unemployment benefits, public schools and food stamps are the redraws.
- Anti-monopoly laws stop any one player holding all the kings.

I'm not sure this would be a fun game of poker, but it would be a fairer one.

The code for the poker is [here](https://github.com/act65/act65.github.io/blob/master/code/poker/kuhn.py).
