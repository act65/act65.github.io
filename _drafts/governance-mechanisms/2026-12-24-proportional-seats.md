---
title: Proportional seats, disproportionate power
subtitle: What MMP does with your vote after it has counted it
layout: post
permalink: /proportional-seats/
categories:
    - economic
description: "MMP makes seats proportional to votes. Nothing after that step is proportional, and New Zealand's 2026 stalemate shows it."
takeaways:
  - "MMP is proportional in one place: votes to seats. Seats become governments by a majority test, and governments become policy by bargaining."
  - "A party's power in that bargaining depends on who needs it, and hardly at all on how many people voted for it."
  - "Voters choose among a few bundles of policy, and then the parties negotiate one bundle for everyone. Proportionality is lost at both steps."
tags:
  - essay
  - aggregation
  - mechanism-design
  - politics
license: CC-BY-4.0
---

<!--
DRAFT NOTES (not for publication)

Facts to check before publishing or submitting. They come from search summaries of news
reports (RNZ, The Spinoff, 1News, Stuff, Wikipedia), not from the official results page:
- Seats: National 40, Labour 36, Greens 17, ACT 13, NZ First 12, Opportunity 7, Te Pāti Māori 5 (130 seats, 66 for a majority).
- Party vote: Labour 29.88%, National 28.35%, Opportunity 6.1%.
- Election 7 November; final count declared 27 November; Wairarapa won by 81 votes.
- Opportunity's bottom lines: $30,000 cap on political donations, phase-out of bottom trawling, more powers for the Commerce Commission (also a ten-year health plan and climate goals).
- Model run for 2026: results/blog-2026.json in the kingmakers repository (code/experiments/blog.py). Five players (National, ACT, NZ First, Opportunity, the left as one bloc), 46 of 48 random preference profiles converged, standard errors about 2 points. The only feasible government is the four-party one, given the rule-outs assumed (the left with each party of the right).
- Rule-outs assumed in the model: the left bloc with each of National, ACT and NZ First. Reported: ACT ruled out the left; Peters ruled out Labour and Te Pāti Māori (not, as far as I found, the Greens); National-Labour is convention, not a declared rule-out. Peters also ruled out Opportunity, which the model ignores, since with it no government at all is possible.
- Comparison run (National and the left bloc may govern together; ACT and NZ First still refuse the left): National 0.79, left bloc 0.39, ACT, NZ First, Opportunity 0.16 each; a National-left government forms 59% of the time. Only 34 of 48 profiles converged, so these are rougher than the main run (46 of 48) and the text rounds them. The left is one bloc here, so it does not split Labour from the Greens and Te Pāti Māori.
- The chart and numbers now use left-right structured positions (p = 0.8: each party of the right sides with a random reference platform on 80% of issues, the left on 20%, Opportunity on 50%; random saliences). Main run: National 0.46, ACT 0.43, NZ First 0.44, Opportunity 0.51, left 0 (64 of 64 profiles). National and left free to govern together: 0.76, 0.22, 0.22, 0.30, 0.21, grand coalition 33% of the time (51 of 64). With p = 0.95: main 0.42, 0.36, 0.39, 0.50, 0; open 0.71, 0.24, 0.27, 0.38, 0.11, grand coalition 15%. With independent coin flips (the earlier run): main 0.50, 0.46, 0.45, 0.48, 0; open 0.79, 0.16, 0.16, 0.16, 0.39.
- State of talks as of about 21-24 December: no agreement. The first paragraph needs rewriting if that changes.
- Vote shares used in the charts (official count as reported 8 December): Labour 29.88, National 28.35, Green 14.06, ACT 10.54, NZ First 9.60, Opportunity 6.06, Te Pāti Māori 0.63. About 2.89 million valid party votes (863,241 / 0.2988), so "the other 2.7 million".
- Overhang: reported that all 40 National seats and all 5 Te Pāti Māori seats are electorates, with a 10-seat overhang. The text says both parties won more electorates than their party vote entitled them to. Check against the official seat allocation.
- Quotes: the Electoral Commission sentence is from elections.nz "What is MMP?" as returned by a search summary. The Royal Commission's first criterion, "fairness between political parties", is from the 1986 report "Towards a Better Democracy". Check both verbatim.
- Alternative hook, if the first paragraph is too pointed: "Labour won more party votes than any other party on 7 November. Seven weeks later it is watching from the outside while a party with 6% of the vote decides who governs."

Numbers from the paper (a model with made-up policy preferences):
- Two opposed blocs that will not govern together, and a third party: third party 0.87, each bloc about 0.25.
- 2017 seats with assumed refusals: NZ First 0.81, National 0.28.

The paper link points at the GitHub repository. Replace with the Zenodo DOI once uploaded.

Wording supplied by the co-writer, to cut or change if it is not yours:
- Three asides added for tone: "an odd word to keep in use in a democracy"; "any opinion you like, as long as it comes in one of seven packages"; "seven seats in the right place ... seventeen in the wrong one" and "81 people in Wairarapa had a bigger election than the rest of us".
- "one person, one say, on every question" as the statement of the ideal.
- The final paragraph's two questions.
-->

On 7 November about 175,000 New Zealanders gave their party vote to the Opportunity Party. Seven weeks later the other 2.7 million voters are waiting to find out what those 175,000 will get.

There is still no government. National, ACT and New Zealand First hold 65 of the 130 seats, one short of a majority. Labour, the Greens and Te Pāti Māori hold 58. Opportunity, with 6.1% of the vote and 7 seats, will decide who governs.

We call a party in that position a kingmaker, an odd word to keep in use in a democracy, and treat it as a quirk of MMP. It is better understood as a symptom. MMP does not work the way most of us think it does, and a kingmaker is where that shows.

