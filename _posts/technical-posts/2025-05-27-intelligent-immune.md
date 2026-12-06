---
title: Intelligent Immunity
layout: post
subtitle: What if intelligence evolved within the immune system?
categories:
    - play
description: "The immune system senses, remembers, learns and tells self from other. Why didn't it become a general intelligence, and what would one look like if it had? Six capabilities, three budgets, and a what-if."
takeaways:
  - "Nervous and immune systems face the same six problems and pay for their answers in energy, time and space. Neurons are favoured where speed matters, immune cells where the variety of molecular shapes does."
  - "Each immune answer has a counterpart in machine learning: random features, a replicated store, population search, broadcast, and filtering against hard negatives before deployment."
  - "Autoimmunity is overfitting with the costly error reversed, so an immune intelligence could only grow by generalising safely. Speculation: in a sessile, chemical niche it might."
tags:
  - essay
  - speculation
  - abstraction
  - biology
  - computation
revisions:
  - "2026-05-15"
license: CC-BY-4.0
---

## I. A morning in the Chemclave

Picture a warm, mineral-rich vent on the deep sea floor, in the dark, with a thick soup of life boiling up around it. Call it the Chemclave.

![]({{site.baseurl}}/assets/intelligent-immune/Chemclave.png)

Anchored in the middle of it is a large, soft, colonial thing that does not move. It has no eyes, no muscles and no brain. Call it Luminaria. It has no sunrise. It has the vent, which surges and settles, and that is its day.

A clump of unfamiliar protein drifts in. Food or threat? Prospector cells swallow samples and take them apart. Nothing in the library matches exactly. Most of the pieces look like nutrients. One short stretch looks a little like part of a toxin it met four hundred years ago.

The payoff is high and the risk is low but not zero. So it eats, carefully. It makes enzymes cut to fit the protein. In a sandbox, it starts evolving an antidote to the toxin it suspects, in case. And it digests the first mouthful in a sealed compartment, ready to seal it for good if something nasty comes out.

Luminaria is thinking. It is doing it with something like an immune system.

## II. Could this exist?

Our own immune system is already an information system. Like the nervous system, it has its own transport network through the body: lymphatic vessels, the bloodstream, chemical gradients, migrating cells, and nodes where information is brought together. It learns, it remembers, and it adapts while running. It did not turn into a general-purpose intelligence.

Why not? And what if it had?

This is a what-if, and I think a plausible one. To get back to Luminaria honestly I'll take it in steps.

1. What does an intelligent agent need to be able to do?
2. What does every biological design have to pay for?
3. How do nerves and immune cells each solve the same problems, and why so differently?
4. Where would the immune way win, and what would the winner be like?

### What an intelligent agent needs

Any learning agent has to:

- **Sense**: pick out the relevant features of a complicated environment.
- **Remember**: keep useful information over time, in a body whose parts are always being replaced.
- **Adapt and generalise**: get better with experience, and apply what was learned to new cases.
- **Signal**: move information from where it is sensed to where it is used.
- **Model itself**: tell self from environment.
- **Act**: change the world, and close the loop.

For each one there are two questions. What is the mechanism, and what does it cost? Nerves and immune cells both do all six. Neither does them for free.

## III. Three budgets

Every living thing pays in **energy, time and space**. This way of looking at biological design I owe to Sterling and Laughlin's *Principles of Neural Design*, which works it through for the nervous system.[^sterling] The two systems spend the three budgets very differently.

**Energy.** Every signal sent and every molecule made costs energy. The human brain is about 2% of body mass and uses about 20% of the body's energy at rest, much of it on pumping ions back across membranes after neurons fire.[^attwell] The immune system pays in another way. Making a signalling molecule is expensive once, and then every cell that meets it can read it. One system pays per message delivered. The other pays per kind of message. If you need a high rate of one-off messages, a wire is cheaper. If the same message is useful to many receivers, broadcasting is cheaper.

