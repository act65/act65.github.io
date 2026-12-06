---
title: The Alignment Problem
subtitle: Future AI overlords vs. present corporate greed
layout: post
categories:
    - economic
description: "Aligning corporations with the public good is the same kind of problem as aligning AI, it sits upstream of it, and our record on it is poor."
takeaways:
  - "Corporate alignment and AI alignment are the same kind of problem: getting a system's incentives to line up with the public good."
  - "Our record with corporations is poor, and letting them set their own ethics has not worked; the exceptions depend on unusual owners."
  - "Corporate alignment is upstream of AI alignment, because companies are the ones building AI."
tags:
  - essay
  - open-question
  - alignment
  - incentives
  - power
  - ai-safety
  - economics
license: CC-BY-4.0
---

Three claims:

1. Aligning corporations with the public good is the same kind of problem as aligning AI.
2. We have a poor record of aligning corporations.
3. Corporate alignment is upstream of AI alignment, because companies are the ones building AI.

## The same kind of problem

Alignment is about incentives. Mechanism design is the part of economics that studies this: start from the outcome you want, and work backwards to the rules and rewards that get people there.

We want people to drive safely, so we have speed limits, traffic lights, fines and licences. When it works, what the driver wants (to get there quickly, without a fine) lines up with what everyone else wants (safe roads).

An AI system is trained the same way. It is given a reward and it finds whatever behaviour scores best. The worry with AI is not that it will be evil. It is that it will do exactly what the reward says. The usual illustration is Bostrom's paperclip maximiser: told to make as many paperclips as possible, and capable enough, it turns everything into paperclips, us included. [^1]

A corporation is also a system with a reward. The reward is profit. Where profit lines up with the public good, we get cheap food and good phones. Where it doesn't, the corporation follows the profit.

## A poor record

The corporation started out as a deal. For most of the 19th century you could not simply form one. A legislature granted each charter, usually for a named purpose such as a canal, a bridge or a railway, and the limited liability came in exchange. Over that century general incorporation laws replaced the charters, and anyone could form a company for any lawful business. The privileges stayed. The named purpose went.

What we have got since:

- Before 2008, banks and lenders made and sold mortgages they had reason to think would fail, and were paid well for it. [^2]
- Tobacco companies knew smoking killed and that nicotine was addictive, and spent decades saying otherwise. A US federal court found in 2006 that they had defrauded the public. [^3]
- Exxon's own scientists were accurately projecting global warming from the late 1970s, while the company publicly cast doubt on it. [^4]
- Opioid makers marketed addictive painkillers as carrying little risk of addiction. [^5]

Letting corporations set their own ethical standards has clearly not worked.

There are exceptions, and they are worth looking at for what they depend on.

- Streptomycin, the first effective treatment for tuberculosis, was discovered in 1943 in Selman Waksman's lab at Rutgers, with Merck's money and with Merck holding exclusive rights. Waksman asked Merck to give up the exclusivity, and it did, so that other companies could make the drug too. [^6] That was a choice. Nothing in the incentives made it happen.
- In 2022 Patagonia's founder moved the voting shares into a trust and the rest into a non-profit that spends the profits on the environment. [^7] That is a change to the incentives themselves, and it took an owner willing to give the company away.
- Ben & Jerry's was sold to Unilever in 2000 with an independent board meant to protect its social mission. One of its founders has since resigned in protest, saying that independence is gone. [^8]

Are companies legally required to maximise profit for shareholders? Lawyers disagree, and courts mostly leave directors alone. The pressure seems to come from elsewhere: how executives are paid, the share price, the threat of being bought.

## Upstream

The most capable AI systems are being built by companies. Whatever those companies are rewarded for will shape what they build, how fast they build it, and what they are willing to skip.

Ted Chiang puts it well: the thing to worry about is less a machine that wants to rule us, and more AI as the new McKinsey, a tool that helps companies do what they already wanted to do, with less accountability. [^9]

So if we can't line up the companies with the public good, I don't see how we line up what they make.

## Questions

- How alike are the two problems really? A program does exactly what its reward says. A company is made of people, who can refuse, quit or leak. Does that make companies easier to align, or just slower to go wrong?
- What has actually worked on corporations? Regulation, liability, changing who owns them? Does any of it carry over to AI?
- Could the charter come back? A company gets its privileges for a stated purpose, and loses them if it drops the purpose.
- Several AI companies have set themselves up with unusual structures: non-profit boards, public benefit corporations, trusts. Is that Patagonia, or Ben & Jerry's?
- Who decides what the public good is? Mechanism design starts from the goal, and I have skipped over where the goal comes from.
- If we keep failing with corporations, is that evidence we will fail with AI? Or are the two different enough that it tells us little?

***

[^1]: Bostrom, N. (2003). Ethical Issues in Advanced Artificial Intelligence. In *Cognitive, Emotive and Ethical Aspects of Decision Making in Humans and in Artificial Intelligence*, Vol. 2, 12-17.
[^2]: Financial Crisis Inquiry Commission (2011). *The Financial Crisis Inquiry Report*.
[^3]: *United States v. Philip Morris USA Inc.*, 449 F. Supp. 2d 1 (D.D.C. 2006).
[^4]: Supran, G., Rahmstorf, S., & Oreskes, N. (2023). Assessing ExxonMobil's global warming projections. *Science, 379*(6628).
[^5]: Kolodny, A. (2020). How FDA Failures Contributed to the Opioid Crisis. *AMA Journal of Ethics, 22*(8), E743-750.
[^6]: Rutgers University Libraries, [Selman A. Waksman papers](https://archives.libraries.rutgers.edu/repositories/3/resources/610).
[^7]: Patagonia, [Ownership](https://patagonia.com/ownership).
[^8]: [Fortune, 7 May 2026](https://fortune.com/2026/05/07/ben-jerrys-magnum-unilever-purpose-shareholders-patagonia-dr-bronners/).
[^9]: Chiang, T. (2023, May 4). Will A.I. Become the New McKinsey? *The New Yorker*.