## The ideal

Start with what we want from a democracy. On every question the country decides, each voter should have the same say: one person, one say, on every question.

MMP is usually described as a step towards that. The Royal Commission that recommended it in 1986 put "fairness between political parties" first among its criteria for a voting system. The Electoral Commission explains it today in one sentence: "Because MMP is a proportional system, the share of seats a party wins in Parliament is about the same as its share of the party vote." Both statements are about seats. It is natural to hear them as "6% of the voters get 6% of the say".

They do not. MMP falls short of the ideal in two places. Most voters cannot say what they want. And what they do manage to say is not weighed in proportion when policy is made.

## Most voters cannot say what they want

A ballot records one thing: which party you chose. A party is a fixed package of positions.

Take three yes-or-no questions: lower taxes? stronger climate targets? more immigration? There are eight ways to answer all three. A real election involves dozens of questions, and the number of possible combinations runs to the billions. Seven parties made it into parliament. You may hold any opinion you like, as long as it comes in one of seven packages.

If your combination of views matches one of the packages on offer, the ballot lets you say so. If it does not, you pick the nearest package and thereby endorse things you oppose. The ballot keeps no record of the difference. The people this happens to are predictable: those whose mix of views cuts across the main left-right line.

Before a system can weigh what people want, it has to hear it. For most combinations of views, ours cannot. (I wrote about this at more length in [The Geometry of Governance]({{site.baseurl}}/voting-geom/).)

## What voters do say is not weighed in proportion

Once the votes are in, they pass through three steps on the way to policy. Only the first is proportional. This election shows all three.

**Step one: votes become seats.** This is the proportional step. Opportunity won 6.1% of the party vote and holds 7 of 130 seats, or 5.4%. The match is close for most parties. It is not exact: National and Te Pāti Māori won more electorates than their party vote entitled them to and kept the extra seats, which is why Labour won more party votes than National and has four fewer seats.

![]({{site.baseurl}}/assets/proportional-seats/step1.png)

**Step two: seats become possible governments.** The test is whether a group of parties holds more than half the seats. Nothing else about the numbers matters. The right has 65 of 130 and fails by one seat. The left has 58 and fails by eight. The Greens' 17 seats do nothing for the left, which is short with or without Opportunity. Opportunity's 7 seats take the right from 65 to 72. A party's weight at this step is whether it tips a group over the line. Seven seats in the right place are worth more than seventeen in the wrong one. One electorate, Wairarapa, was decided by 81 votes, so 81 people in Wairarapa had a bigger election than the rest of us.

![]({{site.baseurl}}/assets/proportional-seats/step2.png)

**Step three: a possible government becomes policy.** The parties bargain, and each gets what its position lets it ask for. Opportunity's conditions include a $30,000 cap on political donations, an end to bottom trawling and more powers for the Commerce Commission. Whatever one thinks of these, they are on the table because the right needs seven more votes in parliament. The 6.1% who voted for Opportunity explain why it has seats. They do not explain its leverage. ACT and New Zealand First have the same leverage: remove any one of the three and the majority is gone.

![]({{site.baseurl}}/assets/proportional-seats/step3.png)

> Power is from a model of coalition bargaining, described below, run on the 2026 seat numbers with made-up policy issues. It measures how far policy would follow each party's wishes. The four parties that are needed for a majority come out about equal. Given the parties' refusals to work with each other, the left, with 45% of the vote, has none, and that includes Labour, which won the most votes.

## How far from proportional

The last chart comes from a mathematical model of coalition bargaining that I have been working on. It measures a party's power with one question: if the party had wanted the opposite on some issue, would the outcome have been different? A party scores 100% if policy follows it on everything it cares about and 0% if policy would have been the same whatever it wanted. Under the ideal, a party with 6% of the vote would score about 6%.

On the 2026 seat numbers the model gives Opportunity 51%, National 46%, New Zealand First 44% and ACT 43%. Opportunity has a fifth of National's votes and at least as much power, because each of the four is needed and none can be replaced. Labour, the Greens and Te Pāti Māori, who together won 45% of the party vote, score zero. That zero follows from who has refused to work with whom. ACT and New Zealand First have ruled out the left, and National and Labour do not govern together. With those refusals in place no government that can form includes a party of the left, so nothing they want changes the outcome. Labour won more party votes than any other party and has the least power, tied at zero with the Greens and Te Pāti Māori. If National and the left were willing to govern together, the model gives a different parliament even though the two mostly disagree: National about 75%, Opportunity about 30%, and ACT, New Zealand First and the left about 20% each. A good part of the small parties' leverage rests on the large parties' refusal of each other.

The model does not know what the parties want. It uses made-up issues on which the parties of the right mostly agree with each other, the left mostly takes the other side, and Opportunity falls in between. It treats the left as a single bloc and takes the parties' refusals to work with each other as given. It shows what the seat arithmetic hands to each party, and it does not predict what Opportunity will win. The details are in [the paper](https://github.com/act65/kingmakers).

## What follows

None of this says MMP is worse than what it replaced. First past the post is not proportional even at step one. Nor is every kingmaker win a loss for the majority: a small party that sides with one bloc against the other is helping a majority get its way. The cost comes when it wins something that both blocs, and most voters, oppose, and a coalition agreement covering every issue at once is what makes that possible.

The point is narrower. We describe MMP as proportional, and it is proportional at one step out of three, after a ballot that most combinations of views cannot be written on. If we want every voter to have the same say on every question, proportional seats do not deliver it. What would? And until we have an answer, should we keep describing the system we have as if it did?
