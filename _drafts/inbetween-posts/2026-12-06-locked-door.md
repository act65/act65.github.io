---
title: How often should you try a locked door?
subtitle: Paying for unknown unknowns
layout: post
tags:
  - open-question
  - uncertainty
  - reinforcement-learning
  - probability
---

<!--
STUB. An outline and notes, not a draft. Nothing below has been run or checked unless it says so.
Follows on from the Bayesian Bellman equation post (_posts/tutorials/2025-07-29-bbb-ids.md),
section "When the beliefs are wrong". Code for that post: code/bayes-bellman/maze.py (door, wrong_model).
-->

## The question

A player can be wrong about what kind of world it is in. There are two ways to guard against that, and both cost something.

- **Believe in a simple world, and explore anyway.** Try things your beliefs say are not worth trying. You pay a little every time, for ever.
- **Believe in a richer world.** Allow that settled things may change. Then going back to check is the best action, with no randomness needed. But you keep checking things that never change.

Never guarding at all costs nothing, until the day it costs a great deal.

How much should you spend on this? Is there a principled amount?

## Where this came from

The door maze in the Bayesian Bellman post. The short way is 3 steps through a door, the long way is 9. The player believes the door opens with one fixed, unknown probability.

Checked, from that post:

- The door is jammed for 20 trips, then repaired and opens 90% of the time.
- The best player for its beliefs fails five times, gives up, and walks 9 steps a trip for ever.
- The same player with one random try in ten finds the repair and settles at 3.8 steps a trip.
- In the world the player believes in, the random tries cost under a tenth of one percent of reward.

## The experiment to run

Same maze. Three players, each solved exactly where possible.

1. **Simple.** One fixed probability. Already built.
2. **Simple plus random tries.** Already built. The rate of random tries is a dial.
3. **Rich.** Believes the door's probability is redrawn with some small chance on each trip. That chance is a dial too. To do: write down the belief (it is no longer two counts) and solve it.

Worlds: the door never changes; the door is repaired once; the door changes at a steady rate.

What to plot:

- Loss against the best possible player, for each player in each world.
- For the rich player: loss as the true rate of change moves away from the rate it assumed. Both directions. This is the cost of a model that is too general, and of one that is not general enough, in the same units.
- For random tries: the same curve against the rate of trying.

## Things I want to find out

- Are random tries just a cheap stand-in for the rich belief? Or do they cover something no belief can?
- Is there a rate of random tries that matches a given rich belief, so the two are the same thing in different words?
- The rich player has to assume a rate of change. What if that is wrong too? Does this ever stop?
- Does the answer depend mostly on the stakes (9 steps against 3) or mostly on how often the world changes?
- People retry things. Friends they fell out with, foods they disliked as children. Is the rate at which people do it anywhere near what this would recommend?

## Names to check

None of these is verified yet.

- **Cromwell's rule.** Never give anything a probability of exactly zero, because no evidence can bring it back. I think the name is Dennis Lindley's. The door player broke it: "the door might change" had probability zero.
- **Model misspecification.** The true world is not among the ones considered.
- **M-closed and M-open.** Whether the truth is in your set of models or not.
- **Unknown unknowns.** The phrase a reader will know.

## Possible title lines

- How often should you try a locked door?
- Think it possible you may be mistaken