**Time.** A predator's strike takes a few hundred milliseconds, and dodging it needs signals that travel in tens of milliseconds. A bacterial infection takes hours or days to become dangerous, and an antibody response that matures over a week is still in time. There is no use paying for speed you cannot use.

How fast can a signal go for free? A molecule spreading by diffusion covers a distance $d$ in a time of about $d^2 / 2D$, where $D$ is its diffusion coefficient. The time grows with the square of the distance. For a small protein in water:[^diffusion]

| Distance | Time by diffusion |
| :--- | :--- |
| 10 micrometres (a cell) | about a second |
| 1 millimetre | about an hour and a half |
| 1 centimetre | about six days |

So diffusion is a fine way to signal to the cell next door and a hopeless way to signal across a body in a hurry.

**Space.** Bodies have limited room, and wires take up room. What limits a brain is less the number of cells than the wiring between them. Brains are laid out in ways that keep the total wire short. The immune system has no wires. A message is a molecule in fluid, and a connection lasts only as long as two cells touch. What it needs room for is a very large and varied population of cells, kept in lymph nodes, spleen and bone marrow.

## IV. Six capabilities, two answers

The two systems solve the same six problems in different ways. Here is the whole comparison at once. The last column says what each difference looks like in the language of machine learning.

| | Neurons | Immune cells | In learning terms |
| :--- | :--- | :--- | :--- |
| Sensing | fast conversion to electricity; few kinds of sensor | binding; a huge random set of receptors | learned read-out of fixed features, against random features with selection |
| Memory | strengths of connections; fades | cells carrying DNA; lasts decades | weights, against a replicated key-value store |
| Adapting | change connections in place | mutate, compete, copy | gradient-like updates, against evolutionary search |
| Signalling | wires | molecules in fluid | point-to-point, against broadcast |
| Self | running estimate, corrected | filter before release | online correction, against hard negatives before deployment |
| Acting | muscle; fast, reversible | chemistry; slow, permanent | continuous control, against committed decisions |

The rest of this section goes through the rows. For each one I give the pressure from the environment, the neural answer, the immune answer, and the comparison in learning terms. The aim is to see why each system ended up with the answer it has, because that tells us what an intelligence built from the other column would be good and bad at.

The budgets explain a lot. I don't think they prove that each design was the only one possible, and where I say a design is favoured, I mean it is the cheap one.

### Sensing

**The pressure.** There are two kinds of world to sense.

- A world of predators and prey is mechanical and optical. Things move fast, so a signal has to cross a body in milliseconds. But there are few kinds of thing to detect: a handful of light receptors and touch receptors cover it.
- A world of pathogens is molecular. Nothing needs to be fast. But the variety is enormous: millions of possible molecular shapes, most of which no individual has ever met. The genome has about 20,000 genes, so it cannot hold a separate sensor for each.

**Neurons.** With speed the priority, a sensor's job is to turn something physical into an electrical change at the cell membrane as quickly as it can, because electricity is the only signal fast enough for the rest of the body to use. Hearing does this almost directly: a channel in the membrane is pulled open, within tens of microseconds. Vision goes through a chemical cascade first, and a rod cell takes around a tenth of a second to respond. Later stages, such as the edge detectors in visual cortex, re-code the same fast signal.

**Immune cells.** With variety the priority, the sensor is binding. A lymphocyte carries a receptor with a pocket of a particular shape. The weak forces between pocket and molecule (hydrogen bonds, charge, how well the shapes fit) add up to how tightly they stick. Bound or not bound is the output.

The receptors cannot be designed in advance, so they are made at random. As each lymphocyte develops, the gene for its receptor is cut and rejoined in a way unique to that cell.[^vdj] One person carries something like a hundred million different receptors, out of a far larger number that could be made. Most never meet anything that fits. But for any new shape, the chance that some cell binds it is high.

**What about smell?** Neurons do sense molecules. We have about 400 kinds of smell receptor, and tell apart a huge number of smells by which combination of them responds.[^smell] So it is not true that neurons can't do broad chemical sensing. I think the difference is narrower. The 400 receptors are fixed in the genome. They cover the space of molecules coarsely and the same way in everyone. An immune receptor can be built in one lifetime for a shape that no ancestor ever met, and then sharpened until it binds that shape and little else.

