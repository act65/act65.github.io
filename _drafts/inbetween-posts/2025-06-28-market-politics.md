---
title: A Market for 'Truth'
subtitle: Using bets to make political claims checkable
layout: post
description: "Much of what politicians claim is too vague to check. Having to write a bet about it forces it to be specific. I think that would help, and I have little proof."
takeaways:
  - "Much of what politicians claim is not specific enough to check; writing a bettable question forces a number, a date and a source."
  - "Of four example bets on New Zealand statistics written in 2025, two resolved cleanly and two could not be settled as worded, because the named source does not publish that number."
  - "New Zealand had a real-money prediction market, iPredict, from 2008 to 2016, and in 2026 the overseas platforms were ruled illegal gambling here."
tags:
  - proposal
  - open-question
  - aggregation
  - incentives
  - mechanism-design
  - epistemology
  - politics
---

<!--
Moved to drafts 2026-12-01. This file is the December 2026 redraft; the version published in 2025 is in git history.
Why it was pulled, in my words:
- The idea was new to me when I wrote it and now seems of less interest. "Bets are a tax on bullshit": I share the view, but there is more to the issue.
- Clarity and specificity are good, of course. But how would a prediction market actually force MPs to be more specific? If anything they might become less so, so they can't be compared against the market.
- Look at performative prediction (the feedback loop between a prediction and the actions it causes). I recall a paper of that name and never read it properly.
Pointers, from Claude's memory and not checked: the quote is Alex Tabarrok, "A Bet is a Tax on Bullshit" (Marginal Revolution, 2012); the paper is Perdomo, Zrnic, Mendler-Dünner & Hardt, "Performative Prediction" (ICML 2020).
-->

A lot of what politicians say, predict and claim is not specific enough to check. It still gets presented as fact, or used to motivate people. "Crime is out of control." "We are investing more than ever in health."

I think being able to bet on these political footballs would add some clarity, some verifiability and some accountability to the debate.

## What a bet does

1. **It demands clarity.** To make a fair bet you have to agree on a yes-or-no question, a date, and a source that will settle it. "Crime is out of control" can't be bet on. "Police will record more thefts from shops this year than last" can.
2. **It puts a number on belief.** "I think inflation is getting better" becomes a price, and the price is a forecast.
3. **It rewards being right.** You win money by being accurate, whichever side you are on.

## How a prediction market works

Take the question: "Will annual inflation for the year to June 2025 be above 3.0%?"

You can buy YES shares or NO shares. A YES share pays one dollar if inflation comes in above 3.0%, and nothing otherwise. A NO share pays one dollar if it doesn't. The two prices always add up to one dollar.

Say a YES share costs 75 cents, so a NO share costs 25. The market as a whole is saying there is about a 75% chance of YES.

- If you think the chance is higher than that, you buy YES at 75 cents. If you are right you make 25 cents a share.
- If you think the market is too pessimistic, you buy NO at 25 cents. If you are right you make 75 cents a share.

## Four bets, and how they turned out

I wrote these four in mid-2025, each from a common argument and each with a source to settle it. The dates have passed, so I went and looked.

| The question | The source | What happened |
| :--- | :--- | :--- |
| Will annual inflation for the year to June 2025 be above 3.0%? | Stats NZ | No. It was 2.7%. [^1] |
| Will the national median house price for the quarter to September 2025 be above NZD 800,000? | REINZ | No. REINZ reports monthly, not quarterly, but every month was below: 770,000 in September. [^2] |
| Will the average wait for elective surgery be shorter in late 2025 than in late 2024? | Ministry of Health | Can't be settled as written. I couldn't find that number published. What is published is the share of people waiting less than four months, which went from 59.2% to 64.5%. [^3] |
| Will the Police annual report for 2024/25 show more retail crime incidents than the year before? | NZ Police | Can't be settled as written. The annual report doesn't give that count. [^4] |

Two of the four could not be settled as written. Writing a question that can be checked is harder than it looks, and I think that is the most useful thing here. A claim that can't be turned into a bet is a claim nobody can be held to.

## Accountability

Of the three things a bet does, the one I think matters most for our political debates and media is accountability. Imagine a televised debate where the moderator could say:

> "Mr Luxon, you claim your policies are bringing down inflation. But the prediction market, with thousands of participants, is giving an 80% chance that inflation will still be above the target range next year. Why is the market so convinced you're wrong?"

The politician is then arguing against a number that people have put money behind, and that will be checked on a known date.

<!-- YOUR BET: a New Zealand statistic due in 2027, what you think it will be, and the odds you would give. -->

## We had one

New Zealand had a real-money prediction market. iPredict was owned by Victoria University of Wellington and a research institute, opened in 2008, and ran markets on New Zealand politics and economic indicators. It closed in 2016 after the government declined to exempt it from anti-money-laundering rules. [^5]

There are now large overseas platforms, and they have listed New Zealand questions, including the 2026 election and Reserve Bank rate decisions. In February 2026 the Department of Internal Affairs told them their products are illegal gambling here. [^6]

## What I don't know

I feel this would help people agree on what is true. I have little proof that it would.

Can someone with a lot of money move the price to suit them? Yes. But they risk losing that money to anyone who knows better, so it costs them.

## Questions

- Does a market price change anyone's mind? Or do people who distrust Stats NZ just distrust the market too?
- Who writes the questions? A politician can always say the question missed their point.
- Are there enough people in New Zealand to make a market on elective surgery waits worth trading in?
- Does it need real money? Would a public forecasting competition, with a leaderboard and no stakes, give most of the clarity and accountability, legally?
- Should politicians be asked to bet on their own claims?
- A price can fail to add up what traders know. I wrote about a case of that [here]({{site.baseurl}}/efficient-markets/). Does that matter for questions like these?

***

[^1]: Stats NZ, [Consumers price index: June 2025 quarter](https://www.stats.govt.nz/information-releases/consumers-price-index-june-2025-quarter/).
[^2]: REINZ monthly figures as reported by [interest.co.nz](https://www.interest.co.nz/property/135668/reinz-house-price-index-rises-08-september-month-month-salespeople-cautiously). July 767,250; August 761,000; September 770,000.
[^3]: Department of the Prime Minister and Cabinet, [government target 2 factsheet](https://www.dpmc.govt.nz/sites/default/files/2026-06/gt-factsheet-target-2-mar26.pdf). The figures are for the December 2024 and December 2025 quarters.
[^4]: New Zealand Police, [Annual Report 2024/25](https://www.police.govt.nz/sites/default/files/publications/annual-report-2024-2025.pdf).
[^5]: [iPredict closing down due to money laundering risk](https://www.nbr.co.nz/ipredict-closing-down-due-to-money-laundering-risk), National Business Review.
[^6]: [Why betting on top online prediction markets is now illegal in New Zealand](https://www.rnz.co.nz/news/what-you-need-to-know/587993/why-betting-on-top-online-prediction-markets-is-now-illegal-in-new-zealand), RNZ, 26 February 2026.
