# Overnight 11-12 Dec 2026: the owner's goods-inventory idea

Owner, 11 Dec (~21:55 local): "if I know that they traded oil, then oil is a likely word. If there is no oil, then not.
... you can try other languages to learn how to optimize."

## In short
- **Knowing what was traded is not enough.** Presence lore alone reads 0-3% of signs; ruling out goods that were not
  traded removes meanings no word would have taken anyway.
- **What works is knowing how each good behaves in the records** (its unit, typical quantities, sex marks, abundance), and
  only if that description is accurate to ~10-15%. Measured on other tablets of an already-read archive it reads 35-44%
  of Linear B commodity signs exactly; hand-written lore 17-32%; lore from a neighbouring archive 11-23%.
- **Kinds come from the format, not the lore**, wherever the format marks them: a no-lore rule (sex marks -> animal,
  fractions -> crop, else people) beats or equals the lore on crops / animals / people in Linear A and four Linear B
  archives. In Sumerian, where goods are words with units, the lore adds a little (+7 points at kind level).
- **Choosing the good within a kind ('oil rather than wine')** works modestly in Sumerian (about 3x chance on the test
  archives, 2.6x and p 0.06 on Girsu) and at one of two Linear B palaces with hand lore; it needs ~250 tablets to show.
- **At word level the sentence itself fails** (Z187, Linear B): goods words sit on their own goods' tablets, but among
  the words most tied to oil tablets only 1 in 34 means oil; the rest are the names and terms of the oil office.
- **For Linear A it does not work:** its records barely separate the crop signs from each other (balanced accuracy 0.275,
  chance 0.17), its corpus is far below 250 tablets, and the one apparent hit (Z165, 5 of 10) was luck of one lore file.

## What was tested (all pre-registered before any fit; keys in data/z157_key.json ... data/z191_key.json)

| Test | Unknowns | Lore | Known answer | Result |
|---|---|---|---|---|
| Z157 | Sumerian written forms (no goods signs) | 29 traded goods: measure, size, abundance; 8 absent look-alikes | ORACC lemmas | 0.14 of 28 goods found (bar 0.5); 0.04 at Linear A size |
| Z157 it. 2 | same, tuned on Girsu | + goods recorded together, context vectors, goods-word pool | held-out archives | 0.14 again |
| Z158 | Linear B commodity signs (measure signs visible) | 26 goods, informed (best case) | standard sign meanings | 0.23 Pylos, 0.17 Knossos (bar 0.5) |
| Z159 | same, top-3 lists, Linear A-like observables | same | same | 0.36-0.49 of goods have the right sign in their top 3 (bar 0.5; chance 0.10) |
| Z160 | same, coupled model, Gibbs marginals | + family / together pairs | same | coupling lowers the lists (0.47 -> 0.38) |
| Z161 | Linear A fractions | - | dry vs liquid known signs | no clear measure class (p 0.06) |
| Z162 | Linear B signs, lore built up rung by rung | presence ... oracle | same | presence alone 0.03; my lore 0.32; oracle lore 0.75 exact |
| Z163 | Linear B signs | lore measured at the other palace | same | 0.11-0.23: does not carry |
| Z164 | Linear A's 10 secure commodity signs hidden among 73 | Minoan inventory | Linear B equivalences | 1 of 10; rare unknown signs take the crops |
| Z165 | same, small-sample shrinkage chosen on Linear B | same | same | 5 of 10 (p 0.0005), top-3 0.7, but only at the level of kinds |
| Z166 | same, lore built up rung by rung | Minoan inventory | same | all 5 hits come from the size lists; abundance drops them to 3 |
| Z167 | same, 300 lore files differing by one size bucket | perturbed | same | median 2 of 10; 5 of 10 was luck of one lore file |
| Z168 | kind of each known sign (crop / animal / people) | lore vs a no-lore rule | same | rule 9 of 11, lore 4 of 11; lore never better |
| Z169 | Linear B signs | oracle lore with e% errors | standard sign meanings | halves at ~15-20% error; my lore = 25-40% error |
| Z170 | same | 30% error in one detail at a time | same | (corrected by Z171: unequal noise) |
| Z171 | same | one detail shuffled among goods | same | every detail costs 0.16-0.41; measuring unit leads at Pylos, abundance at Knossos |
| Z172 | same | 'oracle' lore measured on the palace's OTHER tablets | same | 0.44 Pylos, 0.35 Knossos: the in-sample oracle (0.75 / 0.52) was overfitted |
| Z173 | Linear B signs, kind only | lore vs a no-lore rule | same | lore wins only by naming cloth, metal, equipment; on crops / animals / people the rule wins (post hoc) |
| Z174 | Thebes, Mycenae + Tiryns (new archives) | same | same | confirmed: rule 6/6 and 6/7, lore 4/6 and 1/7 |
| Z175 | Linear B and A signs: right good once the kind is right ('oil rather than wine') | hand lore, held-out lore | same | hand lore 2.4x chance at Pylos, 1.55x at Knossos; lore measured in the records 3.5-3.9x |
| Z176 | same | hand lore with / without / only abundance | same | 'how much was traded' helps find the kind, not the good (alone: 2.3x Pylos, 0.67x Knossos) |
| Z177 | same, Linear A-like observables | with / without sizes, sex marks | same | typical quantities choose within a kind (+0.8-1.0x chance); sex marks only find the kind |
| Z178 | six crop signs, Linear A and B, no lore | - (ceiling: how different the records are) | sign meanings | Linear A 0.275, Linear B 0.31-0.36 balanced (chance 0.17): the records barely tell crops apart |
| Z179 | 26 Linear A signs of unknown meaning | none (format rule) | (candidate list) | crop 14 (*304, *308, *301, *306, *904 ...), people 12; vessel and talent signs flagged |
| Z180 | same rule, 15 threshold pairs | none | LA known, LB | robust (LB 0.72-0.83); *304, *301, *306, *312 flip with the threshold |
| Z181 | Sumerian words, kind only | lore vs a no-lore unit rule | ORACC lemmas | lore 0.66, rule 0.59: a small edge (bread, beer, reed are counted but not animals) |
| Z182 | same, controls | shuffled lore; best possible unit rule | same | edge is real: shuffled 0.28, best unit rule 0.59 |
| Z183 | Sumerian words, right good once the kind is right | lore vs shuffled lore | same | 2.8-4.2x chance (p 0.02-0.04): cheese, beer, malt, garlic, silver, wool right; oil -> cheese |
| Z184 | same, 34 / 100 / 250 tablets | same | same | shows only at 250 tablets; at Linear A's 34 too few words |
| Z185 | Sumerian words, lore details removed one at a time | ablations | same | the measuring units carry it; abundance nothing; my size lists seemed to hurt (post hoc) |
| Z186 | Girsu archive | full vs no size lists | same | not confirmed (level); full lore within kind 2.6x, p 0.06: weaker than on the test archives |
| Z187 | Linear B words, by the goods on their tablets | 'oil on the tablet -> oil word' | 20 known goods words | goods words do sit with their goods (0.80) but are 1 in 34 of the words on oil tablets |
| Z188 | same, plus 'stands before the sign' and 'frequent' | same | same | precision only 0.075 (3 of 40) |
| Z189 | same 40 words against the independent word-class key | - | wide Linear B key | post-hoc 'they describe goods' not confirmed (0.34 vs 0.20, p 0.06); places largest group |
| Z190 | Linear A, CAPm read correctly | (sensitivity) | Linear B equivalences | harmless: CAP becomes animal; rule 10 vs lore 5 of 11; nothing else moves |
| Z191 | parser fixed, Z164-Z180 rerun | - | - | as Z190: no conclusion changes; Z166 R4 0.4, Z179 25 unknown signs |

