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

Fact check, 24 December 2026 (official pages could not be fetched; figures are from Wikipedia, which cites the official count):
- Confirmed: seats (40/36/17/13/12/7/5, 130 with a 10-seat overhang, 66 for a majority); party vote shares; Opportunity 175,093 party votes of 2,888,890 valid; overhang is six seats for National and four for Te Pati Maori, all of both parties' seats being electorates; Qiulae Wong; donation cap of $30,000 per donor per party per cycle; ban on bottom trawling; Commerce Commission powers; Peters ruled out Labour (19 July) and Opportunity; Royal Commission's first criterion "Fairness between political parties" (Wikipedia's list, not the report itself).
- Corrected: Wairarapa margin is 71 after the 5 December recount (81 was the 27 November count).
- Electoral Commission sentence: confirmed verbatim by the author on 24 December 2026 at https://elections.nz/democracy-in-nz/what-is-new-zealands-system-of-government/what-is-mmp (the page continues: "This applies to big parties and small parties.").
- Not verified: any ACT rule-out of the left (the post now says this is assumed); any Peters rule-out of the Greens or Te Pati Maori; state of talks after 17 December.