**In learning terms.** Smell is a small fixed set of features with a learned read-out. The immune repertoire is closer to random features: a huge fixed set of random detectors, where learning happens by selecting which detectors to keep and copy.

### Memory

**The pressure.** The two systems need different things from a memory.

- Behaviour needs recall within milliseconds. It needs recall by similarity: yesterday's predator has to be recognised in something slightly different today. And it needs to be written to all the time.
- Recognising a pathogen years later can be slow, since the threat plays out over days. An exact match is enough. But the memory has to last for decades, which is longer than any protein and longer than most cells.

**Neurons.** A memory that must be recalled in milliseconds can't be fetched from somewhere else. The neural answer is to make the memory a change in how the circuit responds: strengthen or weaken the connections between neurons. There is no separate recall step. Spreading each memory across many connections also gives recall by similarity, because similar inputs use overlapping connections. The cost is upkeep, and unused memories fade. For behaviour that may be an advantage, since the world changes too.

**Immune cells.** Holding a memory actively for fifty years would be very expensive. The immune answer is to store it in the most durable molecule the body has, DNA, and so the unit of memory is a cell that carries the rearranged receptor gene. The cell can be copied to replace losses. Immunity from some vaccines has been measured decades after a single dose.[^memory]

**In learning terms.** Neural memory is like the weights of a network: distributed, content-addressed, good at similarity, and overwritten by new learning. Immune memory is like a replicated key-value store: one record per pathogen, exact lookup, many copies, and very durable.

### Adapting and generalising

**The pressure.** The world keeps producing variants. To improve, a system has to change something in response to how well it did. Which part should change? This is the credit assignment problem. Two things decide how it can be solved: whether the part to be changed can be addressed individually, and whether an error signal can physically reach it.

**Neurons.** The wires that carry signals can also carry the information needed to learn. A connection can be strengthened when the cells on both sides are active together. Turning that local rule into learning for the whole network needs some signal about how well things went, and wires and broadcast chemicals such as dopamine can deliver one. How the brain does this is not settled.

**Immune cells.** With no wires, there is nothing for an error signal to travel along. So the unit of change is the whole cell, and credit is assigned by who gets to reproduce. An activated B cell enters a structure called a germinal centre. There its receptor gene mutates about a million times faster than the rest of the genome.[^shm] The daughter cells compete for a limited supply of the target molecule. Those that bind it better get stronger signals to survive and divide. Over weeks the binding gets tighter, typically by somewhere between ten and a few thousand times. This is clonal selection.[^burnet]

**In learning terms.** Neurons adjust parameters in place, which is in the family of gradient descent. The immune system runs an evolutionary search: mutate a population, score each member by how well it binds, keep and copy the best. It needs no gradient and no wiring, and it pays for that in time and in discarded cells.

### Signalling

**The pressure.** Information has to get from sensors to effectors. The table in section III sets the terms. Escaping a predator needs centimetres in milliseconds, which diffusion cannot do. An immune response is limited by slow steps elsewhere, such as recruiting cells and making proteins, so signalling faster than seconds buys nothing.

**Neurons.** A neuron sends a self-renewing electrical wave along its membrane, at somewhere between half a metre and a hundred metres a second depending on the fibre. The price is the energy to reset the membrane afterwards, and the room the fibre takes up.

**Immune cells.** Signals are molecules released into fluid. Diffusion handles short range. The bloodstream, which moves at centimetres a second, and cells that crawl through tissue extend the range. To receive a signal a cell only needs the matching receptor. There is no channel to build. And the vocabulary is large: each signalling molecule is its own word, and the body uses dozens.

**In learning terms.** A neuron is a point-to-point wire: fast, private, expensive, and fixed in where it goes. An immune signal is a broadcast: slow, cheap, and addressed by content. Whoever has the receptor is listening.

### Modelling the self