## Lessons for the method
1. **The optimiser was never the limit.** Exact assignment, MILP, local search and Gibbs sampling all find their
   optimum; the optimum is wrong when the evidence tying a form to a good is thin. A hard one-to-one rule hurts when
   goods look alike (one confusion becomes two errors); coupling goods recorded together hurt too (Z160).
2. **Presence is the weakest kind of lore** (Z159, Z162): the hard choice is among goods that WERE traded.
3. **The useful lore detail is whatever the script writes next to the goods** (Z171, Z177, Z185): units in Sumerian,
   typical quantities in Linear B; abundance mostly helps find the kind, not the good (Z176). Every detail matters, and
   errors in any of them cost a lot (Z169-Z171).
4. **In-sample checks flatter.** The 'oracle' that read 52-75% had seen the tablets it read; held out, 35-44% (Z172).
   Two post-hoc findings did not survive confirmation (Z170 ranking, Z185 size lists).
5. **Small corpora hide real signals** (Z184): even where the idea works, ~250 tablets are needed to tell it from
   shuffled lore.

## Linear A specifically
- Known signs hidden among 73 (Z164-Z167): rare unknown signs take the crops; with shrinkage 5 of 10, but only at kind
  level and only for one lore file (median 2 of 10 over small changes).
- The lore sorts kinds worse than the format rule (4 vs 9 of 11, Z168); Linear A fractions barely separate dry from
  liquid goods (Z161, p 0.06); the six crop signs are barely separable at all from what is written (Z178).
- Deliverable without lore (Z179, Z180): a crop / people candidate for 26 unknown commodity signs by the format rule,
  robust to its thresholds except *304, *301, *306, *312; vessel signs (*401, *412) and the talent sign (*118) get a
  wrong kind by construction; CAPm is goat (parsing fixed and all Linear A tests rerun in Z191; no conclusion changed).

## Decisions (12 Dec morning, made by the agent at the owner's request)
- **CAPm:** fixed in the parser; Z164-Z180 rerun (Z191); no conclusion changed.
- **Paper:** the Z179 sign kinds and the lore thread stay out of the paper. The paper is about word structure; the kinds
  come from a format rule, not from meaning, and the lore thread produced no Linear A result. Both stay in the repository.
- **No good-level candidate lists** for unknown Linear A signs: Z164, Z167 and Z178 say they would be noise.
- **Next test: proto-cuneiform** (meanings recovered from number systems, the closest known-answer case to Linear A).
  Only one file is needed: cdliatf_unblocked.atf from github.com/cdli-gh/data (86.9 MB), filtered to proto-cuneiform
  ('#atf: lang qpc') and Proto-Elamite ('qpe'). Waiting only on the download go-ahead.
