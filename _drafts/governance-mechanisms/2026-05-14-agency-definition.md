---
title: Collective agency
subtitle: A score for societies. How well can everyone achieve their goals?
layout: post
categories:
    - economic
permalink: /governance-mechanisms/agency/
description: "A score for societies: how well can everyone achieve their goals, whatever those are? Defined carefully, derived from a list of requirements, and tested on six small worlds."
takeaways:
  - "Options are what the rules let you do. Agency is your chance of getting what you want. A law can remove options from everyone and raise everyone's agency."
  - "Collective agency K(M): over the joint goals a society might hold, the product of everyone's chances of achieving theirs under the rules M."
  - "Of the total, the minimum and the product, only the product meets five requirements: more is better, no free trades, nobody shut out, hard goals don't count against you, bystanders don't matter."
tags:
  - research
  - formalised
  - rights
  - aggregation
  - uncertainty
  - mechanism-design
  - philosophy
license: CC-BY-4.0
---

What makes one set of rules for a society better than another?

I would like an answer that doesn't depend on what people *ought* to want. [The front door of this series](/governance-mechanisms/) says why: many have written down what a society should aim at, and each answer suited its authors. So I want a score that only asks how able people are to get what they are after, whatever that is. I will call it **collective agency**.

This post defines it, says what a good definition should satisfy, and checks which candidates do.

One assumption throughout. I take people's goals as known. Finding out what people really want is a hard problem of its own, and I set it aside here.

## The words

These words get used loosely, so here is what each one means in this post. A small example runs alongside.

<div markdown="1" class="code">
**Two farmers.** Each wants enough food to last the winter. Each can farm their own land, or raid the other's.
</div>

**People.** There are $n$ of them, numbered $i = 1, \dots, n$. Here $n = 2$.

**Outcome.** How things turn out, written $\omega$. For the farmers: who has enough food at the end.

**Action.** Something a person can do. The farmers have two: farm, or raid.

**Options.** The actions a person is allowed. This is the everyday sense of being free: more options, more freedom.

**Mechanism.** The rules, written $M$. A mechanism settles two things: which options each person has, and how everyone's actions together lead to an outcome. "No law" is one mechanism. "Raiding is forbidden, and that is enforced" is another. Laws, constitutions, markets and voting systems are all mechanisms.

**Goal.** What a person wants, written $g_i$ for person $i$. A goal is a set of outcomes: the ones the person would count as success. Farmer 1's goal is every outcome in which farmer 1 has enough food.

**Joint goal.** One goal for every person, written $\gamma = (g_1, \dots, g_n)$.

**Choice.** The action a person picks from their options, in pursuit of their goal.

**Equilibrium.** A set of choices, one per person, where nobody can do better for their own goal by changing their choice alone. It is what I assume people settle into.

**Chance.** Person $i$'s probability of achieving their goal at the equilibrium:

$$
p_i(\gamma, M) = P\big(\text{outcome is in } g_i \;\big|\; \text{equilibrium of } M \text{ when goals are } \gamma\big)
$$

It depends on the mechanism, and on everybody's goals, not just your own.

**Agency.** Being able to achieve your goals. A person's agency under one joint goal is their chance $p_i$. Options and agency are different things, and the example shows how.

| Farmer's chance of enough food | The other farms | The other raids |
| :--- | ---: | ---: |
| **Farms** | 0.8 | 0.2 |
| **Raids** | 0.9 | 0.3 |

Under no law, raiding is the better choice whatever the other does: 0.9 beats 0.8, and 0.3 beats 0.2. So the equilibrium is that both raid, and each has a chance of 0.3.

Under the law against raiding, each farmer has one option. Both farm, and each has a chance of 0.8.

The law gave each farmer fewer options and more agency. That is the first reason not to measure a society by its options.

The second is in the table as well. A farmer's chance is 0.8 or 0.2 depending on what the *other* farmer does. So agency is not a property of one person. It belongs to the whole arrangement: the people, their goals and the rules together.

## The question

Fix a joint goal and a mechanism. Then there are $n$ chances, $p_1, \dots, p_n$, and I want one number for how well the society is doing. Call the rule that produces it a **score**, $S(p_1, \dots, p_n)$.

Three obvious candidates:

- the **total**, $p_1 + p_2 + \dots + p_n$
- the **minimum**: the chance of the worst-off person
- the **product**, $p_1 \times p_2 \times \dots \times p_n$

Which should it be? I would like to settle that by saying first what a good score must do.

## What a score should satisfy

**A. Blind to the goals.** The score uses the chances and nothing else. It doesn't ask whether a goal is a worthy one.

**B. Everyone counts the same.** Swap two people's chances and the score doesn't change.

**C. More is better.** If everyone has some chance, raising one person's chance raises the score.

**D. No free trades.** Taking chance from someone and giving the same amount to someone who already has more lowers the score.

