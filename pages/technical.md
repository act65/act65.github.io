---
layout: page
title: Technical
permalink: /technical/
description: "Technical work by Alexander Telfar: papers, research tools and builds in machine learning, governance mechanisms and social choice, and a selection of technical posts."
---

<!-- Was the web CV. Experience, education and skills now live only in life-admin/cv-v2.md (the long form for applications). Games and other creative builds moved to /non-technical/. -->

## Publications

- **Structured Flows for Causal Modelling and Statistical Inference.** *TMLR*, 2026.\\
  [OpenReview](https://openreview.net/forum?id=5cFwygAUFt) · [Library](https://github.com/AI4PSE/structflows) · [Code](https://github.com/AI4PSE/structflows-tmlr)\\
  Compiles a causal graphical model into a normalizing flow, so one flexible model can answer interventional and counterfactual queries, or be reorganised for fast inference.
- **Ballot Structure from the Preference-Dependency Graph.** Preprint (not peer reviewed), 2026.\\
  [Zenodo](https://zenodo.org/records/21409990) · [Code](https://github.com/act65/ballot-structure) · [Post]({{ site.baseurl }}/ballot-design/)\\
  Which questions should a ballot ask together? Estimates the dependencies between voters' preferences from Polis votes, and designs the ballot to match.
- **Abstraction for efficient reinforcement learning.** MSc thesis, Victoria University of Wellington, 2020. [Thesis](https://openaccess.wgtn.ac.nz/articles/thesis/Absraction_for_Efficient_Reinforcement_Learning/17147651?file=31706501)

## Projects

**Research tools**
- **NZ Politician Scorecards** (2026, in progress). An evidence-linked platform that scores NZ MPs on conduct attributes, using LLMs against a fixed rubric, from 45,477 sourced statements. Method, evaluation and code are open. [Site](https://nz-politician-scorecards.onrender.com/) · [Code](https://github.com/act65/pol-score-cards)
- **Bandit browser** (2026). A machine-readable atlas of theoretical results: LLMs parse settings, algorithms and bounds from papers into a graph. Piloted on bandits. [Code](https://github.com/act65/bandit-browser)
- **Stochastic interpolants** (2025). A library of interpolant variants and couplings for neural flows. [Code](https://github.com/act65/sinterp)
- **MRI reconstruction** (2018). Showed GANs were unreliable for efficient MRI analytics, and built a normalizing-flow alternative. [Code](https://github.com/act65/mri-reconstruction)

**Other builds**
- **Rain Protocol** (2025). Reputation as a financial primitive: a framework for verifiable promises between strangers. [Post]({{ site.baseurl }}/rain/) · [Code](https://github.com/act65/rain)
- **iGEM** (2019), student lead. A glycerol-based enzymatic fuel cell: found the rate-limiting step and swapped in a faster enzyme. [Write-up]({{ site.baseurl }}/igem-2019/)

Games, music tools, fiction and philosophy are on the [non-technical]({{ site.baseurl }}/non-technical/) page.

## Technical writing highlights

**Governance and AI**
- [Designing behind the veil]({{ site.baseurl }}/governance-mechanisms/): a research programme linking political philosophy, governance and AI safety through mechanism design. *If you can't write down what a society should want, what do you build instead?*
- [Minimality from uncertainty]({{ site.baseurl }}/minimality-from-uncertainty/): how much should a constitution rule out before anyone can learn?
- [The Geometry of Governance]({{ site.baseurl }}/voting-geom/): vote aggregation as a rate–distortion problem.
- [Global coordination problems via game theory]({{ site.baseurl }}/agi-game/): why AGI is not like climate change.

**Decisions, learning and RL**
- [Every Bias Names an Algorithm]({{ site.baseurl }}/approximate-reasoning/): cognitive biases and LLM failures as the signatures of specific approximation algorithms.
- [In what sense is Bayesian updating optimal?]({{ site.baseurl }}/bayes-optimal/): minimising surprise leads to Bayes' rule.
- [Why discount the future?]({{ site.baseurl }}/discounting-via-uncertainty/): a Bayesian argument for discounting via uncertainty.
- [The Hammer and the Nuke]({{ site.baseurl }}/necessary-robust-rl/): on RL safety.

**ML methods and tutorials**
- [Score functions, denoising and diffusion]({{ site.baseurl }}/scoredd/): diffusion is stacked denoising score matching.
- [Typicality]({{ site.baseurl }}/typicality/): in high dimensions, typical is unintuitive.
- [The behaviour of neural flows]({{ site.baseurl }}/si-in-practice/): why networks struggle with simple flows.
- [Bayesian Belief Bellman equations]({{ site.baseurl }}/bbb-ids/): a non-standard introduction, with information-directed sampling.
