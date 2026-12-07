---
title: How much should one observation move a learner?
subtitle: Six properties we expect of a learner, the learner that has them all, and where the learners we actually use break them.
layout: post
categories:
    - research
description: "More data should not hurt, a reliable observation should count for more than a noisy one, the order of the data should not matter, new learning should not erase old, a learner should stay able to learn, and a small shift in the data should cost little. An exact Bayesian learner in an unchanging world has the first five for free. UCB, SGD and neural networks each break at least one, with an interactive example of each break and its fix."
tags:
  - research
  - machine-learning
  - probability
  - uncertainty
---

<!-- Drafted by Claude (Opus 5.5) on 2026-12-04 from a conversation about Krishnamurthy (NeurIPS 2026); not yet reviewed or edited by me. Code: code/learner-properties/, widgets: assets/learner-properties/. -->

<link rel="stylesheet" href="{{ site.baseurl }}/assets/learner-properties/widgets.css">

A NeurIPS 2026 paper, *On the Impact of Extra Information in Bandit Learning: More is Not Always Merrier* (Krishnamurthy), shows that handing the UCB bandit algorithm free, unbiased samples of the best arm can increase its regret. My first reaction was that a learner that gets worse with more true data is broken, and that any sensible learner must be monotone in data. That turns out to be one of a family of properties we quietly assume of learners, and most of them are statements about one question: how far should a single observation move the learner?

This post goes through six of them. For each, there is a learner that has the property by construction, a learner we actually use that does not, a small interactive example of the failure, and the fix.

In short:
- **The ideal** is exact Bayesian updating in a world that does not change. It moves by exactly the information an observation carries, so it has the first five properties below without trying.
- **The learners we use** summarise data in ways that lose track of that information. UCB turns sample counts into exploration pressure, SGD's weights are not a sufficient summary of what it has seen, and a neural network's ability to keep fitting new data can wear out.
- **The fixes** mostly put the missing bookkeeping back: buffer the free data, carry the old posterior forward as a penalty, model drift explicitly, re-inject fresh weights.
- **The ideal has a blind spot.** An unchanging world is an assumption. When the world changes, perfect memory and order invariance become the problem, and none of the first five properties says anything about data from a different distribution.

### The ideal learner

A Bayesian learner holds a prior $p(\theta)$ over hypotheses and, after data $D$, the posterior

$$p(\theta \mid D) \propto p(D \mid \theta)\, p(\theta).$$

With independent observations, each one multiplies the posterior by its own likelihood $p(x_i \mid \theta)$. That single fact gives most of what follows: the posterior does not depend on the order of the multiplications, it is a complete summary of everything seen, and each observation moves it by the log of its likelihood ratio between hypotheses, which is a precise sense of "by what it is worth". Decisions made from the posterior maximise expected utility under the prior.

All of this assumes the model is right, including the assumption that the data come from one fixed distribution. Keep that in mind; it comes back in section 5.

### 1. More information should not hurt

**The property.** Giving the learner extra true data, for free, should not make it worse.