**E. Nobody shut out.** If anyone has no chance at all, the score is as low as it can be.

**F. Hard goals don't count against you.** Suppose one person's goals are harder than everyone else's, so that their chance is a tenth of what it would be, under every mechanism. That should not change which mechanism is ranked higher.

**G. Bystanders don't matter.** If someone's chance is the same under two mechanisms, they have no stake in the choice, and changing their chance should not change which mechanism is ranked higher.

All three candidates pass A and B. The rest sort them out. I searched for counterexamples by computer, 20,000 random tries for each cell.

| | C. More is better | D. No free trades | E. Nobody shut out | F. Hard goals | G. Bystanders |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Total | passes | **fails** | **fails** | **fails** | passes |
| Minimum | **fails** | **fails** | passes | **fails** | **fails** |
| Product | passes | passes | passes | passes | passes |

### Why the total fails

D is the one I care most about. With a total, one person's agency can be traded for another's at par. A point taken from the worst-off person in the society and handed to the best-off leaves the total exactly where it was.

The classic case is the arena.

<div markdown="1" class="code">
**The arena.** Ten thousand spectators and two gladiators. Everybody starts with a chance of 0.5. The spectators want a show. Giving it to them cuts the gladiators' chance.
</div>

How much must each spectator gain for the score to say the show was worth it?

| The gladiators fall from 0.5 to | Total: each spectator must gain | Product: each spectator must gain |
| ---: | ---: | ---: |
| 0.25 | 0.00005 | 0.00007 |
| 0.01 | 0.00010 | 0.00039 |
| 0.0001 | 0.00010 | 0.00085 |
| 0 | 0.00010 | no gain is enough |

Under the total, the price of ruining two people is capped. The gladiators can only lose 0.5 each, and that is shared among ten thousand. Under the product, the price keeps rising the lower the gladiators are pushed, and at zero no number of spectators can pay it.

I should be straight about the middle rows. The product makes the trade several times more expensive. It doesn't make it impossible until someone is shut out completely. With enough spectators, a small enough harm can still be bought.

The total also fails F. Here are two mechanisms, X and Y, for three people.

| | Person 1 | Person 2 | Person 3 | Total | Product |
| :--- | ---: | ---: | ---: | ---: | ---: |
| X | 0.8 | 0.6 | 0.7 | 2.10 | 0.336 |
| Y | 0.9 | 0.3 | 0.85 | 2.05 | 0.230 |

Both scores prefer X. Now suppose person 2 simply wants something harder, so that their chance is a tenth of this under either mechanism. The totals become 1.56 for X and 1.78 for Y, and the total now prefers Y. Nothing about the mechanisms changed. Person 2's goals got harder, and the total responded by caring less about person 2. The product still prefers X.

### Why the minimum fails

The minimum looks only at the worst-off person. That gives it E. It loses C: make anybody else better off and the score doesn't move. It loses G for the same reason. And it loses F in the opposite way to the total: whoever has the hardest goals becomes the only person who counts.

### Is the product the only one?

Nearly. There is a theorem in social choice theory, known for decades: among scores that treat people alike, prefer more to less and have no jumps, F alone forces the product. The product of everyone's utilities is called the Nash welfare function, and this is its standard characterisation.

What is different here is what gets multiplied. Chances of achieving goals come with a fixed bottom (cannot) and a fixed top (certain). Utilities don't, and the product is sensitive to where zero is.

## The definition

A society will face many joint goals, not one. So average the score over them. Write $w(\gamma)$ for how likely the joint goal $\gamma$ is.

$$
K(M) \;=\; \sum_{\gamma} \, w(\gamma) \prod_{i=1}^{n} p_i(\gamma, M)
$$

$K(M)$ is the **collective agency** of the mechanism $M$. In words: over the goals people might hold, how well can everyone achieve theirs under these rules?

The shape came from a definition of intelligence. Legg and Hutter:

> Intelligence measures an agent's ability to achieve goals in a wide range of environments.

Their formal version adds up one agent's performance over many environments. $K$ adds up one mechanism's performance over many joint goals. Neither says which goals are the good ones.

The best mechanism is then

$$
M^* = \arg\max_M \; K(M)
$$

This is not something to compute for a real country. It is a target for small, made-up societies, where the rules can be changed and the sums can be done.

## Trying it on small worlds

A definition should be tried on cases built to break it. The farmers and the arena are two. Here are four more.

**The parking space.** Two drivers, one space, both want it.

| Mechanism | Driver 1 | Driver 2 | Total | Minimum | Product |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Lottery | 0.5 | 0.5 | 1.0 | 0.5 | 0.25 |
| First come, first served (driver 1 is faster) | 1.0 | 0.0 | 1.0 | 0.0 | 0 |

The total can't tell these apart. The product prefers the lottery.

This is also a place to see the sum over joint goals at work. Let each driver want either to park or to drive on, with all four combinations equally likely. Only one of the four is a conflict. Then $K = 0.81$ for the lottery and $0.75$ for first come, first served. Mechanisms differ where goals collide.

