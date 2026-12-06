---
cite: true
title: Freedom-Adjusted Life Years
subtitle: You can be healthy in a cage
layout: post
description: "DALYs count lost health. They don't count lost freedom. There should be some number for that, so here is a rough one, and a thought experiment with it."
takeaways:
  - "DALYs miss the suffering of lost freedom; a Freedom-Year Lost, (10 - freedom score)/10 per person per year, puts a rough number on it."
  - "A table of six cases, with sourced burdens and rough funding figures, hints that some losses of freedom get very little money aimed at ending them. The funding numbers are too uncertain to say more."
  - "How to compare a freedom-year with a health-year, what counts as funding a solution, and why the money goes where it does are left as questions."
tags:
  - proposal
  - formalised
  - data
  - open-question
  - measurement
  - rights
  - inequality
  - ethics
  - politics
license: CC-BY-4.0
---

![]({{ site.baseurl }}/assets/freedom.png)

If we want to decide which problems to work on, we first have to measure them. For health, the standard measure is the **Disability-Adjusted Life Year**, or DALY. One DALY is one year of full health lost.

- Someone who dies 30 years early has lost 30 DALYs.
- Someone who lives 10 years with a condition weighted at 50% has lost 5.

This lets you put very different diseases on one scale.

But a DALY only measures health. Picture someone in perfect health, locked in solitary confinement. They have lost zero DALYs. You can be healthy in a cage.

I think lost freedom is suffering, and that it should be counted. There should be some number for it.

## A number for freedom

The Human Freedom Index scores countries from 0 to 10, from 86 indicators of personal, civil and economic freedom. [^1] In the 2024 report Switzerland is top with 9.14, and Syria is bottom with 3.10.

Copying the DALY, define a **Freedom-Year Lost** (FYL):

- Freedom lost per person per year = `(10 - freedom score) / 10`
- Total FYLs = `people affected × freedom lost per person`

So a year lived at a score of 2 is 0.8 of a freedom-year lost.

I don't know how to compare an FYL with a DALY. I am not claiming a year at score 2 is as bad as a year with a disability weighted 0.8. The point is to have a number at all, so that lost freedom shows up next to lost health.

## A thought experiment

How much does the world spend trying to end each problem, per unit of burden?

I picked three losses of freedom and four diseases, some I thought were well funded and some not. Malaria is there because it is one of the usual targets of effective altruism's global health work. I only count money aimed at ending the problem: research towards a cure, resettling a refugee, freeing someone from slavery. I leave out money that manages it, like insulin, or food for a refugee camp.

The burdens are mostly well sourced. The funding figures are rough, and some are guesses. The freedom scores for North Korea, slavery and the camps are my guesses too, because the index doesn't cover them. Read this as an illustration.

| Problem | Burden per year | Funding per year (US dollars) | Dollars per unit | How good is the funding number? |
| :--- | :--- | :--- | :--- | :--- |
| North Korea | 21 million FYLs | 15 to 30 million | about 1 | Rough, from a few sourced pieces |
| Rohingya in Bangladesh | 1 million FYLs | 5 to 35 million | 5 to 35 | Rough, and it swings year to year |
| Major depression | 56 million DALYs | 320 to 700 million | 6 to 12 | Two sources that disagree |
| Modern slavery | 45 million FYLs | 400 to 450 million | about 10 | One study of aid records |
| Endometriosis | 2.3 million DALYs | 28 million | about 12 | One report |
| Malaria | 55 million DALYs | 0.7 to 4.7 billion | 13 to 85 | Well sourced, but depends on what counts |
| Type 2 diabetes | 66 million DALYs | about 3 billion | about 45 | A guess |

The sources and the working are in the notes at the end.

What I take from this:

- North Korea stands out. About a dollar a year per freedom-year lost.
- The rest overlap. On these numbers slavery, depression and endometriosis all sit around 10 dollars per unit.
- The answer moves a lot with what you count. If South Korea's support for resettling defectors counts, North Korea goes from about 1 dollar to about 4. If food and shelter for the Rohingya camps counted, that row would go from tens of dollars to about 500. For malaria, research alone is about 13 dollars per DALY. Add bed nets, spraying and treatment, which do prevent and cure cases, and it is about 85.

So this is a hint that some losses of freedom get very little money aimed at ending them. It isn't more than a hint.

## The Rohingya

I included the Rohingya for a reason. About ten years ago they were in the news a lot. Then they weren't, and it seemed to me the world just forgot, while the suffering went on. There are now about 1.2 million Rohingya refugees in Bangladesh. They are not officially allowed to work, need permission to move, and have no real access to the courts.

In 2024 the world gave about 540 million dollars to keep the camps running, which was 64% of what was asked for. The money aimed at getting people out, through resettlement, the genocide case at the International Court of Justice, and diplomacy, was somewhere between 5 and 35 million.

## Questions

- How should a freedom-year be compared with a health-year? DALY weights come from asking people what they would trade. Could you ask the same about freedom?
- Where is zero? On this formula a Swiss citizen loses about 9% of a freedom-year every year, and the average country's citizen loses about a third.
- Does a score built for a country's laws mean anything for one person? A prisoner in Switzerland and a general in North Korea both get their country's score.
- What should count as funding a solution? Is feeding someone in a camp for ten years really not part of one?
- Why does so little go to North Korea? Is it that nothing fundable would work? That there is nobody to give the money to? Or that nobody with money or votes is affected?
- Does money follow the people who are affected and can ask for it? Diabetes and depression are common in rich countries. Slavery and statelessness mostly are not. But neither is malaria, which mostly kills young children in Africa, and it gets at least as much per unit as depression or endometriosis. What is different about malaria?
- Is funding research safer than funding politics? A failed experiment still teaches something. A failed peace deal might leave nothing.
- Which other cases belong in the table?