**The pressure.** A system that can cause damage has to tell self from other. How strictly depends on what a mistake costs.

- For the nervous system a mistake about the body is brief. You bump into the wall, the model updates, you carry on.
- For the immune system a mistake can destroy a tissue. In type 1 diabetes, immune cells kill the cells that make insulin. Recognition leads to destruction, and destruction is not undone.

**Neurons.** Mistakes are cheap, so a running estimate is enough. When the brain sends a command to move, it also predicts what it will feel as a result, and subtracts that out. Only the unexpected gets through. This is the picture in Andy Clark's *Surfing Uncertainty*: the brain is a prediction machine, always guessing its own input and attending to the error.[^clark] The model of the body lives in the same circuits that control it and is corrected all the time.

**Immune cells.** Mistakes can't be afforded, so the filtering happens before anything is allowed to act. Newly made T cells are tested in the thymus against the body's own molecules. Cells that bind self strongly are killed. Cells that cannot even weakly recognise the molecules the body uses to display things are left to die. Only a few percent leave.[^thymus]

**In learning terms.** The thymus filters a population of random candidates against a set of hard negatives before deployment. It resembles contrastive training, with one difference: the negatives are there for safety and not for accuracy.

There is a connection here that I like. If the brain is a prediction machine, the immune system has a prediction task of its own, and a more intimate one: a detailed chemical model of *what counts as me*. Every molecule it meets is tested against that model. A molecule that doesn't fit is a prediction error, and has to be judged. Is it a threat, a resource, something harmless, or a part of me that has gone wrong, like a cancer cell?

### Acting

**The pressure.** Mechanical action, such as fleeing or grabbing, runs on the same millisecond budget as fast sensing. Chemical action, such as killing a microbe or calling in other cells, runs over hours and days. There, hitting the right target matters more than speed.

**Neurons.** The actuator is muscle, driven directly by the wire. The whole chain runs in milliseconds, and it is reversible. A muscle relaxes when the signal stops, so the command can be corrected continuously.

**Immune cells.** The actuators are molecules and cells. Antibodies tag things for destruction. Signalling molecules recruit other cells. Some cells kill their targets directly. This is slow, and much of it can't be undone, which is usually what is wanted. Over longer times the immune system also shapes the body's microbes, for example by choosing which gut bacteria to tolerate.

**In learning terms.** Neural action is continuous control with fast feedback. Immune action is closer to a sequence of committed, irreversible decisions, where being wrong is expensive and so the threshold for acting is high.

The problems are the same for both systems. The materials decide what is cheap, and the environment decides what is worth paying for.

## V. It already steers behaviour

The immune system is not only a defence. There are real cases of it changing what the whole animal does.

- **Feeling ill.** When you are sick you are tired, you lose your appetite and you want to be left alone. The infection doesn't do that directly. Signalling molecules released by immune cells act on the brain and cause it.[^dantzer] It has been argued that this is an organised strategy and not a side effect: rest and fasting help the body fight.[^hart]
- **Behavioural fever.** Cold-blooded animals can't raise their own temperature. An infected lizard or fish moves somewhere warmer.[^rakus] In one classic experiment, infected desert iguanas kept warm survived better than those kept cool.[^kluger]
- **Learning to avoid a food.** Mice made allergic to a food learn to avoid it. Two studies found that this depends on antibodies and on immune cells called mast cells.[^florsheim][^plum] The immune system recognises a molecule and the animal's choices change. How the signal gets to the brain is not settled.
- **Company.** Mice lacking the adaptive half of the immune system have been found to be less sociable, with an immune signalling molecule proposed as the link.[^filiano]
- **Sneezing and coughing.** In an allergy, histamine acts on nerves in the nose and sets off a sneeze.[^sneeze]

In every one of these the immune system does not move anything itself. It signals to the nervous system, and the nervous system acts. It borrows the wires. That fits the argument so far: fast action is what the immune side can't do alone. But it does show the immune system deciding something and the animal's behaviour following.

## VI. How it could get there