**The locked room.** One person wants something no society can provide: to travel faster than light. Their chance is zero under every mechanism.

By E, every joint goal containing that wish scores zero, whatever the mechanism. So those joint goals drop out of the comparison, and the others decide it. That seems fair for the impossible wish itself. The cost is that the score has also stopped listening to everyone else who shared a joint goal with it.

**Two planets.** Two planets run the same mechanism. On one, people want ordinary things. On the other, everyone wants to be sole ruler, so at most one in $n$ can succeed.

The second planet has a far lower $K$. That says nothing against the mechanism. F promises that harder goals won't change the *ranking* of mechanisms. It doesn't promise that the number means the same thing on both planets. So $K$ is for comparing mechanisms for one population. It is not for comparing populations.

**The extra colonist.** Ten settlers, each with a chance of 0.8. An eleventh arrives and does just as well. The product falls from 0.107 to 0.086, because every chance is below one.

Read as a verdict on the newcomer, that is absurd: the best society would be an empty one. It is the same lesson as the two planets. $K$ compares mechanisms for a fixed set of people. A mechanism doesn't change who exists.

| World | What it tests | How $K$ does |
| :--- | :--- | :--- |
| Farmers | rules that remove options | prefers the law |
| Parking space | goals in conflict | prefers the lottery |
| Arena | the many against the few | costly, and impossible only at zero |
| Locked room | an impossible goal | those joint goals drop out |
| Two planets | hard goals against easy ones | ranking is safe, the level means nothing |
| Extra colonist | a change in population | out of scope |

## Questions

- The product treats each person's success as a separate event. In the parking space they are anything but: one driver succeeds exactly when the other fails. Should the score be the chance that everyone succeeds *together*? For the parking space that is zero under both mechanisms.
- Where do the weights $w(\gamma)$ come from? They are a claim about what people tend to want, which is the subject of [a model of human nature](/governance-mechanisms/human-nature/).
- Is an equilibrium the right picture of how people behave? It assumes nobody cooperates, and cooperation is half of what institutions are for. And some games have several equilibria.
- Should the score measure a level, or the difference a mechanism makes compared with having no rules? The second would let populations be compared. But "no rules" is not a place anyone has lived.
- The arena can still be bought when the harm is small and the crowd is large. Is that acceptable?
- Which mechanisms score well on these six worlds? Do they look like democracy? Do they protect individual rights? I haven't run any yet.

## Neighbours

Other people have built things close to this. I have not read most of them properly yet, and I want to know how far they overlap.

- **Sen's agency freedom**: what a person is free to achieve "in pursuit of whatever goals or values he or she regards as important". The same idea, for one person.
- **Empowerment** (Klyubin, Polani and Nehaniv): how much an agent's actions can change what it later observes. It needs no goals at all.
- **POWER** (Turner and co-authors): an agent's average ability to achieve goals, over a spread of possible goals. The nearest thing I know of to the sum over $\gamma$, for a single agent.
- **Attainable utility preservation** and **relative reachability** (Turner; Krakovna and co-authors): penalise an AI for changing what can still be achieved, compared with doing nothing.
- **When Assisting One Disempowers Another** (Yang and co-authors): an assistant that maximises one person's empowerment often lowers a bystander's. The same lesson as the farmers, found by experiment: one person's agency depends on what is done for the others.

The numbers in this post are computed [here](https://github.com/act65/act65.github.io/blob/master/code/agency/toys.py).

## Reading

- Legg, S., & Hutter, M. (2007). Universal intelligence: a definition of machine intelligence. *Minds and Machines, 17*(4), 391-444.
- Sen, A. (1985). Well-being, agency and freedom: the Dewey Lectures 1984. *Journal of Philosophy, 82*(4), 169-221.
- d'Aspremont, C., & Gevers, L. (2002). Social welfare functionals and interpersonal comparability. *Handbook of Social Choice and Welfare*, vol. 1, ch. 10. The characterisation of the product.
- Klyubin, A. S., Polani, D., & Nehaniv, C. L. (2005). Empowerment: a universal agent-centric measure of control. *IEEE Congress on Evolutionary Computation*, 128-135.
- Turner, A. M., Smith, L., Shah, R., Critch, A., & Tadepalli, P. (2021). Optimal policies tend to seek power. *NeurIPS 2021*.
- Turner, A. M., Hadfield-Menell, D., & Tadepalli, P. (2020). Conservative agency via attainable utility preservation. *AIES 2020*.
- Krakovna, V., Orseau, L., Kumar, R., Martic, M., & Legg, S. (2019). Penalizing side effects using stepwise relative reachability. arXiv:1806.01186.
- Yang, C., Zhang, C. J., Cakmak, M., & Kleiman-Weiner, M. (2026). When assisting one disempowers another. arXiv:2511.04177.
