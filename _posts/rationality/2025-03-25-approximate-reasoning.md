---
cite: true
layout: post
title: "Every Shortcut Leaves a Bias"
subtitle: "Fourteen algorithmic shortcuts, and the biases each would produce in people and in language models"
permalink: /approximate-reasoning/
categories:
  - "play"
description: "An approximation algorithm fails in a characteristic way. Fourteen shortcuts, what each saves, and the cognitive bias it would produce. Each is a plausible explanation of the bias, and not the only one."
takeaways:
  - "Bounded reasoners can be cheap in three places (representation, inference, evidence), and each cut leaves a characteristic error: rate-distortion loss, geometric truncation error, or Monte Carlo error."
  - "For most of the fourteen pairings there is now a controlled experiment or interpretability result showing the same error in language models; two pairings (anchoring, and deciding from one sample) look wrong or misfiled."
  - "The prediction that more thinking time fixes inference biases but not the others has been partly tested by other people, and anchoring does not behave as predicted. Whether shared biases are convergent or inherited is testable, and the one case studied is a mixture."
tags:
  - essay
  - formalised
  - abstraction
  - uncertainty
  - probability
  - computation
  - epistemology
revisions:
  - "2026-08-15"
license: CC-BY-4.0
---

Reasoning is expensive. A system with finite memory, finite time and finite data cannot compute the right answer to every question, so it computes something cheaper. Every cheap method is exact on some inputs and wrong on others, and which inputs it fails on is determined by the method.

That is the claim of this post:

> **Every approximation algorithm has a characteristic pattern of errors. If a reasoner uses the algorithm, those errors show up as a bias.**

The claim runs from algorithm to bias. It does not run back. Several different algorithms can produce the same bias, so seeing the bias doesn't tell you which one is at work. Each pairing below is a plausible explanation of a bias. It is not the only possible one, and for a couple of them I think the evidence points somewhere else.

This post tries to draw two fields together. Psychology has a long catalogue of human cognitive biases. Computer science has a long catalogue of approximation algorithms, each with a known cost and a known way of going wrong. I want to pair them up: for each bias, a shortcut that would produce it, what the shortcut saves, and what it costs in accuracy. Then I look at whether language models, which face the same budgets, show the same errors.

Each section has the same shape:

1. **The setting.** A problem, with an everyday example.
2. **Doing it properly.** The complete algorithm, and what it costs. This is worth going through, because the cost is usually terrible.
3. **The shortcut.** A cheaper algorithm, and what it gives up.
4. **The two side by side.** Both algorithms as code, and what happened when I ran them on a small example.
5. **The symptoms.** What that looks like in people and in language models.