Under the predator and prey pressures that shaped animal bodies, neurons are favoured. Milliseconds matter, and the cost of wiring is bearable. I think that is why general intelligence, in our lineage, grew on the neural side.

The Chemclave is a place where that doesn't hold. Its rules are the other way up.

- **The war is molecular, and it never stops.** The water is full of bacteria, viruses and odd organic molecules. Some are food, some are harmless, many are hostile. Pathogens aren't occasional visitors. They are the environment.
- **Food is delivered, and dangerous.** Nutrients drift past all day. The problem isn't finding food. It is taking it apart safely.
- **Moving is pointless.** There is nowhere to run to. The vent is an oasis in a desert. What pays is staying put and being very hard to poison.
- **The language is molecules.** There is no light and the vent is noisy. The reliable information is in the taste of the water.

This is not pure invention. Real vents have giant tube worms with no mouth and no gut, which live by housing bacteria that turn the vent's chemistry into food. Corals, sponges and mangrove roots run whole communities of microbes by chemical signal. What none of them has is anything like a mind on top.

Here the hero isn't the fast hunter. It is the master biochemist.

### What holds it back: overfitting, reversed

Every learner trades off being specific against generalising. In most machine learning the two kinds of error cost about the same. For the immune system they don't. Failing to recognise a pathogen costs an infection. Wrongly recognising your own tissue can cost the organism.

So autoimmunity is the immune learner's version of overfitting, with the costs the other way round. Generalising too far is the catastrophic error, and the system stays conservative as a result.

I think this is the main limit on an immune intelligence. To generalise further it has to generalise *safely*: try new recognition patterns in a closed compartment first, pass them through several checks against self, and act only when other signals confirm a real threat. T cells already need a second, confirming signal before they act.

So Luminaria starts out as an empiricist. It doesn't theorise about a strange molecule. It walls it off and pokes it.

### A ladder of pressures

The first two rungs are met by immune systems today. The rest exist weakly, and extending them is the speculation.

1. **Many kinds of pathogen: broad recognition.** The random receptor repertoire. Done.
2. **Threats that come back: long-term memory.** Memory cells. Done.
3. **Threats that arrive together: association.** If pathogen A usually comes before B, it pays to prepare for B on seeing A. A little of this exists. After some infections, parts of the immune system stay on a raised footing against unrelated threats for weeks to months.[^trained] Nothing like the associative learning of neurons, though. This is the rung I find hardest to imagine.
4. **Fast-changing threats: generalising to new variants.** Exact-match memory fails against a pathogen that mutates quickly. The answer is antibodies that bind a part of the pathogen which doesn't change. They exist, against HIV and influenza, but only a minority of infected people make them, and they take years to develop. One reason is that the unchanging parts often resemble self, so such antibodies run into the safety checks.
5. **A world with rhythms: prediction.** Immune activity already varies over the day. A vent that pulses, or a bloom of bacteria that arrives every season, would reward preparing in advance.
6. **New chemistry: experiments in a sandbox.** A germinal centre is already a protected place for trial and error on receptors. Luminaria uses the same trick on everything: enzymes, toxins, signals.
7. **Shaping the surroundings: acting towards a goal.** Releasing molecules to suppress competitors or attract partners means choosing an action by its predicted result. That needs a memory linking actions to outcomes, which is rung 3 pointed outwards.

Climb all seven and you have most of what a learning agent needs.

## VII. What Luminaria can do

Back to the creature. For each ability, the real thing it grows from.

**It designs drugs.** Luminaria meets a new toxin. It takes a sample into a sealed compartment, picks its nearest existing antidote, mutates the gene for it a few thousand ways, keeps the variants that bind best, and repeats. A day later it has a custom molecule. *The real version:* this is what your germinal centres do with antibodies. And the method is general. Animals can raise antibodies against man-made chemicals that never existed in nature.