## Notes on the numbers

**North Korea.** Population 26.5 million (UN estimate for 2024). The index does not rank North Korea. I guessed a score of 2.0, below Syria's 3.10. That gives 26.5 million × 0.8 = 21.2 million FYLs. Funding: the US National Endowment for Democracy spent about 5 million dollars on North Korean human rights groups in 2023, the US State Department about 5 million a year, and South Korea's unification ministry somewhere between 2 and 12 million depending on what is counted. [^2] South Korea also spends about 65 million a year on settling defectors, which I left out of the table.

**Rohingya.** 1.2 million refugees in Bangladesh (UNHCR, October 2026). [^3] I guessed a score of 1.5, below Myanmar's 3.97. That gives about 1 million FYLs. Funding: 239 people left Bangladesh for resettlement in 2023 and 3,195 in 2024, and the US programme was halted in January 2025. [^4] At roughly 9,000 dollars of administrative cost each, that is 2 to 30 million a year. The court case was expected to cost over 10 million in total. [^5] The UN special envoy's office costs about 1 million a year. The 2024 response plan asked for 852 million and received about 543 million. [^6]

**Major depression.** 56.3 million DALYs in 2021. [^7] Funding: one study of research grants from 2015 to 2019 put depression research at about 320 million dollars a year worldwide. [^8] A figure I have seen for the US National Institutes of Health alone in 2023 is higher, about 675 million, which I have not been able to check against the NIH's own table.

**Modern slavery.** 50 million people on any given day in 2021: 28 million in forced labour and 22 million in forced marriage. [^9] I guessed a score of 1.0, giving 45 million FYLs. Funding: a study of aid records from 2000 to 2017 found less than 12 dollars per victim per year in official aid, and an earlier one found about 430 million a year by 2013. [^10] Both include child labour.

**Endometriosis.** 2.25 million DALYs in 2019. [^11] Funding: 28 million dollars of research funding worldwide in 2023, 90% of it from the NIH. [^12]

**Malaria.** 55.2 million DALYs in 2021. [^14] Funding: about 4.0 billion dollars went to malaria control and elimination in 2023, against a target of 8.3 billion, and about 0.7 billion to research. [^15] Whether nets and treatment count as ending the problem or managing it is a judgement call, so the table gives both.

**Type 2 diabetes.** 66.3 million DALYs in 2019. [^13] Funding: I could not find a worldwide figure. The NIH spends roughly 1.2 billion dollars a year on all diabetes research, which I have not checked against its table, and the three largest diabetes drug companies spend about 21 billion a year on research across all diseases. Three billion is a guess.

***

[^1]: Vásquez, I., Mitchell, M. D., Murphy, R., & Sutter Schneider, G. (2024). *The Human Freedom Index 2024*. Cato Institute and Fraser Institute. The scores are for 2022.
[^2]: [North Korean human rights groups affected by Trump's aid freeze](https://www.koreatimes.co.kr/foreignaffairs/northkorea/20250319/north-korean-human-rights-groups-affected-by-trumps-aid-freeze), Korea Times, 19 March 2025.
[^3]: UNHCR, [Bangladesh operational data portal](https://data.unhcr.org/en/country/bgd).
[^4]: UNHCR, *Bangladesh Annual Results Report 2024*. Refugees International, [A Closing Window](https://www.refugeesinternational.org/reports-briefs/a-closing-window-how-aid-cuts-are-undermining-rohingya-possibilities/).
[^5]: [Reported by BSS in the Daily Star](https://www.thedailystar.net/node/2006785), 6 December 2020.
[^6]: UN OCHA Financial Tracking Service, Rohingya Humanitarian Crisis Joint Response Plan 2024.
[^7]: Chen et al. (2025). *Depression and Anxiety*, 2025:5553491, from the Global Burden of Disease 2021 data.
[^8]: Woelbert, E., et al. (2020). *The Inequities of Mental Health Research Funding*. International Alliance of Mental Health Research Funders.
[^9]: Walk Free (2023), [Global Slavery Index](https://www.walkfree.org/global-slavery-index/). ILO, Walk Free & IOM (2022), *Global Estimates of Modern Slavery*.
[^10]: United Nations University (2021). *Developing Freedom: The Sustainable Development Case for Ending Modern Slavery, Forced Labour and Human Trafficking*.
[^11]: Feng, J., Zhang, S., Chen, J., Zhu, J., & Yang, J. (2022). *Clinical and Experimental Obstetrics & Gynecology, 49*(10), 235. The 2021 data give 2.05 million.
[^12]: Impact Global Health, [A New Era for SRH](https://www.impactglobalhealth.org/insights/report-library/a-new-era-srh).
[^13]: Liu, J., Bai, R., Chai, Z., Cooper, M. E., Zimmet, P. Z., & Zhang, L. (2022). *Diabetologia, 65*(8), 1339-1352.
[^14]: [Global burden of malaria before and after the COVID-19 pandemic based on the global burden of disease study 2021](https://www.nature.com/articles/s41598-025-93487-3). *Scientific Reports* (2025).
[^15]: World Health Organization, *World Malaria Report 2024* and *World Malaria Report 2025*. The research figure for 2023 is the 2024 figure of 736 million less the reported 25 million increase.