**Who has it.** A Bayes-optimal decision maker. It could always ignore the extra data, so its optimal expected utility with the data is at least its optimal expected utility without it (Good, 1967; Blackwell's comparison of experiments is the general form). Note the fine print: this holds *in expectation over the prior*, not necessarily on every fixed problem instance.

**Who breaks it.** UCB. For each arm it computes the empirical mean plus a bonus $\sqrt{2 \ln t / n_i}$, where $n_i$ counts the samples of arm $i$, and pulls the arm with the largest total. The bonus is the exploration incentive. Give UCB free samples of the best arm and that arm's bonus shrinks, so its index falls. The index of the best arm is the bar every other arm has to clear, so the worse arms clear it more often and get pulled more. Better information about the best arm produces more exploration of the bad ones. The paper proves this happens (its Theorem 1) and that it persists with noiseless rewards, which rules out bad luck in the samples as the cause.

Thompson Sampling, which samples a mean for each arm from its posterior and pulls the largest, does not have this problem in the same experiment: extra samples of the best arm concentrate its posterior around the true mean, which makes it more likely to be picked.

<figure class="lp-widget lp-bandit">
  <div class="lp-controls">
    <label>free samples of the best arm per round <input type="range" id="bd-extra" min="0" max="8" step="1" value="4"> <span data-for="bd-extra"></span></label>
    <label>gap between arms <input type="range" id="bd-gap" min="0.05" max="0.3" step="0.05" value="0.1"> <span data-for="bd-gap"></span></label>
    <label><input type="checkbox" id="bd-meta"> feed the free samples through META</label>
  </div>
  <canvas></canvas>
  <p class="lp-readout"></p>
  <figcaption>Two Bernoulli arms with means 0.5 + gap and 0.5. Dashed: no free samples. Solid: the chosen number of free samples of the better arm before every round. Mean cumulative regret over 150 runs, simulated in your browser.</figcaption>
</figure>

**The fix.** The paper's META wrapper holds free samples in a buffer per arm. It hands one to the learner only when the learner asks to pull that arm, in place of the pull, and only if that arm has not already consumed more free samples than any other arm. Under the design above, where only the best arm gets free samples, META passes on exactly one and blocks the rest, which restores UCB's original behaviour (tick the box). The paper proves this makes any learner that does better than uniform random play monotone in free data. The price is that META also withholds samples Thompson Sampling would have used well.

The same failure exists without decisions. In supervised learning, empirical risk minimisation can have expected risk that goes *up* with sample size on some problems (Loog, Viering and Mey, 2019), and sample-wise double descent is a well-known case. Monotonicity is a property of the learner, not of data.

### 2. One observation should move the learner by what it is worth

**The property.** This one is usually stated as *stability*: replacing one training point should change the learner's output only a little. The strong version, uniform stability (Bousquet and Elisseeff, 2002), bounds the change in loss at every test point, for every dataset, by some $\beta$, and then the gap between training and test error is about $\beta$. Ridge regression has $\beta \sim 1/(\lambda n)$.

**Where the strong version is wrong.** Learning a threshold on $[0, 1]$: points to the right of $\theta^\ast$ are labelled 1, points to the left 0. A single counterexample, one point on the wrong side of your current threshold, should move the threshold. Uniform stability forbids exactly that. Yet thresholds are easy to learn, so uniform stability is a sufficient condition for generalisation, not something learning needs.

What learning does need is the weak version. Shalev-Shwartz, Shamir, Srebro and Sridharan (2010) show that a problem is learnable exactly when it can be learned by an (asymptotic) empirical risk minimiser that is stable *on average*: in expectation over which point is replaced and over the draw of the data. The threshold example shows why that allows counterexamples. After $n$ uniform samples, $\theta^\ast$ is pinned between the largest negative and the smallest positive seen so far, a gap of expected width about $2/n$. A new point changes the hypothesis only if it lands in the gap, which has probability about $2/n$, and then the risk changes by at most the width of the gap. The expected change is of order $1/n^2$. More generally, a counterexample can only change the risk by the probability mass of the region it reveals, and that mass is also the probability of drawing it. Counterexamples that matter are common, so you meet them early; rare ones matter little.

**Per-point reliability.** The decisive point does not need noiseless data. Suppose each label $y_i$ arrives with a known flip probability $\varepsilon_i$. Then, for the threshold, the likelihood of a label is $1 - \varepsilon_i$ if it agrees with $\theta$ and $\varepsilon_i$ if not, and the label carries $\log\frac{1 - \varepsilon_i}{\varepsilon_i}$ nats of evidence about which side of $x_i$ the threshold lies. A label with $\varepsilon = 0.3$ carries 0.85 nats, one with $\varepsilon = 0.001$ carries 6.9, and $\varepsilon = 0$ is a hard constraint. Below, 30 labels from a noisy crowd and one more label whose reliability you choose.

<figure class="lp-widget lp-threshold">
  <div class="lp-controls">
    <label>crowd size <input type="range" id="th-n" min="5" max="200" step="5" value="30"> <span data-for="th-n"></span></label>
    <label>crowd flip prob. <input type="range" id="th-epsc" min="0.05" max="0.45" step="0.05" value="0.3"> <span data-for="th-epsc"></span></label>
    <label>★ position <input type="range" id="th-xs" min="0.02" max="0.98" step="0.01" value="0.62"> <span data-for="th-xs"></span></label>
    <label>★ flip prob. <input type="range" id="th-epss" min="-4" max="-0.31" step="0.01" value="-3" data-fmt="pow10"> <span data-for="th-epss"></span></label>
    <button id="th-new">new crowd</button>
  </div>
  <canvas></canvas>
  <canvas></canvas>
  <p class="lp-readout"></p>
  <figcaption>Top: the crowd's labels (grey) and the extra label ★, which always tells the truth about its side of θ but is believed only to the stated flip probability. Bottom: the exact posterior over θ with a uniform prior, without and with ★.</figcaption>
</figure>

The learner's sensitivity to one point is set by that point's reliability relative to the rest. For weighted learners the stability constant scales roughly with the largest share of total weight any one point holds, so a dominant, reliable point makes the learner unstable with respect to that point, which is what we want. A better statement of the property than "stable" is the title of this section.

At the other extreme sits differential privacy, which requires that changing any one record changes the distribution of the output by at most a factor $e^{\epsilon}$. A privately learnable class must have finite Littlestone dimension (Alon, Livni, Malliaris and Moran, 2019), and thresholds over an infinite domain do not, so they cannot be learned privately. A learner forbidden from reacting to a single decisive observation cannot learn some things at all.

### 3. The order of the data should not matter

**The property.** If the observations are exchangeable, their order carries no information, so a learner fed the same data in a different order should end up in the same place.

**Who has it.** Sequential Bayesian updating: the posterior is a product of likelihoods, and multiplication commutes. Full-batch empirical risk minimisation has it too, since it sees all the data at once.

**Who breaks it.** One pass of SGD with a constant step size. Each step moves the weights towards the current point and partly away from what earlier points said, so later points count for more. Below, the same 40 points from a line, presented in 30 random orders.

<figure class="lp-widget lp-order">
  <div class="lp-controls">
    <label>SGD step size <input type="range" id="or-lr" min="-2" max="-0.4" step="0.05" value="-1" data-fmt="pow10"> <span data-for="or-lr"></span></label>
    <label>passes over the data <input type="range" id="or-passes" min="1" max="30" step="1" value="1"> <span data-for="or-passes"></span></label>
    <button id="or-shuffle">30 new orders</button>
  </div>
  <canvas></canvas>
  <p class="lp-readout"></p>
  <figcaption>Fitting y = a x + b to the same 40 noisy points. Each orange dot is where SGD ends for one order of the data; each blue dot is where sequential Bayesian updating (Gaussian prior, known noise) ends for the same order. All 30 blue dots coincide.</figcaption>
</figure>

**The fix.** A decaying step size or many passes make SGD converge, and the order stops mattering in the limit. Small step sizes shrink the spread too, at the cost of not getting far from the starting point in one pass (try $10^{-2}$).

Order invariance is only right when the data really are exchangeable. If the world drifts, recent data *should* count for more, and the property becomes the problem. That is section 5.

### 4. Learning something new should not erase what was learned

**The property.** After learning task A and then task B, the learner should still do task A, at least when one hypothesis can do both.

**Who has it.** The Bayesian learner, because the posterior after A is a complete summary of A's data and becomes the prior for B. Learning B multiplies in B's likelihood; nothing about A is lost.

**Who breaks it.** Gradient descent on the weights, task after task. The weights after A are a point, not a summary of what A's data said about which directions matter, so training on B is free to move along directions that A cares about. This is catastrophic forgetting (McCloskey and Cohen, 1989). It does not need a lack of capacity: in the example below the two tasks are solved exactly by the same weights $w^\ast$.

<figure class="lp-widget lp-forget">
  <div class="lp-controls">
    <label>angle between what the tasks constrain <input type="range" id="fg-phi" min="5" max="90" step="5" value="25"> <span data-for="fg-phi"></span>°</label>
    <label>steps on task B <input type="range" id="fg-steps" min="0" max="80" step="1" value="60"> <span data-for="fg-steps"></span></label>
  </div>
  <canvas></canvas>
  <canvas></canvas>
  <p class="lp-readout"></p>
  <figcaption>Two weights, two tasks. Each task's loss depends on one direction of w only, so its minimisers form a line (solid) with level sets either side (dotted); the lines cross at ★, which solves both tasks. Grey: gradient descent on A from the black dot. Red: then gradient descent on B. Green: then gradient descent on B plus A's quadratic penalty (EWC). Bottom: the losses over the whole run; the dotted vertical line is the switch from A to B.</figcaption>
</figure>

Plain gradient descent on B moves along the one direction B cares about until B is solved, and lands wherever that line meets B's valley, which is off A's valley unless the two directions are perpendicular. The loss on A it ends with is $\frac{1}{2}(\cos\varphi \sin\varphi\, \lvert w_A - w^\ast \rvert)^2$ for angle $\varphi$: nothing at 90°, the most at 45°, and little at small angles, where the two valleys nearly coincide.

**The fix.** Elastic weight consolidation (Kirkpatrick et al., 2017) adds $\frac{1}{2}(w - w_A)^\top F_A (w - w_A)$ to the loss on B, where $F_A$ is the Fisher information of task A. That penalty is the log of a Gaussian (Laplace) approximation of the posterior after A, so EWC is the Bayesian update with an approximate posterior. In this example the losses are quadratic, the approximation is exact, and EWC goes to ★. In a neural network the Fisher is approximated, usually by its diagonal, and EWC forgets more. The other standard fix, replaying stored data from A, keeps the data itself rather than a summary of it.

### 5. Learning should not make the learner worse at learning

**The property.** Plasticity: after a long history, the learner should still be able to learn something new.

This one can fail in two ways, one by design and one by accident.

**By design.** The Bayesian learner of the previous sections assumes the world never changes, and draws the logical conclusion: after $t$ observations, observation $t+1$ is one part in $t+1$ of the evidence. Estimating a mean, it keeps the running average, with step size $1/t$. If the mean then changes, the running average takes about as long to forget the past as it spent learning it. The fix is to tell the model that the world drifts. A Kalman filter that assumes the mean moves with variance $q$ per step settles at a constant step size, so it never stops being able to learn. The cost is that it never stops being noisy either.

<figure class="lp-widget lp-track">
  <div class="lp-controls">
    <label>assumed drift q <input type="range" id="pl-q" min="-6" max="0" step="0.1" value="-2.5" data-fmt="pow10"> <span data-for="pl-q"></span></label>
  </div>
  <canvas></canvas>
  <p class="lp-readout"></p>
  <figcaption>Noisy observations (grey) of a mean that jumps from 0 to 2 at t = 200. Blue: the running average, which is the Bayesian estimate if the mean never changes. Orange: a Kalman filter that assumes random-walk drift with variance q per step. One run is drawn; the errors in the readout average 200 runs.</figcaption>
</figure>

Slide q down and the Kalman filter becomes the running average: best while the world holds still, stuck after the jump. Slide it up and it reacts within a few steps but is noisier before the jump. This is the stability–plasticity dilemma (Grossberg's term) in its simplest form. Note what the fix gives up: a learner that discounts old data breaks order invariance (section 3) and forgets on purpose (section 4). Those properties were right for a world that holds still, and wrong for one that does not.

**By accident.** Neural networks can lose plasticity even when nothing about the model says they should. Below, a two-hidden-layer ReLU network (32 units per layer) gets a stream of 150 tasks. The inputs stay the same, each task draws new random targets, and the network gets 150 Adam steps per task to fit them. Every task is equally hard, so a learner that keeps its plasticity should do as well on the last task as on the first.

<figure class="lp-widget lp-net" data-src="{{ site.baseurl }}/assets/learner-properties/plasticity.json">
  <canvas></canvas>
  <canvas></canvas>
  <p class="lp-readout"></p>
  <figcaption>Top: training loss at the end of each task (a fresh draw of random targets with variance 1, so predicting zero scores about 1). Bottom: fraction of hidden units that output zero on every input. Lines are means over 5 seeds, bands the range. Red keeps training the same network; green shrinks the weights towards a fresh initialisation, w ← 0.8 w + 0.2 w_fresh, at each task boundary; grey starts every task from a fresh network. Data from <a href="https://github.com/act65/act65.github.io/blob/master/code/learner-properties/plasticity.py">plasticity.py</a>.</figcaption>
</figure>

The network that keeps training fits the first tasks almost perfectly and, by the end, barely fits them at all. Over the same tasks about half of its hidden units die (0.52 over the last 10 tasks), and its weight norm grows from 14.9 after the first task to 47.3 after the last, against 15.0 for shrink and perturb (means over 5 seeds, printed by the script). Dead units, growing weights and a loss of curvature are among the mechanisms studied for this (Lyle et al., 2023; Dohare et al., 2024). The fixes re-inject some of what a fresh network has: shrink and perturb (Ash and Adams, 2020), which is the green line, or continual backpropagation, which re-initialises the least-used units (Dohare et al., 2024).

### 6. A small change in the data distribution should cost little

**The property.** A learner trained on distribution $P$ will be used on some $Q$ near $P$. Its risk should not jump when $Q$ moves a little. Generalisation itself is a case of this: training sees the empirical distribution of the sample, and the test is on $P$.

What "near" means has to be chosen, and each choice gives a different guarantee. One clean version uses the Wasserstein distance $W_1$, the average distance probability mass has to move to turn $P$ into $Q$. If the pointwise risk $g(x)$, the expected loss at input $x$, is $L$-Lipschitz, then (Kantorovich–Rubinstein duality)

$$R_Q \le R_P + L \cdot W_1(P, Q).$$

So the guarantee depends on how fast the loss can change with the input, not on how well the model fits $P$. Below, polynomials fitted to 20 noisy points from $[-1, 1]$, and tested on the same interval shifted right by $d$, so $W_1(P, Q) = d$.

<figure class="lp-widget lp-shift">
  <div class="lp-controls">
    <label>polynomial degree <input type="range" id="sh-deg" min="1" max="6" step="1" value="3"> <span data-for="sh-deg"></span></label>
    <label>shift d <input type="range" id="sh-d" min="0" max="1" step="0.025" value="0.5"> <span data-for="sh-d"></span></label>
  </div>
  <canvas></canvas>
  <canvas></canvas>
  <p class="lp-readout"></p>
  <figcaption>Top: 20 training points from y = sin(2.5x) plus noise, the true function (dashed) and a least-squares polynomial fit, with the training range P = U[−1, 1] (blue) and the test range Q = U[−1 + d, 1 + d] (orange). Bottom: the test risk under Q as the shift grows (solid, the dot is the current d), and the bound R_P + L·d with L measured on [−1, 1 + d] (dashed).</figcaption>
</figure>

Degrees 3 and 6 fit the training range about equally well (risk on $P$ of 0.027 and 0.030), and on $Q$ shifted by $d = 0.5$ their risks are 0.10 and 6.9. The bound sees the difference because it depends on the slope of the fit's error, which is much larger for degree 6 just past the edge of the data.

**The fixes.** Control the Lipschitz constant directly (smoothness penalties, spectral normalisation), or train for the worst case: distributionally robust optimisation minimises $\max_{Q} R_Q$ over all $Q$ within some distance of the training distribution (for example Sinha, Namkoong and Duchi, 2018). Other notions of "near" give other properties: contamination, where a fraction of the data is arbitrary, gives robust statistics and the breakdown point; a change in the input distribution with fixed labelling rule (covariate shift) is fixed by importance weighting; and domain adaptation bounds measure the shift by how well the hypothesis class can tell source from target (Ben-David et al., 2010).

The Bayesian learner has no special claim here. Its guarantees assume the model is right, and a shifted test distribution is exactly the case where the model is wrong.

### The six together

| Property | Has it by construction | Breaks it | Fix shown above |
|---|---|---|---|
| More information does not hurt | Bayes-optimal decisions (in expectation over the prior) | UCB given free samples | Buffer and balance them (META) |
| Moves by what an observation is worth | Bayes with a per-point likelihood | Treating every point alike; uniform stability | Weight each point by its reliability |
| Order does not matter | Sequential Bayes, full-batch ERM | One pass of constant-step SGD | Decaying steps, more passes |
| New learning does not erase old | Bayes: the posterior summarises everything | Gradient descent task after task | EWC (a Laplace posterior), replay |
| Stays able to learn | Bayes with a drift model (Kalman) | Bayes assuming no change; ReLU nets | Model drift; shrink and perturb |
| Small shift, small change in risk | Learners with a small Lipschitz constant | A flexible fit outside its data | Smoothness control, DRO |

The table hides the conflicts between them. The fix for plasticity, discounting old data, breaks order invariance and memory. The fix for forgetting, a strong prior from old tasks, reduces plasticity. Reacting fully to one decisive observation is the opposite of the stability that privacy requires. And the ideal learner gets the first five by assuming the world holds still, which is the one assumption that sections 5 and 6 are about dropping.

There are more properties of this kind than fit in one post: admissibility (no other learner is at least as good on every problem and better on one, and Stein's paradox shows the sample mean can fail it), equivariance (relabelling arms or rescaling rewards should not change behaviour, which UCB's fixed bonus does not satisfy), calibration, and coherence in the Dutch-book sense.

### References

- R. Krishnamurthy. On the Impact of Extra Information in Bandit Learning: More is Not Always Merrier. NeurIPS 2026.
- I. J. Good. On the principle of total evidence. *British Journal for the Philosophy of Science*, 1967.
- D. Blackwell. Equivalent comparisons of experiments. *Annals of Mathematical Statistics*, 1953.
- M. Loog, T. Viering, A. Mey. Minimizers of the empirical risk and risk monotonicity. NeurIPS 2019.
- O. Bousquet, A. Elisseeff. Stability and generalization. *JMLR*, 2002.
- S. Shalev-Shwartz, O. Shamir, N. Srebro, K. Sridharan. Learnability, stability and uniform convergence. *JMLR*, 2010.
- N. Alon, R. Livni, M. Malliaris, S. Moran. Private PAC learning implies finite Littlestone dimension. STOC 2019.
- M. McCloskey, N. J. Cohen. Catastrophic interference in connectionist networks: the sequential learning problem. *Psychology of Learning and Motivation*, 1989.
- J. Kirkpatrick et al. Overcoming catastrophic forgetting in neural networks. *PNAS*, 2017.
- C. Lyle et al. Understanding plasticity in neural networks. ICML 2023.
- S. Dohare et al. Loss of plasticity in deep continual learning. *Nature*, 2024.
- J. Ash, R. Adams. On warm-starting neural network training. NeurIPS 2020.
- A. Sinha, H. Namkoong, J. Duchi. Certifying some distributional robustness with principled adversarial training. ICLR 2018.
- S. Ben-David et al. A theory of learning from different domains. *Machine Learning*, 2010.

<script src="{{ site.baseurl }}/assets/learner-properties/plot.js"></script>
<script src="{{ site.baseurl }}/assets/learner-properties/bandit.js"></script>
<script src="{{ site.baseurl }}/assets/learner-properties/threshold.js"></script>
<script src="{{ site.baseurl }}/assets/learner-properties/order.js"></script>
<script src="{{ site.baseurl }}/assets/learner-properties/forgetting.js"></script>
<script src="{{ site.baseurl }}/assets/learner-properties/plasticity.js"></script>
<script src="{{ site.baseurl }}/assets/learner-properties/shift.js"></script>