**It eats almost anything.** A strange, half-poisonous food arrives. Luminaria sends exploratory enzymes, reads off what the pieces are, and evolves a way to digest it, with the antidote ready in case. *The real version:* your liver's detoxifying enzymes already handle compounds no ancestor met, by being broad and sloppy. Luminaria's are aimed.

**It lies, chemically.** By choosing which molecules to wear on its surface it can look like nothing at all, or like a friend, or like food. *The real version:* parasites do this to us. Some coat themselves in their host's own molecules. Some caterpillars smell enough like ant larvae to be carried into the nest and fed.

**It farms.** It releases molecules that feed the microbes it wants and poison the ones it doesn't, and keeps gardens of bacteria that make things it can't. *The real version:* leafcutter ants grow a fungus and carry bacteria that make antibiotics to protect it. Your own gut does a quieter version, choosing which bacteria to tolerate.

**It reads the water.** It tells apart thousands of kinds of molecule at vanishing concentrations, and notices when the mix changes. A faint trace means the vent is about to surge, or that a virus is upstream. *The real version:* the receptor repertoire, plus the daily rhythms immune systems already keep.

**It doesn't get old.** Much of ageing is damage that goes unrepaired and cells that go wrong. An organism whose whole talent is spotting what is not right and replacing it could keep itself going for a very long time. *The real version:* some deep-sea corals and sponges are thought to be thousands of years old. And if you can live that long, learning all the while, there is less reason to reproduce. Luminaria may be less a species than a library.

**It hands down what it knows.** When it does bud off a piece, the piece carries a share of its memory. *The real version:* bacteria store fragments of the viruses that attacked them in their own DNA, and their descendants inherit the list. Mothers pass antibodies to their babies.

## VIII. The rest of the day

We left Luminaria at breakfast, eating something new very carefully.

**Midday.** Luminaria has a project. It needs molybdenum, a trace metal that one of its key enzymes can't work without, and there is never enough. For some decades it has been improving the molecule it uses to grab molybdenum from the water. Version 7.1 is the standard. Today it field-tests version 7.2.

