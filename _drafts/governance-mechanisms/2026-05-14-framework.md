---
title: Designing behind the veil
subtitle: How to choose institutions when you don't know what people will want
layout: post
categories:
    - economic
permalink: /governance-mechanisms/
description: "How to choose institutions when you don't know what people will want. Many have written down what a society should aim at. Each answer suited its authors, and each looks wrong from here."
takeaways:
  - "Many groups have written down what a society should aim at. Each answer suited its authors and looks wrong in hindsight, so I would not bet a long-lived institution on a new one."
  - "What people might want is wide, and no one is the average person. The less you know about what will be wanted, the less a rule should settle in advance."
  - "What is left to aim at is means, not ends: collective agency, how well everyone together can achieve their goals. A law can take an option from each person and still raise it."
tags:
  - essay
  - uncertainty
  - rights
  - power
  - aggregation
  - mechanism-design
  - politics
  - philosophy
license: CC-BY-4.0
---

What should a society aim at?

People have been answering this for a long time. The medieval church said the salvation of souls. Communist parties said the workers' paradise. The utilitarians said the greatest total happiness. Empires said their own glory. More recently, some in AI have said the "coherent extrapolated volition" of humanity.

I look at that list and see two things. Each answer suited the people who wrote it. And each looks wrong from where I stand.

That doesn't prove that no answer is right. But so many have tried, so confidently, that I would not bet an institution meant to last a century on the next attempt. Including mine.

So what do you build, if you can't write down the goal? That is the question of this series, and this post is the map.

## The short version

1. We don't know what people want, or will want. The range is wide.
2. So a rule that has to last should settle as little as it can.
3. What is left to aim at is means, not ends. I call it **collective agency**: how well everyone, together, can achieve their goals, whatever those are.
4. Then it is a design problem. Choose rules, see how people behave under them, and score the result by collective agency.

Each step has its own post. Most of the work went into the third, and the first two are there to explain why it is the thing to aim at.

## 1. We don't know what people want

Start with what can be seen. Nobody observes a want. We see what people say, or buy, or vote for, and each of those bends the answer. Ask someone at a dinner table what they would like and they defer to the host. Tell them what the neighbours bought and they buy it too.

It goes deeper than how the question is asked. What people want was shaped by the institutions they grew up in. So there are three separate places to go wrong:

- **Formation.** Where wants come from: schooling, the press, advertising, what a person was allowed to see.
- **Elicitation.** How wants get reported: votes, prices, surveys.
- **Aggregation.** How the reports are combined into one decision.

Most of the theory I know is about the third. The first two don't go away.

Now suppose all of that were solved, and we knew exactly how wants are spread across a population. The simplest thing would be to design for the average person.

There is no such person. With many things to want, almost nobody is near the middle on all of them. This is [typicality](/typicality/): in many dimensions the average point is a place where nearly no one lives. A society built for the average citizen is built for nobody.

And the spread is not fixed. It moves with events, with technology, and with the institutions themselves.

So I take the range of things a population might want to be wide, and not well known. [A model of human nature](/governance-mechanisms/human-nature/) goes through what political philosophers assumed about this, and what the evidence says.

## 2. So settle as little as you can

If I don't know what will be wanted, anything I fix in advance might be the wrong thing to have fixed. That is the intuition. There is an argument behind it.

Picture a society with a set of arrangements it might try. A constitution rules some of them out before anyone has tried them. Ruling one out saves the cost of finding out the hard way that it was bad. It also risks throwing away the best one.

Work that through and the answer has a clear shape. **The less sure you are about an option, the more it costs to rule it out, however bad you expect it to be.** You should forbid only what you are confident is bad. Strong disapproval is not enough. What licenses a ban is knowing.

The same sums say that a rule meant to last longer should rule out less. A wrongly banned option is lost for the whole life of the rule.

This is not an argument for forbidding nothing. Keeping an option open costs something too. In the model the answer can come out anywhere, from keeping a single option to keeping them all, depending on how unsure you are and how long the rule will bind.