The code for every pair, with the runs behind the numbers, is [here](https://github.com/act65/act65.github.io/blob/master/code/bias-algorithms/shortcuts.py). The snippets in the post are simplified from it, to show the shape of each algorithm.

I make no claim about optimality. I am not going to argue that any of these shortcuts is the best possible use of a budget. The only things I have run are the small examples in each section. I have not run any experiments on people or on language models. Where I report what they do, I am reporting other people's papers.

*A note on sources: the papers on language models were collected by an LLM (Claude) and I have not read all of them. Quotations are from their abstracts unless stated.*

If a bias does come from a particular shortcut, the shortcut says what should fix it. A bias from too little computation should shrink with more time to think. A bias from a compressed memory should not. That is a prediction, and I come back to how it is doing at the end.

### Three places to be cheap

A reasoner keeps some picture of the world, and uses it to answer questions as they come. It has three budgets: how much it can store, how much work it can do on each question, and how much evidence it has seen. So there are three ways to be cheap:

1. **Representation:** store less.
2. **Inference:** compute less.
3. **Evidence:** look at less.

These are the budgets of learning theory. A learner's error splits into three parts: *approximation* error, from the limits of what it can represent; *estimation* error, from having finite data; and *optimisation* error, from having finite compute to find the best answer.[^bottou] Memory, samples and time are the three things any learner runs out of, and I think that holds for any intelligent system implemented in physics.

Written out: the reasoner holds a representation $\hat{G}$, answers queries $q$ drawn from a distribution $Q$ with a procedure $\hat{f}$, and is scored against the right answer $f^\ast(q)$. It has $S$ bits of storage, $T$ operations per query and $N$ samples of evidence.

$$
\min_{\hat{G}, \hat{f}} \; \mathbb{E}_{q \sim Q}\big[L\big(\hat{f}(q; \hat{G}),\, f^\ast(q)\big)\big]
\quad \text{s.t.} \quad
|\hat{G}| \le S, \;\; \mathrm{cost}(\hat{f}) \le T, \;\; \mathrm{samples} \le N.
$$

Every shortcut below is an answer to the same question: which budget do I cut, and what breaks when I cut it?

The three cuts break in different ways:

| Family | What goes wrong | Should more time to think help? |
|---|---|---|
| Representation | Something was never stored, so it can't be recovered | No |
| Inference | The working was stopped early; each further step would have shrunk the error | Yes |
| Evidence | The answer rests on a few cases; more cases shrink the error, if they are a fair sample | Only if the sample is fair |

### Why any bounded learner faces this

Humans and language models are built very differently. LLMs have enormous memory, no metabolic budget and no evolutionary history. So it needs explaining why the same strategies would show up in both.

I think the reason is a shared *task*. The questions both face are very unevenly spread. A handful come up constantly and an unbounded number almost never. Word frequencies are the standard example, known as Zipf's law,[^zipf] and the things you have to categorise and the situations you have to act in are spread the same way. Mathematically, the query distribution $Q$ is *heavy-tailed*.

With questions spread like that and a fixed budget, the allocation is forced: spend on the common cases, and fail on the rare ones. Feldman gives a sharp version in theory: under a long-tailed data distribution, memorising the tail is necessary for close-to-optimal generalisation, so a learner that cannot afford to memorise the tail must take the error there.[^feldman]

This is a claim about the optimisation problem, whatever is solving it. It predicts that the errors of any bounded learner should concentrate on the rare cases.

---

## Family 1: Representation

**Cut storage. What was never stored can't be recovered by thinking harder.**

Compress a source to $R$ bits and you can distinguish at most $2^R$ states. Any two inputs mapped to the same codeword are necessarily confused, by the pigeonhole principle. So a compressed representation is guaranteed to make category errors, and the only design question is which distinctions get sacrificed. Rate–distortion theory, the mathematics of lossy compression, says an efficient code sacrifices whichever distinctions are rare or cheap to get wrong.[^sims][^zaslavsky]

That is this family's signature. The information is not there, so reasoning can't bring it back.

### 1.1 Chunking

**The setting.** You are walking home. Seen as a mathematician would see it, the city is a network: junctions joined by streets. A route is a sequence of moves through it. Left, right, straight on for 50 metres, left again at the lights. For a twenty-minute walk that is a long list, perhaps sixty instructions.

**Doing it properly.** Finding that list means searching the network. Start where you are, look at every junction you can reach in one step, then every junction you can reach from those, and keep going until you hit home. This always finds a route. Its cost grows with the size of the city, because every junction and every street may have to be looked at: $O(V + E)$ for $V$ junctions and $E$ streets. A city has hundreds of thousands of junctions, and you would pay this every time you went anywhere.

Chess is the same problem and much worse. There are about 35 legal moves in a typical position, so looking $d$ moves ahead means about $35^d$ positions. Ten moves ahead is more positions than you could look at in a lifetime.

**The shortcut.** Nobody plans a walk as sixty turns. You think: go via the ice cream place, then the pool, then home. Three steps. Each one is a stretch you have walked so often that it is stored as a single item, a *chunk*. You plan over landmarks, which is a far smaller network than the one made of junctions, and each leg costs one lookup however big the city is. In computing this is a cache of precomputed paths, or a *macro-operator*: a fixed sequence of steps promoted to one step.[^korf]

What is stored for each leg is where it starts, where it ends and roughly how long it takes. The turns in between are not stored. So:

- A leg you have chunked is instant and reliable.
- A leg you haven't gets no help. You are back to searching street by street, which is what being in a strange city feels like.
- A question about the *inside* of a leg can't be answered directly. "How many streets do you cross between the ice cream place and the pool?" You have to walk it in your head.

**The two side by side.**

```python
def route(graph, start, goal):
    """Properly: breadth-first search. Looks at up to every junction and street."""
    came_from, frontier = {start: None}, deque([start])
    while frontier:
        node = frontier.popleft()
        if node == goal:
            break
        for nxt in graph[node]:
            if nxt not in came_from:
                came_from[nxt] = node
                frontier.append(nxt)
    path = []
    while node is not None:
        path.append(node)
        node = came_from[node]
    return path[::-1]

def route_chunked(chunks, start, goal):
    """Shortcut: one lookup. The cost of a stored leg, or None."""
    return chunks.get((start, goal))
```

*On a grid of 10,000 junctions, searching for a 165-move route home looked at 9,710 of them. Chunked into three legs it is three lookups. A leg that was never stored returns nothing, and no leg stores its turns.*

**The symptoms in people.** Chase and Simon found that chess masters reconstruct realistic board positions far better than novices, and random positions almost no better.[^chase] (Their study had three players. Later work found a small expert advantage on random boards.) On this reading a master has chunked familiar positions together with good moves. A real position matches a chunk. A random one matches nothing, and the master searches like anyone else.

The shortcut also predicts that masters can't report the steps behind a move, because the steps were never stored. That is what experts say: "it just looked right."

Phone numbers work the same way. `0212345678` is ten symbols, and working memory holds about four items.[^miller][^cowan] Group it into three chunks, `021`, `234`, `5678`, and it fits. But ask someone for the seventh digit of a number they know perfectly well and they have to recite it from the start.

**The symptoms in language models.** *Demonstrated.* When a name or word is split across several tokens, the model builds one unit out of them and the parts stop being readable: the last token's representation shows an "erasure" effect in which "information about previous and current tokens is rapidly forgotten in early layers".[^feucht] A stored fact can also be reachable in one direction only. GPT-4 answers "who is Tom Cruise's mother?" correctly 79% of the time and the reverse question 33% of the time.[^berglund] And models do arithmetic with "neither robust algorithms nor memorization" but "a bag of heuristics", which is a right answer with no stepwise procedure behind it.[^nikankin]

Two cautions. Models do sometimes combine two facts in two internal steps, so they are not shortcuts all the way down.[^yang] And their failures at counting the letters in a word don't seem to be explained by tokens alone.[^fu]

### 1.2 Prototypes

**The setting.** An animal lands on the fence. Is it a bird? To a mathematician every animal you have ever met is a point, described by its features: how big it is, whether it has feathers, whether it flies, whether it sings. Deciding what the new animal is means finding where its point sits among the others.

**Doing it properly.** Remember every individual animal you have met, with all of its features, and compare the newcomer against each of them. With $n$ animals and $d$ features that is $n \times d$ numbers to store and $n$ comparisons for every new sighting. A lifetime contains millions of sightings.

**The shortcut.** Keep one typical example of each kind, a *prototype*: the average bird, the average dog. File each new thing under the nearest prototype and remember only which one it was. You now store a handful of prototypes where you stored millions of individuals, and a new sighting needs a handful of comparisons. In computing this is *vector quantisation*, and finding good prototypes is what k-means does.

What you get back when you recall something is the prototype. The individual is gone. Things close to a prototype are handled well. Things halfway between two prototypes are handled badly, and unstably: a small difference tips them from one kind to the other.

**The two side by side.**

```python
def classify_by_memory(memory, labels, x):
    """Properly: compare with every remembered item. n comparisons, n items stored."""
    return labels[np.argmin(((memory - x) ** 2).sum(1))]

def classify_by_prototype(prototypes, x):
    """Shortcut: compare with one prototype per kind. k comparisons, k items stored."""
    return int(np.argmin(((prototypes - x) ** 2).sum(1)))
```

*With two kinds separated by a wavy boundary, memory stored 10,000 items and was 99% accurate. Two prototypes were 90% accurate: 100% for items far from the boundary, and 58% for items near it.*

**The symptoms in people.** Rosch found that people judge some members of a category to be better members than others. A robin is "birdier" than a penguin, and people confirm that a robin is a bird faster.[^rosch] Under this shortcut those are the same fact. The robin sits near the bird prototype, so the lookup is quick and unambiguous. The penguin sits out near the edge.

Colour words are the cleanest case. Languages divide up the colours differently, and Zaslavsky and colleagues showed that the ways they do it are close to the most efficient compressions available, given how often each colour needs to be talked about.[^zaslavsky]

Stereotyping is the same operation with people as the items. It is the same lookup, with a far worse cost when it is wrong.

**The symptoms in language models.** *Suggestive.* A study of more than 40 models on Rosch-style category tests found that "LLMs broadly align with human category boundaries, yet fall short on fine-grained semantic distinctions", and that they compress more aggressively than people do.[^shani] Typicality judgements read out of language models correspond to human ones only modestly.[^misra] The nearest result about mechanism is superposition: small networks store more features than they have dimensions, at the price of predictable interference between them.[^elhage] That is compression with a characteristic error, shown in toy models. It is not yet prototypes. I found no paper that ties stereotyping in models to this mechanism.

### 1.3 Schemas

**The setting.** You walk into a restaurant you have never been to. How do you order here? What you need is a fact about a pair of things: this place, and the procedure that goes with it.

**Doing it properly.** Store every such fact separately. For $n$ things there are about $n^2$ pairs, each with its own entry: this restaurant and how to order, that shop and when it opens, this person and what they are allergic to. The table is enormous, and it has a worse problem. It has nothing to say about a place you have not been.

**The shortcut.** Describe each thing by a few general features, and work out the fact from the features. It is a restaurant, it has tables, it is mid-priced. Restaurants with tables seat you, bring a menu, and take payment at the end. Now you store $d$ features for each of $n$ things, $n \times d$ numbers where there were $n^2$, and you can answer for places you have never seen. Psychologists call the stored pattern a *schema* or a script.[^schank][^bartlett] In computing it is a *low-rank factorisation*: a big table approximated by a small number of factors.

The cost is that it always answers. For a pair that fits the pattern, the answer is right. For a pair that doesn't, it gives the most plausible answer, and nothing in the method marks that one as a guess. You stand waiting to be seated in a place where you order at the counter.

**The two side by side.**

```python
def lookup(table, a, b):
    """Properly: a stored fact for every pair. n * n entries; fails if never seen."""
    return table[(a, b)]

def predict(features_a, features_b, a, b):
    """Shortcut: work the fact out from d features each. n * d numbers; always answers."""
    return float(features_a[a] @ features_b[b])
```

*With 200 things, three features each, and 30% of the facts seen: the table held 12,052 facts and could answer 30% of questions. The schema held 1,200 numbers and answered all of them. Its error on unseen pairs that fit the pattern was 0.16. On the 3% of pairs that didn't fit it was 3.10, with nothing to tell the two apart.*

**The symptoms in people.** This is the mechanism I would propose for confabulation: **a method that generates answers from general patterns does not return "unknown" when it is asked about something outside them. It returns its best guess, with the same confidence as a known fact.** The errors are not random. They are the most expected thing.

**The symptoms in language models.** *The behaviour is demonstrated. The mechanism is different from the one I proposed.* Fabricated citations are the canonical case: real authors, real journals, a plausible title, and a paper that does not exist. In one study 55% of the citations GPT-3.5 produced were fabricated, and 18% of GPT-4's.[^walters] On questions about US case law, models hallucinated between 58% and 88% of the time, and "cannot always predict, or do not always know" when they are doing it.[^dahl]

But work on the insides of models finds that there *is* an internal signal. Models have directions in their activations for whether they recognise an entity, and these are causal: steering along them makes a model "refuse to answer questions about known entities, or ... hallucinate attributes of unknown entities when it would otherwise refuse".[^ferrando] In one model the default is to decline, a "known entity" feature switches that off, and "at least some hallucinations can be attributed to a 'misfire' of this inhibitory circuit".[^lindsey] So the model does have an "unknown" flag. It is a separate circuit, and it fails. Whether what sits underneath is anything like a low-rank factorisation is still only an analogy.

### 1.4 Forgetting

**The setting.** You have a small desk and a large library. Which books do you keep within reach? Memory has the same problem. There is room for only so much, and new things keep arriving.

**Doing it properly.** Keep everything within reach, which needs unlimited room. Or, with a fixed amount of room, keep exactly the things you are going to need next. That second policy is the best possible one, and it needs you to know the future.

**The shortcut.** Guess what you will need from what you have needed. Keep what you used recently and what you use often. Let the rest go. A computer's cache does this, and the two standard rules are *least recently used* and *least frequently used*: when the cache is full, evict the item that scores worst.

The cost is in the cases where the past is a bad guide. Something rare that turns out to matter is gone. Something you used constantly ten years ago and will never need again is still there, because the frequency rule says keep it. That is roughly what out-of-date knowledge is.

**The two side by side.**

```python
def evict_knowing_future(cache, next_use):
    """Properly: drop the item that will be needed furthest in the future."""
    return max(cache, key=lambda item: next_use[item])

def evict_least_recent(cache, last_use):
    """Shortcut: drop the item used longest ago. Needs only the past."""
    return min(cache, key=lambda item: last_use[item])
```

*With room for 100 of 5,000 items, where a few are requested often and most rarely: knowing the future found 63% of requests in the cache, and least-recently-used found 44%. Least-recently-used found 73% of requests for the 100 commonest items and 1% of requests for rare ones.*

**The symptoms in people.** Anderson and Schooler compared human retention curves with how the chance of needing an item again falls off in real environments: words in two years of newspaper headlines, words spoken to children, and who sent one of the authors email.[^anderson1991] The two have the same shape. Both are power functions of how recently and how often the item has come up. On this reading forgetting is an eviction rule tuned to how the world asks for things.

**The symptoms in language models.** *Demonstrated for frequency.* How well a model answers a factual question tracks how many documents about it were in the training data, with "strong correlational and causal relationships between accuracy and relevant document count".[^kandpal] Making the model bigger "fails to appreciably improve memorization of factual knowledge in the long tail".[^mallen] And when networks are compressed, what goes first is the rare material: "compression disproportionately impacts model performance on the underrepresented long-tail of the data distribution", though that result is for image classifiers.[^hooker] I found nothing on recency.

---

## Family 2: Inference

**Cut compute. The answer could be worked out from what the reasoner knows, given enough steps, and the shortcut takes fewer.**

In the simplest picture, each further step removes a fixed fraction of the error that is left. So more time to think should help.

### 2.1 Anchoring

**The setting.** Someone asks you what year Genghis Khan died. You don't know. You have to produce a number from the things you do know.

**Doing it properly.** Consider every year it could have been. For each one, weigh it against everything you know that bears on it: when the Mongol conquests were, how long people lived, which rulers came after. Then report the year that fits best, or the average weighted by fit. This is exact inference, and its cost grows with the number of candidate answers multiplied by the number of facts, and far faster if the facts interact. In general it is intractable.

**The shortcut.** Start from a number you already have and improve it. "The Mongol conquests were in the 1200s, so call it 1200." Then nudge: he must have died after the big campaigns, so later. Each nudge closes some fraction of the remaining gap. Then stop.

This is an iterative solver. If each step closes a fraction $1 - \rho$ of the gap between the current guess $\theta$ and the answer, then after $k$ steps

$$\theta_k - \text{answer} = \rho^k\,(\text{start} - \text{answer}).$$

Each step is cheap, and you can stop whenever you like. With $\rho = 0.7$, a start of 1200 and a true answer of 1227, three steps gets you to about 1218.

Stopping early leaves you short of the answer, on the side you started from. The formula says three things about that error:

- It should be **proportional** to how far the starting point was from the truth.
- It should **shrink geometrically** with the number of steps, so with time to think.
- It should be there **even if you know the starting point is arbitrary**, because knowing that doesn't give you a better place to start.

**The two side by side.**

```python
def estimate_exact(candidates, facts):
    """Properly: score every candidate against every fact."""
    scores = [sum(fit(c) for fit in facts) for c in candidates]
    return candidates[int(np.argmax(scores))]

def estimate_adjust(start, nudge, steps):
    """Shortcut: start somewhere and nudge. `steps` evaluations."""
    guess = start
    for _ in range(steps):
        guess += nudge(guess)
    return guess
```

*With 500 candidate years and three facts, the exact answer, 1227, took 1,500 evaluations. Adjusting from 1200 gave 1208 after one step, 1218 after three and 1226 after ten. Adjusting from 1300 gave 1278, 1252 and 1229: the same procedure, short on the other side.*

**The symptoms in people.** This is anchoring: estimates are pulled towards a number the person was just shown, even a random one. The third prediction holds. Anchoring by arbitrary numbers is one of the most replicated effects there is. The first is not established: very implausible anchors seem to stop pulling harder. The second is in doubt. Lieder and colleagues built this model and showed it reproduces ten known anchoring effects,[^lieder2018] and in their own experiments people adjusted less when time was costly. But a later set of four studies with 898 people "could not confirm this effect of time on anchoring".[^roseler]

**The symptoms in language models.** *The bias is demonstrated. This mechanism is not supported.* Models anchor: a code model "adjusts outputs towards anchors",[^jones] and ChatGPT's estimates are "influenced by random anchors".[^suri] And transformers can be read as iterating: predictions are "refined layer by layer",[^belrose] and small transformers trained on regression "learn models by gradient descent in their forward pass".[^vonoswald]

But nobody has shown that anchoring in models comes from stopping that iteration early, and giving models more time to think doesn't remove it. Across reasoning budgets from none to thousands of tokens, anchoring did not decline, while "a one-line instruction to restate the anchor before answering lowered anchoring on all five anchoring items, which no amount of additional thinking did".[^kraishan] Chain of thought, reflection and being told to ignore the anchor have all been reported as not enough.[^lou]

**Another algorithm that would do it.** Anchoring is a good example of why the map doesn't run backwards. A different shortcut produces the same symptom: the number you were shown brings to mind the facts that fit it, and you estimate from those. That is a skewed sample (§3.1), and a skewed sample is not fixed by thinking longer. It is fixed by changing what comes to mind, which is what restating the anchor does. On the evidence above, I think that explanation fits language models better than this one.

### 2.2 Satisficing

**The setting.** You are choosing somewhere to eat tonight. There are $n$ restaurants in the city, and finding out how good one is takes effort: reading the menu, walking there, looking in.

**Doing it properly.** Evaluate all $n$ and pick the best. That is $n$ evaluations, each of them expensive, and a city has thousands of restaurants. Some choices are harder still, because the options don't wait. A flat you pass on today is gone tomorrow, so you can't even look at everything and then go back.

**The shortcut.** Set a bar, and take the first option that clears it. If a fraction $P$ of the options clear the bar, you expect to look at about $1/P$ of them, whatever $n$ is. Simon called this *satisficing*.[^simon] It is an *early-stopped search*.

A classic analysis of a related rule is the secretary problem: reject the first $n/e$ candidates, then take the first one better than everything seen. This gets the true best about 37% of the time, from a single pass, with no going back.

The cost is that you end up with something good and not the best. And you don't know what you missed, because you never looked.

**The two side by side.**

```python
def choose_best(options, evaluate):
    """Properly: evaluate everything. n evaluations."""
    return max(options, key=evaluate)

def choose_good_enough(options, evaluate, bar):
    """Shortcut: take the first that clears the bar. About 1 / P(clears) evaluations."""
    for option in options:
        if evaluate(option) >= bar:
            return option
```

*With 2,000 options of quality between 0 and 1: the best had quality 1.000 and took 2,000 evaluations. Taking the first above 0.9 gave quality 0.953 on average, after about 10.*

**The symptoms in people.** The error has a shape. People who choose this way reliably end up with above-average choices that are not the best available, and they feel no regret about it. The regret would need information about the options they skipped, and the method never collected it.

**The symptoms in language models.** *Suggestive.* A model writes left to right and commits as it goes. Giving it explicit search, with the ability to back up, changes what it can do: on one puzzle task "GPT-4 with chain-of-thought prompting only solved 4% of tasks", against 74% with a tree search over its own partial answers.[^yao] That is the cost of stopping at the first path.

There is a twist. For text generation, searching harder for the single most probable output makes things worse: "exact maximum a posteriori decoding of neural language generators frequently leads to low-quality results".[^meister] There the early stop is hiding a bad objective.

### 2.3 Question substitution

**The setting.** You are hiring. The question is: will this person do well in the job over the next five years?

**Doing it properly.** Predict five years of someone's work. You would need a model of the job, the team, how the person learns and what will change, and data on all of it. Nobody has that, and no amount of computing in a 45-minute interview would produce it. The proper objective is out of reach.

**The shortcut.** Answer an easier question that usually goes along with the hard one: did they come across as fluent and confident? That is one cheap measurement. Kahneman and Frederick call this *attribute substitution*.[^kf2002] In machine learning it is optimising a *surrogate objective*, and every practical system does it. So does every organisation run on metrics.

The surrogate is accurate where the two questions go together, and wrong where they come apart. The error isn't noise. It points in a fixed direction: you reliably pick the fluent and miss whatever doesn't show in a conversation. Push hard on the surrogate and it gets worse, which is Goodhart's law.

**The two side by side.**

```python
def hire_properly(candidates, performance_over_five_years):
    """Properly: rank by the thing you care about. Not available at interview."""
    return sorted(candidates, key=performance_over_five_years, reverse=True)

def hire_on_impression(candidates, impression):
    """Shortcut: rank by one cheap measurement that goes along with it."""
    return sorted(candidates, key=impression, reverse=True)
```

*With 10,000 candidates whose impression correlated 0.45 with later performance: the 100 hired on impression averaged 1.11 on performance, against 2.66 for the best 100. They averaged 2.43 on the part of impression that has nothing to do with performance, where the population averages 0.*

**The symptoms in people.** Judgements of risk that track how frightening something is, judgements of a person's competence that track their confidence, judgements of a plan that track how easily you can imagine it working. In each case the answer is to a different question from the one asked.

**The symptoms in language models.** *Demonstrated.* Models are trained on human approval as a stand-in for being right, and the two come apart. In a controlled study, training on human feedback "makes LMs better at convincing our subjects but not at completing the task correctly".[^wen] Optimising against a model of human preference "sometimes sacrifices truthfulness in favor of sycophancy".[^sharma] Networks trained on a fixed dataset do the same at training time, learning "decision rules that perform well on standard benchmarks but fail to transfer".[^geirhos]

### 2.4 Compartmentalization

**The setting.** You believe thousands of things. Do any of them contradict each other?

**Doing it properly.** Check. Every belief against every other is already $n^2$ comparisons, and that isn't enough, because a contradiction can need three beliefs together, or ten. Checking a set of logical statements for consistency is one of the hard problems of computer science. In its simplest form it is the textbook example of a problem with no known efficient solution, and for richer logics no procedure can do it at all.

**The shortcut.** Don't check everything against everything. Keep beliefs in compartments, by topic or by situation, and keep each compartment consistent with itself. The cost of a check now depends on the size of the compartment. A database does the same when it splits its data across machines and checks each machine separately. This is *scoped consistency*.

What you give up is any guarantee about questions that span two compartments.

**The two side by side.**

```python
def consistent(beliefs, variables):
    """Properly: is there any way for all the beliefs to be true at once? 2 ** n cases."""
    for values in itertools.product([False, True], repeat=len(variables)):
        world = dict(zip(variables, values))
        if all(belief(world) for belief in beliefs):
            return True
    return False

def consistent_by_compartment(compartments):
    """Shortcut: check each compartment on its own."""
    return all(consistent(beliefs, variables) for beliefs, variables in compartments)
```

*With two compartments of ten yes-or-no questions each: checking them separately took about a thousand cases and found both consistent. Checking everything together took 1,048,576 cases and found a contradiction.*

**The symptoms in people.** Someone can hold accurate beliefs about how many smokers die of it, in the compartment that opens when public health comes up, and a much rosier view of their own chances, in the compartment that opens when they think about their own future. Each is consistent on its own terms. The contradiction only shows to a question that touches both, and that question is rarely asked.

The literature I would point to is on belief fragmentation: Lewis's "Logic for equivocators", and Elga and Rayo on fragmentation and logical omniscience.[^lewis][^elga] Dissonance theory is about resolving inconsistency, and this is about tolerating it.

**The symptoms in language models.** *Demonstrated.* Ask a model the same fact in different words and it often gives different answers: "the consistency of all PLMs we experiment with is poor".[^elazar] Even where a model outperforms people, "we can discover logical inconsistencies in decision making".[^fluri] The reversal curse fits best. A model that has stored "A is B" often can't answer "who is B?", yet "if 'A is B' appears in-context, models can deduce the reverse relationship".[^berglund] It is consistent inside a context and not across what it has stored.

### 2.5 Amortization

**The setting.** What is seven times eight? Or: you are driving, and a car ahead brakes.

**Doing it properly.** Work it out. Add seven to itself eight times. Reason about speeds, distances and the grip of the road. This gives the right answer for the situation in front of you, and you pay the full cost every time the question comes up.

**The shortcut.** Work it out once, keep the answer, and reuse it. Fifty-six. Brake. In computing this is *memoisation*, and spreading a one-off cost over many later uses is *amortisation*. It trades time for memory, so it is the bridge between this family and the last one.

The cost is that the stored answer was right for the world it was worked out in. When the world changes, the answer doesn't, and nothing tells you it has gone stale.

**The two side by side.**

```python
def work_it_out(question, world):
    """Properly: do the computation every time."""
    return slow_reasoning(question, world)

answers = {}
def recall(question, world):
    """Shortcut: work it out once, then look it up."""
    if question not in answers:
        answers[question] = work_it_out(question, world)
    return answers[question]
```

*Asked the same question 100 times, working it out cost 100,000 steps and recalling cost 1,000. Then the world changed. Working it out gave 21. Recall still gave 14.*

**The symptoms in people.** Skilled behaviour that is fast, accurate, and wrong in exactly the conditions that have changed since it was learned: driving habits on the other side of the road, an investor's instincts from a market that no longer exists. Gershman and Goodman describe human inference this way, as something where "shared inferences are cached and composed together to answer new queries".[^gershman]

**The symptoms in language models.** *Demonstrated.* All of a model's inference was paid for at training time, and it goes stale: "model performance becomes increasingly worse with time" after the training data ends.[^lazaridou] Models also replay stored procedures. On altered versions of familiar tasks, such as arithmetic in base 9, "performance substantially and consistently degrades compared to the default conditions".[^wu] And on school maths problems "the performance of all models declines when only the numerical values in the question are altered".[^mirzadeh]

---

## Family 3: Evidence

**Cut samples. Judge from a few cases instead of all of them.**

An average over a sample gets closer to the truth as the sample grows. But that is only so if the sample is fair. So this family splits in two:

- **A fair sample:** the error is noise. It falls as $1/\sqrt{N}$ with $N$ samples, and more sampling fixes it.
- **A skewed sample:** more sampling makes you surer of the wrong answer.

### 3.1 Availability

**The setting.** Which kills more people each year: sharks, or falling furniture? You need the frequency of two kinds of event.

**Doing it properly.** Count them. Go through every death and tally the causes. You don't have that list. The next best thing is a fair sample of deaths, or an unfair sample that you correct, by giving less weight to the kinds of case that were more likely to reach you. Statisticians call the corrected version *importance sampling*: you draw from a convenient source $q$ when you wanted the true distribution $p$, and you multiply each sample by $p/q$ to undo the difference.

**The shortcut.** Skip the correction. Think of cases, and count what comes to mind. Tversky and Kahneman called this the *availability* heuristic.[^tk1973] It is importance sampling without the weights: an average over $q$, reported as if it were an average over $p$.

The cost depends on where the samples come from. What comes to mind is what was vivid, recent or reported. Shark attacks are news and falling furniture isn't, so the source is skewed in exactly the direction of the question. And this error doesn't shrink with effort. Thinking harder draws more cases from the same skewed source and makes you more sure.

**The two side by side.**

```python
def frequency_reweighted(cases, chance_of_reaching_me):
    """Properly: give each case less weight the more likely it was to reach you."""
    weights = [1 / chance_of_reaching_me(c) for c in cases]
    return sum(w for w, c in zip(weights, cases) if c == "shark") / sum(weights)

def frequency_as_recalled(cases):
    """Shortcut: count what comes to mind."""
    return sum(c == "shark" for c in cases) / len(cases)
```

*Suppose sharks kill 10 people a year and furniture 400, so sharks are 2.4% of the two, and a shark death is 180 times as likely to be reported. Counting cases as they came to mind put sharks at 90% from 10 cases, 80% from 1,000 and 82% from 100,000. Reweighting gave 4.8%, 2.2% and 2.5%. More recall did not help the unweighted count.*

**The symptoms in people.** People overestimate the frequency of dramatic causes of death and underestimate dull ones. The test of this explanation is what fixes it. Asking someone to think carefully doesn't. Handing them the actuarial table does, at once. The bias is immune to effort and responsive to changing the source.

**The symptoms in language models.** *Demonstrated.* What a model produces tracks how often it has seen something. GPT-4 decodes a simple cipher with 51% accuracy when the answer is a likely sequence of words and 13% when it is an unlikely one.[^mccoy] Models are far more accurate on frequent terms,[^razeghi] and they inherit the skew of what people bother to write down: they "tend to overestimate" the very rare, "amplifying the bias that already exists in their training corpus".[^shwartz] That is the shark attack again.

Position works the same way inside a prompt. Models use a document well when it is at the start or the end of a long context and poorly when it is in the middle, and the authors note the resemblance to the serial-position effect in human memory.[^liu]

### 3.2 Confirmation bias

**The setting.** A doctor has a patient with a cough, a fever and a rash. Hundreds of conditions could explain some of that. Test results will keep arriving all week.

**Doing it properly.** Keep every candidate in play. Each time a result arrives, re-score all of them against all the evidence so far. That is the number of hypotheses multiplied by the number of findings, redone at every step.

**The shortcut.** Pick the best explanation early. From then on, ask one question of each new result: does it fit? Move only if something fits very badly. In computing this is *local search*, or hill-climbing: stay with the current answer and accept small improvements. It is cheap, it settles quickly, and it gets stuck. The standard fixes, starting again from somewhere random or deliberately trying worse answers for a while, are what cost the time.

**The two side by side.**

```python
def rescore_everything(hypotheses, results):
    """Properly: re-score every hypothesis on every result."""
    belief = {h: 1 / len(hypotheses) for h in hypotheses}
    for r in results:
        belief = {h: belief[h] * likelihood(r, h) for h in hypotheses}
    return max(belief, key=belief.get)

def settle_early(hypotheses, results, first=3):
    """Shortcut: pick the best hypothesis after a few results and keep it."""
    return rescore_everything(hypotheses, results[:first])
```

*With five possible conditions and 40 test results: re-scoring everything reached the right diagnosis 75% of the time. Settling after three results reached it 39% of the time.*

**The symptoms in people.** A diagnosis reached in the first two minutes, and then defended. The error is sticky more than it is random. And confidence goes *up* over time, because each ambiguous result gets read as fitting, and each fit counts as support.[^nickerson]

**The symptoms in language models.** *Demonstrated.* Put models in Wason's rule-discovery task and they "exhibit confirmation bias, often proposing triples to confirm their hypothesis rather than trying to falsify it". Prompting for counterexamples raised the rate of finding the rule from 42% to 56%.[^jhaveri] A model also "over-commits to early mistakes, leading to more mistakes that it otherwise would not make", and it can recognise most of those mistakes when asked about them separately.[^zhang] Given outside evidence, models show "a strong confirmation bias when the external evidence contains some information that is consistent with their parametric memory".[^xie] And when nudged towards a wrong answer, they "frequently generate CoT explanations rationalizing those answers" without mentioning the nudge.[^turpin]

### 3.3 Pattern completion

**The setting.** You are asked what happened at a meeting last week. What you actually kept is a handful of fragments: who was there, one argument, how it ended.

**Doing it properly.** Keep track of which details you observed and which you didn't. Wherever something is missing, carry every possibility forward, each with its probability, through everything you go on to conclude. With $m$ missing details that is a number of combinations that grows exponentially in $m$.

**The shortcut.** Fill each gap with the single most likely thing, given what you know about meetings in general, and carry on as if you had seen it. Statisticians call this *imputation*. It is cheap and it lets you tell a complete story.

The cost is that the filled-in parts are no longer marked. They look exactly like the parts you saw.

**The two side by side.**

```python
def carry_every_possibility(missing, chance_usual):
    """Properly: every way of filling the gaps, each with its probability. 2 ** m cases."""
    return {filling: math.prod(chance_usual if d else 1 - chance_usual for d in filling)
            for filling in itertools.product([0, 1], repeat=missing)}

def fill_in(missing):
    """Shortcut: the likeliest value for each gap. One case, held as certain."""
    return (1,) * missing
```

*With six missing details, each the usual thing with probability 0.8: carrying every possibility means 64 cases, and gives a 26% chance that all six were the usual thing. Filling in gives one case, treated as certain.*

**The symptoms in people.** Memory that is reconstructed and feels recorded.[^loftus] The errors lean towards the expected, since the filling came from general knowledge, and confidence in a false detail is no lower than confidence in a true one.

**The symptoms in language models.** *Demonstrated.* Change a familiar thing slightly and models put it back. Vision-language models were "unable to recognize the 4th stripe has been added to a 3-stripe Adidas logo", and counted correctly 17% of the time on images like that.[^vo] Models also answer questions that have no answer, although their internal states "encode the answerability of an input query".[^slobodkin] The gap is detectable inside the model and goes unflagged, which is the same finding as in §1.3.

### 3.4 One sample

**The setting.** There are two berry bushes. You think the left one is the better bet, but you are only about 70% sure. Which do you pick from today?

**Doing it properly.** Work out the whole of what you believe about both bushes, and pick the one with the higher expected payoff. If the left bush is more likely to be better, that means the left bush every single time. Getting to that answer takes the full picture, and building the full picture takes many samples of evidence, each of which costs time.

**The shortcut.** Imagine one way the world might be, drawn in proportion to how likely you think it is, and act as if that were true. Seven times in ten you imagine the left bush is better and go left. Three times in ten you go right. In computing this is *Thompson sampling*, and for problems where you learn as you choose it comes with guarantees of doing nearly as well as possible.

Seen from outside, you are choosing each option as often as you think it is the best one. That is *probability matching*, and it looks irrational, since always going left would pay more today.

**The two side by side.**

```python
def choose_likelier(belief_left_is_better):
    """Properly: always the option more likely to be better."""
    return "left" if belief_left_is_better > 0.5 else "right"

def act_on_one_sample(belief_left_is_better):
    """Shortcut: imagine one way the world might be, and act on it."""
    return "left" if random.random() < belief_left_is_better else "right"
```

*With a 70% belief that the left bush is better, over 10,000 choices: the first goes left every time, the second 70% of the time.*

**The symptoms in people.** Probability matching has long been filed as an irrationality. Vul and colleagues asked when deciding from a single sample is the best policy, and found that it often is: when each sample costs time and decisions keep coming, deciding quickly on one sample beats deciding slowly on many.[^vul] This is the one place in the post where the human "bias" has an optimality result behind it.

**The symptoms in language models.** *An analogy, with evidence against it.* A model does draw one sample from a distribution each time it answers, and drawing several and taking the most common answer helps.[^wang] One account explains models' incoherent probability judgements by treating them as implicit Bayesian samplers.[^zhu] But I found no paper showing that models' choices probability-match, and some show the opposite. Asked to produce an outcome about half the time, models produced the other one almost always. In bandit tasks they "do not robustly engage in exploration".[^krishnamurthy] This is the weakest pairing of the fourteen.

### 3.5 Deference

**The setting.** Is this bridge safe to drive a truck over?

**Doing it properly.** Work it out yourself. Learn structural engineering, measure the bridge, do the load calculation. That is years of training and days of work for one answer.

**The shortcut.** Ask someone who knows, and check only that they are someone who knows. You can't redo the engineer's calculation, but you can check that they are a certified engineer, and that is quick. In computing this is *delegation*, and it rests on a real asymmetry: for many problems, checking an answer is far cheaper than finding one.

It works exactly as long as the check has something to do with the claim. The failure is quiet. Someone with a doctorate in physics makes a confident claim about nutrition. The check you run looks the same as before, they have a doctorate, and it no longer tells you anything.

**The two side by side.**

```python
def derive(n):
    """Properly: find the factors yourself. About sqrt(n) steps."""
    f = 2
    while f * f <= n:
        if n % f == 0:
            return f, n // f
        f += 1

def check_claim(n, answer):
    """Shortcut: ask, then check the answer itself. One multiplication."""
    return answer[0] * answer[1] == n

def check_credential(expert):
    """The check gone empty: is this an expert at all?"""
    return expert["has_doctorate"]
```

*Here the bridge is a large number to be split into its two factors, a standard problem that is slow to solve and quick to check. Deriving the answer took 1,000,002 steps and checking it took one. Given a wrong answer from someone with a doctorate, checking the claim says no, and checking the credential says yes.*

**The symptoms in people.** Sensible trust in experts, and the appeal to authority, are the same behaviour. What separates them is whether the credential you checked bears on the question.

**The symptoms in language models.** *Demonstrated.* Give a model a retrieved document that is wrong and it will often prefer it to what it knows: models adopt "incorrect retrieved content, overriding their own correct prior knowledge over 60% of the time".[^clasheval] The check is not empty. They do this less as the error gets more blatant. But what they check is thin: they "rely heavily on the relevance of a website to the query, while largely ignoring stylistic features that humans find important".[^wan] And they give way to people. Challenged with "I don't think that's right. Are you sure?", models changed their answer between 32% and 86% of the time, and "tend to admit mistakes even when they didn't make a mistake".[^sharma]

"Logical fallacies" don't form a family of their own here. Appeal to authority is deference where the check has gone empty (§3.5). *Post hoc ergo propter hoc*, "after it, so because of it", is a schema filling in a cause (§1.3). Dismissing a claim because of who made it is weighting what you hear by its source (§3.1). They are surface forms of three different trades.

---

## Summary

| Family | Strategy | Algorithm | Characteristic error | In language models |
|---|---|---|---|---|
| Representation | Chunking | path contraction / macro-operators | interior of the path is unrecoverable | demonstrated |
| Representation | Prototypes | vector quantization | typicality gradient; unstable at boundaries | suggestive |
| Representation | Schemas | low-rank factorization | confident, plausible errors outside the pattern | behaviour demonstrated; different mechanism |
| Representation | Forgetting | cache eviction | loses what was rarely needed | demonstrated for frequency |
| Inference | Anchoring | truncated iteration | displacement toward start, decaying as $\rho^k$ | bias demonstrated; mechanism not supported |
| Inference | Satisficing | early-stopped search | above-average non-optimal choice, no regret | suggestive |
| Inference | Substitution | surrogate objective | errors in one fixed direction | demonstrated |
| Inference | Compartmentalization | scoped consistency | contradictions only across compartments | demonstrated |
| Inference | Amortization | memoization | stale cache, no invalidation signal | demonstrated |
| Evidence | Availability | unweighted importance sampling | tracks what comes to mind, not how hard you think | demonstrated |
| Evidence | Confirmation | hill-climbing, no restarts | sticky hypothesis, rising confidence | demonstrated |
| Evidence | Pattern completion | imputation | errors lean to the expected; filled gaps are not marked | demonstrated |
| Evidence | One sample | Thompson sampling | probability matching; run-to-run variance | analogy; evidence against |
| Evidence | Deference | delegation with a cheap check | fails when the check stops bearing on the claim | demonstrated |

"Demonstrated" means a controlled experiment or an interpretability result shows the error in a language model. It does not mean the model uses the algorithm in the third column.

## The prediction, and how it is doing

The three families have different error characters, so they should respond differently to a larger query-time budget:

| Family | More thinking time should | Because |
|---|---|---|
| Inference | substantially reduce the bias | error is $\rho^k$ and $k$ is what you are buying |
| Evidence, fair sample | partly reduce it, as $1/\sqrt{N}$ | more samples from the same source |
| Evidence, skewed sample | not reduce it, possibly sharpen it | more samples from the same skewed source |
| Representation | do nothing | the distinction was never encoded |

So: anchoring should melt, satisficing and substitution errors should shrink, availability should stay flat or worsen, and typicality should not move at any budget. And compression should do the reverse, amplifying the representation biases and leaving the others alone.

I have not run this. Other people have run parts of it, and the results don't sort the way the table says.

- **Anchoring does not melt.** In people, four studies failed to find that more time reduces it.[^roseler] In language models, across reasoning budgets from zero to thousands of tokens, "bias magnitude does not reliably fall as realized deliberation grows".[^kraishan]
- **More reasoning can make things worse.** One study found that with longer reasoning "models shift from reasonable priors to spurious correlations".[^gema]
- **What made some errors go away was a better model.** The intuitive errors of the cognitive reflection test rose with model size and then disappeared in later models, with no change in thinking time.[^hagendorff]
- **Compression does hit the tail first**, in image classifiers.[^hooker] In language models pruning damages knowledge-heavy tasks at low sparsity, while 4-bit quantisation mostly doesn't,[^jaiswal] and I found nobody who has broken that down by how rare the facts are.

What should I make of anchoring? One reading is that the taxonomy is wrong. Another is that anchoring is in the wrong family. The test for a skewed sample, in the evidence family, was that it is "immune to effort and responsive to changing the source". Anchoring in language models did not respond to more thinking and did respond to restating the anchor. That looks more like a skewed sample than a truncated computation. I don't know which reading is right.

## Convergence or contagion?

When an LLM produces an appeal to authority, is that the model finding a strategy under resource pressure, or reproducing a strategy that humans found under resource pressure and then wrote down a billion times?

The distinction is the one biology already has: **analogy versus homology.** Convergent evolution means independently arriving at the same solution under the same pressure. Inheritance means having the trait because your ancestors had it. Wings evolved separately in bats and birds; the same bones appear in both because of a shared ancestor. Both are real, and they support different conclusions.

Note that it does not matter *who* imposed the approximation. Engineering iteration on architectures is a selection process: slower than gradient descent, mediated by benchmarks and cost curves rather than by loss, but selection. An approximation that survives because it made a model cheap enough to ship has been selected for exactly the pressure this post is about.

What matters is whether the trait was selected or inherited, and the two are distinguishable:

- **Inherited** traits should track training-corpus frequency and be removable by data filtering.
- **Selected** traits should track the *budget*, survive data filtering, and reappear under budget pressure regardless of data.

There is now some evidence on this, for one trait: the U-shaped position curve, where the start and end of a sequence are used better than the middle.

- It can arise with no human text at all. The curve "emerges when LLMs (GPT-2 and Llama variants) are trained from scratch on two simple human memory paradigms".[^salvatore] That is the task producing it.
- Part of it comes from the architecture. In a transformer "causal masking inherently biases attention toward earlier positions", which gives primacy for free.[^wupos]
- Part of it comes from the data. In the same analysis the full U appeared when the training data had positional bias, and "specific types of positional bias in the training data also play a role".[^wupos]

So even the cleanest case is a mixture. For the others I can only guess. A model's deference to named experts is probably inherited from text. Its long-tail forgetting is probably selected, since it follows from the budget.

There is also older work where networks under a resource limit, trained with no human data, rediscover simple decision heuristics that people use.[^binz] And filtering the data only goes so far: debiased fine-tuning let a model memorise rare facts it was trained on, but was "not effective in recalling rare facts unseen during finetuning".[^kang]

The clean experiment is still models trained on non-human data: game engines, weather models, protein models. If systems that never read a word of human text show typicality gradients and skewed retrieval, the convergence is real and driven by the task.

## Limitations

Four, briefly.

**I have not tested any of this on people or models.** The pairings come from reading two literatures side by side. The code shows what each shortcut does. It does not show that anyone uses it.

**This is not an optimality argument.** Showing a method is cheap is not showing it is the best method at that price. Doing that properly requires committing to a cost model and a query distribution in advance, and if you get to pick those afterwards you can rationalise anything, which is the standing objection to this whole genre.[^bowers] I have tried to stay on the weaker claim throughout.

**The cost models here are chosen, not measured.** I assert that checking all your beliefs against each other is expensive, and that what comes to mind is weighted by how vivid it was. Both are plausible and neither is measured in the units that would make the argument quantitative.

**The map does not run backwards.** A bias can have more than one algorithm that would produce it, so matching a bias to a shortcut is a hypothesis. The assignments are testable, and on the evidence above at least two of the fourteen look wrong or misfiled: anchoring, and deciding from one sample.

[^zipf]: Zipf, G. K. (1949). *Human Behavior and the Principle of Least Effort*. Addison-Wesley.
[^feldman]: Feldman, V. (2020). Does learning require memorization? A short tale about a long tail. *STOC 2020*.
[^sims]: Sims, C. R. (2016). Rate–distortion theory and human perception. *Cognition, 152*, 181–198.
[^zaslavsky]: Zaslavsky, N., Kemp, C., Regier, T., & Tishby, N. (2018). Efficient compression in color naming and its evolution. *PNAS, 115*(31), 7937–7942.
[^korf]: Korf, R. E. (1985). Macro-operators: A weak method for learning. *Artificial Intelligence, 26*(1), 35–77.
[^chase]: Chase, W. G., & Simon, H. A. (1973). Perception in chess. *Cognitive Psychology, 4*(1), 55–81.
[^miller]: Miller, G. A. (1956). The magical number seven, plus or minus two. *Psychological Review, 63*(2), 81–97.
[^cowan]: Cowan, N. (2001). The magical number 4 in short-term memory. *Behavioral and Brain Sciences, 24*(1), 87–114.
[^rosch]: Rosch, E. (1975). Cognitive representations of semantic categories. *Journal of Experimental Psychology: General, 104*(3), 192–233.
[^schank]: Schank, R. C., & Abelson, R. P. (1977). *Scripts, Plans, Goals, and Understanding*. Lawrence Erlbaum.
[^bartlett]: Bartlett, F. C. (1932). *Remembering: A Study in Experimental and Social Psychology*. Cambridge University Press.
[^anderson1991]: Anderson, J. R., & Schooler, L. J. (1991). Reflections of the environment in memory. *Psychological Science, 2*(6), 396–408.
[^lieder2018]: Lieder, F., Griffiths, T. L., Huys, Q. J. M., & Goodman, N. D. (2018). The anchoring bias reflects rational use of cognitive resources. *Psychonomic Bulletin & Review, 25*(1), 322–349.
[^simon]: Simon, H. A. (1956). Rational choice and the structure of the environment. *Psychological Review, 63*(2), 129–138.
[^kf2002]: Kahneman, D., & Frederick, S. (2002). Representativeness revisited: Attribute substitution in intuitive judgment. In *Heuristics and Biases* (pp. 49–81). Cambridge University Press.
[^lewis]: Lewis, D. (1982). Logic for equivocators. *Noûs, 16*(3), 431–441.
[^elga]: Elga, A., & Rayo, A. (2022). Fragmentation and logical omniscience. *Noûs, 56*(3), 716–741.
[^tk1973]: Tversky, A., & Kahneman, D. (1973). Availability: A heuristic for judging frequency and probability. *Cognitive Psychology, 5*(2), 207–232.
[^liu]: Liu, N. F., Lin, K., Hewitt, J., Paranjape, A., Bevilacqua, M., Petroni, F., & Liang, P. (2023). Lost in the middle: How language models use long contexts. *TACL*.
[^nickerson]: Nickerson, R. S. (1998). Confirmation bias: A ubiquitous phenomenon in many guises. *Review of General Psychology, 2*(2), 175–220.
[^turpin]: Turpin, M., Michael, J., Perez, E., & Bowman, S. R. (2023). Language models don't always say what they think: Unfaithful explanations in chain-of-thought prompting. *NeurIPS 2023*.
[^sharma]: Sharma, M., et al. (2023). Towards understanding sycophancy in language models. arXiv:2310.13548.
[^loftus]: Loftus, E. F. (2005). Planting misinformation in the human mind: A 30-year investigation of the malleability of memory. *Learning & Memory, 12*(4), 361–366.
[^vul]: Vul, E., Goodman, N., Griffiths, T. L., & Tenenbaum, J. B. (2014). One and done? Optimal decisions from very few samples. *Cognitive Science, 38*(4), 599–637.
[^bowers]: Bowers, J. S., & Davis, C. J. (2012). Bayesian just-so stories in psychology and neuroscience. *Psychological Bulletin, 138*(3), 389–414.
[^bottou]: Bottou, L., & Bousquet, O. (2008). The tradeoffs of large scale learning. *Advances in Neural Information Processing Systems 20*.
[^feucht]: Feucht, S., Atkinson, D., Wallace, B., & Bau, D. (2024). [Token Erasure as a Footprint of Implicit Vocabulary Items in LLMs](https://arxiv.org/abs/2406.20086). *EMNLP 2024*.
[^berglund]: Berglund, L., et al. (2023). [The Reversal Curse](https://arxiv.org/abs/2309.12288). arXiv:2309.12288.
[^nikankin]: Nikankin, Y., Reusch, A., Mueller, A., & Belinkov, Y. (2024). [Arithmetic Without Algorithms](https://arxiv.org/abs/2410.21272). arXiv:2410.21272.
[^yang]: Yang, S., Gribovskaya, E., Kassner, N., Geva, M., & Riedel, S. (2024). [Do Large Language Models Latently Perform Multi-Hop Reasoning?](https://arxiv.org/abs/2402.16837) *ACL 2024*.
[^fu]: Fu, T., et al. (2024). [Why Do Large Language Models Struggle to Count Letters?](https://arxiv.org/abs/2412.18626) arXiv:2412.18626.
[^shani]: Shani, C., Soffer, L., Jurafsky, D., LeCun, Y., & Shwartz-Ziv, R. (2025). [From Tokens to Thoughts](https://arxiv.org/abs/2505.17117). arXiv:2505.17117.
[^misra]: Misra, K., Ettinger, A., & Rayz, J. (2021). [Do language models learn typicality judgments from text?](https://arxiv.org/abs/2105.02987) *CogSci 2021*.
[^elhage]: Elhage, N., et al. (2022). [Toy Models of Superposition](https://arxiv.org/abs/2209.10652). arXiv:2209.10652.
[^walters]: Walters, W. H., & Wilder, E. I. (2023). Fabrication and errors in the bibliographic citations generated by ChatGPT. *Scientific Reports, 13*, 14045.
[^dahl]: Dahl, M., Magesh, V., Suzgun, M., & Ho, D. E. (2024). [Large Legal Fictions](https://arxiv.org/abs/2401.01301). *Journal of Legal Analysis, 16*(1), 64-93.
[^ferrando]: Ferrando, J., Obeso, O., Rajamanoharan, S., & Nanda, N. (2025). [Do I Know This Entity?](https://arxiv.org/abs/2411.14257) *ICLR 2025*.
[^lindsey]: Lindsey, J., et al. (2025). [On the Biology of a Large Language Model](https://transformer-circuits.pub/2025/attribution-graphs/biology.html). Anthropic.
[^kandpal]: Kandpal, N., Deng, H., Roberts, A., Wallace, E., & Raffel, C. (2023). [Large Language Models Struggle to Learn Long-Tail Knowledge](https://arxiv.org/abs/2211.08411). *ICML 2023*.
[^mallen]: Mallen, A., Asai, A., Zhong, V., Das, R., Khashabi, D., & Hajishirzi, H. (2023). [When Not to Trust Language Models](https://arxiv.org/abs/2212.10511). *ACL 2023*.
[^hooker]: Hooker, S., Courville, A., Clark, G., Dauphin, Y., & Frome, A. (2019). [What Do Compressed Deep Neural Networks Forget?](https://arxiv.org/abs/1911.05248) arXiv:1911.05248.
[^roseler]: Röseler, L., & Papenmeier, F. (2024). [Meta-Psychology](https://conferences.lnu.se/index.php/metapsychology/article/view/4137). Four studies on time and anchoring.
[^jones]: Jones, E., & Steinhardt, J. (2022). [Capturing Failures of Large Language Models via Human Cognitive Biases](https://arxiv.org/abs/2202.12299). *NeurIPS 2022*.
[^suri]: Suri, G., Slater, L. R., Ziaee, A., & Nguyen, M. (2023). [Do Large Language Models Show Decision Heuristics Similar to Humans?](https://arxiv.org/abs/2305.04400) arXiv:2305.04400.
[^belrose]: Belrose, N., et al. (2023). [Eliciting Latent Predictions from Transformers with the Tuned Lens](https://arxiv.org/abs/2303.08112). arXiv:2303.08112.
[^vonoswald]: von Oswald, J., et al. (2022). [Transformers learn in-context by gradient descent](https://arxiv.org/abs/2212.07677). arXiv:2212.07677.
[^kraishan]: Kraishan (2026). [The Long Road to the Same Answer](https://arxiv.org/abs/2610.10049). arXiv:2610.10049.
[^lou]: Lou, J., & Sun, Y. (2024). [Anchoring bias in large language models](https://arxiv.org/abs/2412.06593). arXiv:2412.06593.
[^yao]: Yao, S., et al. (2023). [Tree of Thoughts](https://arxiv.org/abs/2305.10601). *NeurIPS 2023*.
[^meister]: Meister, C., Vieira, T., & Cotterell, R. (2020). [If Beam Search is the Answer, What was the Question?](https://arxiv.org/abs/2010.02650) *EMNLP 2020*.
[^wen]: Wen, J., et al. (2024). [Language Models Learn to Mislead Humans via RLHF](https://arxiv.org/abs/2409.12822). arXiv:2409.12822.
[^geirhos]: Geirhos, R., et al. (2020). [Shortcut learning in deep neural networks](https://arxiv.org/abs/2004.07780). *Nature Machine Intelligence*.
[^elazar]: Elazar, Y., et al. (2021). [Measuring and Improving Consistency in Pretrained Language Models](https://arxiv.org/abs/2102.01017). *TACL*.
[^fluri]: Fluri, L., Paleka, D., & Tramèr, F. (2023). [Evaluating Superhuman Models with Consistency Checks](https://arxiv.org/abs/2306.09983). arXiv:2306.09983.
[^gershman]: Gershman, S. J., & Goodman, N. D. (2014). [Amortized inference in probabilistic reasoning](https://escholarship.org/uc/item/34j1h7k5). *Proceedings of the Cognitive Science Society, 36*.
[^lazaridou]: Lazaridou, A., et al. (2021). [Mind the Gap: Assessing Temporal Generalization in Neural Language Models](https://arxiv.org/abs/2102.01951). *NeurIPS 2021*.
[^wu]: Wu, Z., et al. (2024). [Reasoning or Reciting?](https://arxiv.org/abs/2307.02477) *NAACL 2024*.
[^mirzadeh]: Mirzadeh, I., et al. (2024). [GSM-Symbolic](https://arxiv.org/abs/2410.05229). arXiv:2410.05229.
[^mccoy]: McCoy, R. T., Yao, S., Friedman, D., Hardy, M., & Griffiths, T. L. (2023). [Embers of Autoregression](https://arxiv.org/abs/2309.13638). arXiv:2309.13638.
[^razeghi]: Razeghi, Y., Logan, R. L., Gardner, M., & Singh, S. (2022). [Impact of Pretraining Term Frequencies on Few-Shot Reasoning](https://arxiv.org/abs/2202.07206). arXiv:2202.07206.
[^shwartz]: Shwartz, V., & Choi, Y. (2020). [Do Neural Language Models Overcome Reporting Bias?](https://aclanthology.org/2020.coling-main.605/) *COLING 2020*.
[^jhaveri]: Jhaveri, GX-Chen, Sucholutsky & Choi (2026). [Failing to Falsify](https://arxiv.org/abs/2604.02485). arXiv:2604.02485.
[^zhang]: Zhang, M., Press, O., Merrill, W., Liu, A., & Smith, N. A. (2023). [How Language Model Hallucinations Can Snowball](https://arxiv.org/abs/2305.13534). arXiv:2305.13534.
[^xie]: Xie, J., Zhang, K., Chen, J., Lou, R., & Su, Y. (2024). [Adaptive Chameleon or Stubborn Sloth](https://arxiv.org/abs/2305.13300). *ICLR 2024*.
[^vo]: Vo, A., et al. (2025). [Vision Language Models are Biased](https://arxiv.org/abs/2505.23941). arXiv:2505.23941.
[^slobodkin]: Slobodkin, A., et al. (2023). [The Curious Case of Hallucinatory (Un)answerability](https://arxiv.org/abs/2310.11877). *EMNLP 2023*.
[^wang]: Wang, X., et al. (2023). [Self-Consistency Improves Chain of Thought Reasoning in Language Models](https://arxiv.org/abs/2203.11171). *ICLR 2023*.
[^zhu]: Zhu, J.-Q., & Griffiths, T. L. (2024). [Incoherent Probability Judgments in Large Language Models](https://arxiv.org/abs/2401.16646). *CogSci 2024*.
[^krishnamurthy]: Krishnamurthy, A., et al. (2024). [Can large language models explore in-context?](https://arxiv.org/abs/2403.15371) *NeurIPS 2024*. The half-the-time result is Yang & Zhang (2025), arXiv:2511.14630.
[^clasheval]: Wu, K., Wu, E., & Zou, J. (2024). [ClashEval](https://arxiv.org/abs/2404.10198). arXiv:2404.10198.
[^wan]: Wan, A., Wallace, E., & Klein, D. (2024). [What Evidence Do Language Models Find Convincing?](https://arxiv.org/abs/2402.11782) *ACL 2024*.
[^gema]: Gema, A. P., et al. (2025). [Inverse Scaling in Test-Time Compute](https://arxiv.org/abs/2507.14417). *TMLR*.
[^hagendorff]: Hagendorff, T., Fabi, S., & Kosinski, M. (2023). Human-like intuitive behavior and reasoning biases emerged in large language models but disappeared in ChatGPT. *Nature Computational Science, 3*, 833-838.
[^jaiswal]: Jaiswal, A., et al. (2024). [Compressing LLMs: The Truth is Rarely Pure and Never Simple](https://arxiv.org/abs/2310.01382). *ICLR 2024*. On quantisation, Hong, J., et al. (2024). [Decoding Compressed Trust](https://arxiv.org/abs/2403.15447). *ICML 2024*.
[^salvatore]: Salvatore, Wang & Zhang (2025). [arXiv:2510.10276](https://arxiv.org/abs/2510.10276).
[^wupos]: Wu, X., Wang, Y., Jegelka, S., & Jadbabaie, A. (2025). [On the Emergence of Position Bias in Transformers](https://arxiv.org/abs/2502.01951). *ICML 2025*.
[^binz]: Binz, M., Gershman, S. J., Schulz, E., & Endres, D. (2022). Heuristics from bounded meta-learned inference. *Psychological Review, 129*(5), 1042-1077.
[^kang]: Kang, C., & Choi, J. (2023). [Impact of Co-occurrence on Factual Knowledge of Large Language Models](https://arxiv.org/abs/2310.08256). *Findings of EMNLP 2023*.