Fabricator cells make a batch. Prospectors carry 7.1 and 7.2 to a molybdenum-rich corner of the Chemclave and report back. The result: 7.2 grabs the metal 15% faster and falls apart sooner in the hot, acid water. Luminaria notes it and starts on 7.3, which should keep the speed of one and the stability of the other. It is running a research and development department, staffed by itself. (Real soil bacteria do release molecules that grab molybdenum for them. They just don't iterate on the design.)

**Afternoon.** Sensor cells at the edge pick up a virus. It is a known one, with something new in it. The stockpiled defences go out at once and hold the line. Meanwhile samples go to the sandboxes, where the stored design for the old defence is mutated and tested against the new virus. A better one turns up. The fabricators make it in bulk. Repair cells patch what was damaged and take apart the cells that were lost.

Then the important step. The new design goes into memory cells, and the virus's new signature goes into the library. It will not need to work this out again.

**Evening.** The vent settles. Luminaria consolidates. The new protein is now food. Chelator 7.2 is a dead end, with a lesson in it. The virus is one step further along a path Luminaria can begin to predict. It moves some resources to the chelator project, and starts something new: a scavenger cell tuned to a rare metal it has been running short of.

Then it does it all again, for another thousand years.

## IX. What it is like

It is not good at what our nervous system is good at. It has no fast movement and no quick reactions. It wouldn't dart, grab or flinch. It would cultivate, synthesise and remember.

And I wonder what it would be like to be it. If our sense of self comes from a brain predicting its own body, Luminaria's would come from predicting its own chemistry. Its whole existence is one question, asked of every molecule, all the time: is this me?

Maybe that is enough to build a self on. It would be a strange kind of self-awareness, made out of the constant business of telling what it is from what it isn't. I don't know if that counts. I like the idea.

## Questions

- Why don't we see this kind of intelligence? One guess is that it would be slow to evolve. A neural learner can try something and see the result within a second. An immune learner's trials take days, so it gets far fewer in a lifetime, and the long-lived, slow organisms that suit it have long generations too. Is that enough to explain it?
- Is there a seventh capability I have missed? Planning? Attention?
- With no wires, can a system bind information together, so that this smell goes with that place? What would stand in for a synapse? Immune cells do make brief, specific contacts with each other, which immunologists call immunological synapses.
- Could an immune intelligence have anything like a central model, or would it always be a population with no one in charge?
- Would safe generalisation be enough, or does intelligence need the freedom to be wrong cheaply?
- Plants have immune systems, no neurons, and don't move. Are they a counter-example, or the first step?
- What would machine learning built this way look like: random features, selection, broadcast signals, and a filter against harm before anything is deployed?

***

[^sterling]: Sterling, P., & Laughlin, S. (2015). *Principles of Neural Design*. MIT Press.
[^attwell]: Attwell, D., & Laughlin, S. B. (2001). An Energy Budget for Signaling in the Grey Matter of the Brain. *Journal of Cerebral Blood Flow & Metabolism, 21*(10), 1133-1145.
[^diffusion]: With a diffusion coefficient of 10⁻⁶ cm² per second. In tissue it is lower, because of obstacles and binding, so these times are optimistic.
[^vdj]: This is called V(D)J recombination. Measured counts of distinct T cell receptors in one person are around 10⁸. Estimates of how many are possible start above 10²⁰.
[^smell]: Malnic, B., Hirono, J., Sato, T., & Buck, L. B. (1999). Combinatorial Receptor Codes for Odors. *Cell, 96*(5), 713-723.
[^memory]: Hammarlund, E., et al. (2003). Duration of antiviral immunity after smallpox vaccination. *Nature Medicine, 9*(9), 1131-1137.
[^shm]: Somatic hypermutation runs at about 10⁻³ per base per cell division, against about 10⁻⁹ for most of the genome.
[^burnet]: Burnet, F. M. (1957). A modification of Jerne's theory of antibody production using the concept of clonal selection. *Australian Journal of Science, 20*, 67-69.
[^clark]: Clark, A. (2016). *Surfing Uncertainty: Prediction, Action, and the Embodied Mind*. Oxford University Press.
[^dantzer]: Dantzer, R., O'Connor, J. C., Freund, G. G., Johnson, R. W., & Kelley, K. W. (2008). From inflammation to sickness and depression: when the immune system subjugates the brain. *Nature Reviews Neuroscience, 9*(1), 46-56.
[^hart]: Hart, B. L. (1988). Biological basis of the behavior of sick animals. *Neuroscience & Biobehavioral Reviews, 12*(2), 123-137.
[^rakus]: Rakus, K., Ronsmans, M., & Vanderplasschen, A. (2017). Behavioral fever in ectothermic vertebrates. *Developmental & Comparative Immunology, 66*, 84-91.
[^kluger]: Kluger, M. J., Ringler, D. H., & Anver, M. R. (1975). Fever and survival. *Science, 188*(4184), 166-168.
[^florsheim]: Florsheim, E. B., et al. (2023). Immune sensing of food allergens promotes avoidance behaviour. *Nature, 620*, 643-650.
[^plum]: Plum, T., et al. (2023). Mast cells link immune sensing to antigen-avoidance behaviour. *Nature, 620*, 634-642.
[^filiano]: Filiano, A. J., et al. (2016). Unexpected role of interferon-γ in regulating neuronal connectivity and social behaviour. *Nature, 535*(7612), 425-429.
[^sneeze]: Baraniuk, J. N., & Kim, D. (2007). Nasonasal reflexes, the nasal cycle, and sneeze. *Current Allergy and Asthma Reports, 7*(2), 105-111.
[^thymus]: The figure of a few percent is from mice. Klein, L., Kyewski, B., Allen, P. M., & Hogquist, K. A. (2014). Positive and negative selection of the T cell repertoire: what thymocytes see (and don't see). *Nature Reviews Immunology, 14*(6), 377-391.
[^trained]: Netea, M. G., et al. (2016). Trained immunity: A program of innate immune memory in health and disease. *Science, 352*(6284), aaf1098.