None of this is new mathematics. The key fact is a standard one from Bayesian optimisation, and economists know the idea as option value. What I think is worth doing is pointing it at constitutions. The details are in [minimality from uncertainty](/minimality-from-uncertainty).

A test case I haven't settled. The United States Bill of Rights is mostly a list of things the government may not do, which is what this argument would predict. But it is the exception. One survey of 195 national constitutions found that over 90% promise at least one social or economic right, such as education or health care. Does the argument say those promises are mistakes? Or does promising everyone an education rule out much less than it seems to?

## 3. What is left to aim at: collective agency

If a rule can't fix an end, it has to aim at something useful whatever the ends turn out to be.

This is an old move. Rawls asks you to design a society from behind a **veil of ignorance**: you don't know what position you will hold in it, and you don't know what you will want. From there you would ask for what he calls primary goods, the things a person wants whatever else they want. Rights, liberties, opportunities, income. Money is the everyday example. Nobody wants it for itself, which is why it is useful to everybody.

My version came from somewhere else. Legg and Hutter define intelligence like this:

> Intelligence measures an agent's ability to achieve goals in a wide range of environments.

What I like about it is that it doesn't say which goals. I wanted the same thing for a society. So: **agency is the capacity to achieve your goals, whatever they are.** And an institution is good to the extent that it raises everyone's chance of achieving their goals, across the range of goals they might come to have.

The word "everyone's" matters. The thing to aim at is **collective** agency, and it is not the same as giving each person as many options as possible. Law and order is the standard case. A law against theft takes an option away from every one of us, and leaves all of us far more able to get what we want.

Then there is the question of how to add people up, because goals collide. Two drivers want the last parking space. One rule is a lottery: each has a half chance. Another is first come, first served, and one driver is always faster: one chance in one, and none. The total is the same under both. They are not the same society.

[Agency as the candidate objective](/governance-mechanisms/agency/) works through small worlds like these, and asks what a score would have to look like to get each of them right. It ends up with a specific formula, and a list of things the formula does not settle.

## 4. From a goal to a procedure

With a score in hand, the rest is design. You don't specify the outcome. You specify the rules, let people respond to them as they will, and judge what comes out. This is how mechanism design works, and markets and elections are the two big examples in the wild: prices and votes as ways of deciding together.

So there are two choices, one inside the other. First a score. Then rules that do well by it.

The score is a stand-in. What I care about is whether people, decades on, got what they turned out to want. Nobody can see that when the rules are written. So the score plays the part a surrogate loss plays in machine learning: something you can compute now, in place of the thing you care about. The questions to ask of it are the same. How far can the two come apart? What happens when you push hard on the stand-in?

There are well-known theorems about what no voting rule can do. They apply here too, and the agency post says where.

## What I haven't answered

- Is agency just one more answer that suits its author? I like being free to pursue my own goals. Someone who wants a society built around duty, or faith, could say I have written myself into it like everyone else on the list.
- Can institutions be designed at all? Hayek thought not: the knowledge needed is spread across everyone and can't be gathered by a designer. I don't have a clean example of anyone designing a way of deciding together from a statement of what it should achieve.
- Institutions shape what people want, and what people want is what the institution is scored on. Does that circle close?
- How wide is the range of human wants, really? Can it be measured, or only assumed?
- Agency needs a baseline: chances of achieving your goals compared to what? "No institutions at all" is not something anyone has lived in.

## The series

- [Why care about institutional design](/governance-mechanisms/why-care/): the historical case. The same machinery that lets strangers cooperate also lets them commit atrocities.
- [A model of human nature](/governance-mechanisms/human-nature/): what the philosophers assumed people are like, and why the spread matters more than the middle.
- [Minimality from uncertainty](/minimality-from-uncertainty): the argument for settling little, worked out.
- [Agency as the candidate objective](/governance-mechanisms/agency/): the score, built up from four small worlds.
