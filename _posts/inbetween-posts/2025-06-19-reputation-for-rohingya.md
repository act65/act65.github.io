---
title: The Offline Economy
subtitle: Why paying someone without a connection is hard
layout: post
description: "Savings, credit, insurance and payments all assume a connection to a shared ledger. Some economies don't have one. Why that is hard, and what a way around it would need."
takeaways:
  - "Modern financial tools assume everyone can reach a shared ledger. In an offline economy they can't, and the same money can be promised twice."
  - "The CAP theorem says a system that keeps working while disconnected cannot also guarantee everyone sees the same balances. It does not say double spending is unavoidable."
  - "There are three ways around it: lock the money first, use a physical token, or accept the risk and limit it. Each leaves someone out or something open."
tags:
  - essay
  - formalised
  - open-question
  - trust
  - coordination
  - inequality
  - economics
  - technology
  - society
license: CC-BY-4.0
---

![Kutupalong refugee camp, Bangladesh]({{ site.baseurl }}/assets/offline-economy/kutupalong.jpg)

Kutupalong, in southeastern Bangladesh, is the largest refugee camp in the world. About 690,000 Rohingya live there, and over a million in the camps as a whole. [^1]

In September 2019 the government ordered mobile internet in the camps shut off. It stayed off until August 2020. Refugees could not legally own a SIM card until November 2025. [^2]

The camps still had an economy. A survey of 326 businesses in and around them in 2018 found that about half bought their stock on credit, and about half let their customers pay later. [^3]

I am using the camp as one example of an **offline economy**: people trading with each other who can't reach a shared ledger when they need to.

## Tools, and who has them

I like the idea of empowering people over giving them what you think they want, which takes away their agency. Financial tools are part of that. Most of us have them and don't notice.

- **Savings.** Somewhere safe to keep value, so that one medical bill doesn't mean selling the sewing machine.
- **Credit.** A way to buy the sewing machine before you have earned the money it will make.
- **Insurance.** A way to share the cost of a fire among everyone it could have happened to.
- **Payments.** A way to trade with someone who doesn't already know you well enough to trust a handshake.

All four are records of who owes what to whom. And all four, as we build them now, assume everyone can reach the same record.

## The camp isn't the only one

- **Shutdowns.** One tracker counted about 800 million people affected by deliberate internet restrictions in 2025. [^4]
- **Never connected.** About 2.2 billion people are not online at all. [^5]
- **Disasters.** After a big storm or a long power cut, the card machines stop and everyone is back to cash.
- **Distance.** A message between Earth and Mars takes between about 3 and 22 minutes each way, and for a couple of weeks every two years the Sun is in the way. A shop on Mars can't wait three quarters of an hour for a bank on Earth to approve each sale. Between stars the delay is years, and every payment is offline. [^6]

## Why offline is hard

Information is easy to move without a connection. Carry it on a phone and upload it later. You can copy Wikipedia a million times and lose nothing.

Money is different, because it must not be copied.

Say Alice has a balance of 10. With no connection, she pays Bob 10 for bread, and her phone records it. Then she pays Charlie 10 for vegetables, and her phone records that too. Bob and Charlie each saw a valid payment. When the records finally meet, the same 10 has been spent twice.

In general: Alice has a balance $b$ and makes payments $p_1, \dots, p_k$ to $k$ different sellers. Each seller can check that $p_i \le b$. Nobody can check that

$$
\sum_{i=1}^{k} p_i \le b
$$

without seeing all the payments at once.

This is a case of the CAP theorem. [^7] When parts of a system are cut off from each other, it can keep working, or it can guarantee that everyone sees the same data. It cannot do both. A bank chooses the guarantee: when the card machine can't reach the bank, it declines. An offline economy has to keep working, so it gives up the guarantee.

## Three ways around it

The theorem says the sellers can't check the shared record. It doesn't say Alice must be able to cheat. I know of three ways around it.

**Lock the money first.** While she has a connection, Alice moves 10 into a wallet that can only spend what is in it. This is a hold: money set aside so that it can't be spent elsewhere. [^9] Offline payment systems that work this way exist already, and some central banks are trying them. [^8] It needs a device that can't be made to lie, and it needs Alice to have the 10 in advance. It does nothing for someone who needs credit.

**Use a physical token.** This is cash. A banknote can't be handed to two people. It can be stolen, it can't be sent, and somebody has to print it and get it there.

**Accept the risk, and limit it.** Let Alice pay, catch the double spend when the records meet, and make sure cheating wasn't worth it. If Alice reaches $k$ sellers before anyone hears, she gains at most $(k-1)\,b$. Cheating doesn't pay if what she loses by being caught, call it $V$, is larger:

$$
V > (k-1)\,b
$$

So there are two things to work on. Make $V$ large: give Alice a standing that is worth a lot to keep and can't be thrown away for a new one. And keep $k$ small: get news of her payments to the other sellers quickly.

The third way is the only one that works for people with no money to lock, which is most people in the camp. It is also the one with the most left open.

## Questions

- What is $V$ made of? What can a person with no money have that is worth more than a one-off theft?
- What stops Alice coming back under a new name?
- How fast does news have to travel to keep $k$ small, when it travels on foot?
- Who pays Bob and Charlie when Alice cheats anyway?
- Does a shop on Mars face the same problem, or does a planet just run its own ledger and settle up with Earth now and then?
- About half the businesses around the camp traded on credit with none of this. What did people there already know that a system would need to learn?

***

[^1]: UNHCR, [Bangladesh operational data portal](https://data.unhcr.org/en/country/bgd). Kutupalong and its expansion site held about 687,000 people at the end of 2024.
[^2]: Human Rights Watch, [Bangladesh: Internet Blackout on Rohingya Refugees](https://www.hrw.org/news/2019/09/13/bangladesh-internet-blackout-rohingya-refugees), 13 September 2019. On the restoration, [The Daily Star](https://www.thedailystar.net/country/news/3g-and-4g-mobile-services-restored-rohingya-camps-coxs-bazar-1952373). On SIM cards, [The Financial Express](https://thefinancialexpress.com.bd/national/bangladesh-distributes-sim-cards-in-rohingya-camps-to-curb-illegal-use).
[^3]: Filipski, M. J., Rosenbach, G., Tiburcio, E., Dorosh, P., & Hoddinott, J. (2020). Refugees Who Mean Business: Economic Activities in and Around the Rohingya Settlements in Bangladesh. *Journal of Refugee Studies, 34*(1), 1202-1242. 46% of businesses bought inputs on credit and 52% accepted payment on credit.
[^4]: Top10VPN, [Internet shutdown tracker](https://www.top10vpn.com/research/internet-shutdowns/).
[^5]: International Telecommunication Union, [Facts and Figures 2025](https://www.itu.int/en/mediacentre/Pages/PR-2025-11-17-facts-and-figures.aspx).
[^6]: Paul Krugman wrote a half-serious paper on this in 1978, *The Theory of Interstellar Trade*.
[^7]: Gilbert, S., & Lynch, N. (2002). Brewer's conjecture and the feasibility of consistent, available, partition-tolerant web services. *ACM SIGACT News, 33*(2), 51-59.
[^8]: See, for example, [this paper](https://eprint.iacr.org/2024/1746) on offline payments with secure hardware. India launched an offline mode for its digital rupee in October 2025.
[^9]: Frean, M., & Marsland, S. (2022). Holds enable one-shot reciprocal exchange. *Proceedings of the Royal Society B, 289*(1980), 20220723.
