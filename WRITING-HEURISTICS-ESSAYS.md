# Writing heuristics (essays)

What I want from the non-fiction on this blog, written down while revising the posts that were
drafted with AI in 2024–2026. The fiction has its own file, `WRITING-HEURISTICS.md`. Quotes are
mine. The rest was drafted in a Claude session from my feedback, so it is my rules in a
co-writer's phrasing.

The target is **in between my old voice and the AI's**. My old voice isn't the goal. Neither is
the AI's "overly confident, prescriptive ... salesmanship".

## 1. Uncertainty goes where I am actually unsure, and nowhere else

A post that is confident everywhere is wrong. A post that hedges everywhere is wrong in the
same way. State what I hold firmly, plainly and in the first person. Put the doubt in the one
or two places it really lives.

*The Clockwork Mind has one real doubt: free will makes no sense to me, but "it seems important
for my life that I believe I am in control". A redraft that ended every paragraph on a doubt
was "corrected too much in the other direction".*

## 2. Ask what I believe before drafting

A co-writer cannot guess my beliefs, feelings or doubts, and should not invent them. Send me
the questions first: what do I think of this claim, how sure am I, is there an example from my
life. Draft from the answers.

## 3. My phrasing and my anecdotes over cited literature

A blunt line or a concrete example of mine carries a paragraph better than a study. Do not add
ideas or literatures I have never brought up. Link my existing posts instead of re-arguing them.

*"A guy beating the shit out of a vending machine" did the work of a paragraph on the
fundamental attribution error. A paragraph on compatibilism was cut: "I don't have a position
on compatibilism as I've never heard of it."*

## 4. Check the evidence, then keep the result short

AI drafts cite studies flat. Check each one: does it exist, does it say this, did it replicate.
If a claim's support has gone, the claim changes. What reaches the post is a sentence, not a
literature review.

*The cheating study the original ending rested on did not replicate. In the post that became
one sentence about my surprise.*

## 5. No post history

The post says what I think now. "Don't mention the history of this blog post / the one before
it." Git and the `revisions:` dates keep the history.

The same goes for my own earlier mistakes and beliefs. "We don't need to go over my past
mistakes/beliefs ... just present the best version of the argument."

## 6. More questions than answers

It is the blog's title. Where a post has open questions, list them, and don't resolve them
with a tidy conclusion. "And yes, more questions than answers!! - add the questions."

## 7. Keep the careful setup

Cutting the padding does not mean cutting the explanation a reader needs. "I do want to make
sure we keep the careful setup of what a market is, and how it converges/aggregates." A post can
also say it is only an introduction: "Just a quick intro to these ideas."

## 8. Explanations that are not mine become questions

AI drafts supply confident explanations I never came up with. "These are not my explanations.
They seem overly confident to me. Tho I am definitely interested in explanations! Tho, maybe we
reframe as questions?"

## 9. Numbers are illustrations, and they are checked

Many numbers and citations in these posts came from "an EARLY, not very smart, LLM", so they get
"a thorough pass". A rough table can stay "as a thought experiment / guess / illustration -
though we should try to make it as accurate as possible". Give ranges, say which figures are
guesses, and show where the answer moves with what is counted.

*In Freedom-Adjusted Life Years the checked numbers removed most of the original's headline
disparity. The post now calls it a hint.*

## 10. Titles can be playful

A witty title is fine even when I don't hold it literally. "The title was just a fun, witty
comment, more likely to get interest." The text says where I actually stand.

## 11. Process

- Questions first (§2), and check the evidence in parallel.
- Redraft beside the original, as a draft. Replace the published post only when I say so.
- A post that turns out to be a rediscovery, "a mess", or "of less interest" now goes to
  `_drafts/` with a note at the top saying why. Not every post needs rescuing.
- Side material worth keeping goes in an HTML comment in the post, "so they are not lost",
  and the post keeps its framing.
- Say which lines and questions the co-writer supplied, so I can cut the ones that aren't mine.

## 12. Formalise where possible

"I often like the formalisation of ideas - do so where possible, leaning on mathematical
frameworks where possible." If an idea has a name in a mathematical framework, use it: a
partial ordering, an exploration policy, a threshold function, a budget constraint.

*Efficient Markets became "a market is a perceptron". Adding up preferences became three
choices and a table of properties. From the pond to the volcano uses partial orderings and
exploration from reinforcement learning.*

Two cautions, which are the co-writer's reading of the same session and not my words. Work the
formal example by hand before trusting it: the social choice post's own example did not show
what the post claimed. And a formula that the argument never uses is padding, not
formalisation.

## 13. Explaining a technical idea: setting, the proper way, the shortcut, the symptoms

When a post explains an algorithm or a formal idea, I found the first redrafts "hard to read,
too much jargon, too little explanation". The order I asked for:

1. Introduce the setting first, "using a real world example to help make the problem concrete".
2. The naive, complete version, and what it costs: "it's important to go over the naive version
   to point out the terrible complexity of the problem".
3. The more efficient version, and what it gives up.
4. The symptoms: what that looks like in practice.

"The key is working together the mathematical way of thinking about it (network, planning,
junctions, ...) with how humans think about it." Plain words first, the technical name second.

*In Every Shortcut Leaves a Bias, chunking became a walk home: sixty turn-by-turn instructions
against "go via the ice cream place, then the pool, then home".*

Also check which way a claim runs. That post once said you can work back from a bias to the
algorithm; the map only goes from algorithm to bias, and it is not one to one. A pairing like
that is "only plausible explanations, not necessarily the only explanation".

## Evidence

All from one Claude session, 2026-12-01. Originals are in git.

- The Clockwork Mind (`2025-06-29-determinism.md`): rules 1 to 5. Pilot; the first redraft overcorrected.
- Efficient Markets (`2025-05-28-efficient-markets.md`): rules 5 (second paragraph), 6 and 7.
- Freedom-Adjusted Life Years (`2025-07-02-freedom-adjusted-life-years.md`): rules 8 and 9.
- The cure for capitalism (`2025-03-10-capitalism-solves-capitalism.md`): rule 10.
- Goal Hijacking and A Market for 'Truth': moved to drafts (rule 11).
- Our Attention is a Multi-Billion Dollar Asset (`2025-09-21-attention.md`): the note in a comment (rule 11).
- Adding up preferences (`2025-09-23-sct.md`): "a quick intro" (rule 7).
- Rule 12 was stated outright later in the same session, while working on The Offline Economy.
- Every Shortcut Leaves a Bias (`2025-03-25-approximate-reasoning.md`), 2026-12-05: rule 13.
