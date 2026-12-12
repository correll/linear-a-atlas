# Overnight 11-12 Dec 2026: the owner's goods-inventory idea

Owner, 11 Dec (~21:55 local): "if I know that they traded oil, then oil is a likely word. If there is no oil, then not.
... you can try other languages to learn how to optimize."

## What was tested (all pre-registered before any fit; keys in data/z157_key.json ... data/z186_key.json)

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

## What the numbers say

1. **The optimiser was never the limit.** Exact assignment, MILP and local search all find their optimum; the optimum
   is wrong because the evidence that ties a particular form to a particular good is thin.
2. **Presence alone barely helps.** Adding absent look-alikes (iron, camel, rice ...) to the inventory costs only
   0.02-0.07 in the candidate lists: absent goods have no form in the texts, so ruling them out removes meanings no
   word would have taken anyway. The hard choice is among the goods that WERE traded.
3. **Lore must distinguish, not only list.** Goods that the lore describes alike (barley and figs; goat and pig;
   lamb, cattle, donkey) swap places. What separates them in the data: how they are measured (dry / liquid / weight,
   which Linear A does not write), relative abundance, and which goods are recorded together.
4. **A hard one-to-one rule hurts** when the scores cannot tell goods apart (greedy beat the exact assignment in every
   Z158 cell): one confusion becomes two errors.
5. **There is real signal**: every arm beats shuffled lore by a wide margin (top-3 0.36-0.49 vs 0.10). Lore narrows a
   commodity sign to a short list; it does not read it.

## The one positive result, and its limit
Z162 suggested the idea is sound in principle: lore describing each good's behaviour in the records precisely
(measure, sizes, sex marks, abundance) read 52-75% of Linear B's commodity signs exactly. But that lore was measured on
the very tablets it read; measured on the same palace's other tablets it reads 35-44% (Z172). That is the honest
ceiling, and it needs an archive that is already read. Everything
short of that oracle falls far below: hand-written lore 0.17-0.32, lore measured at the neighbouring palace 0.11-0.23,
presence alone 0.00-0.03. How precise is precise enough (Z169): with 10% error in the lore
(measure mix, sizes, sex, abundance) Pylos drops from 0.75 to 0.54, with 20% to 0.39; my hand-written lore behaves
like 25-40% error. Lore accurate to about 10% can only be measured from the records being read. No single detail is the key: shuffling
any one of them among the goods (measuring unit, typical quantities, abundance, sex marks) costs 0.16-0.41 (Z171). Inside Linear A (Z165) the lore sorts signs into kinds (crops and liquids, animals, people) and
gets 5 of 10 known signs, but all six crops and liquids share one candidate list: it cannot say which sign is oil and
which is wine. And the 5 of 10 itself is fragile: it comes entirely from my hand-written size lists, and lists that differ
by one size bucket give a median of 2 of 10 (Z166, Z167). Even the kind-level sorting is not the lore's doing: a rule
with no lore (sex marks mean animal, fractions mean crop, otherwise people) gets 9 of 11 known signs, the lore 4 (Z168). Linear A's fractions do not clearly separate dry from liquid goods (Z161), which is the observable that
made the difference in Linear B.

## Where the idea does work (Z181-Z183)
On Sumerian words (test archives, never used to write or tune the lore) the lore beats every unit rule at sorting words
into kinds (0.66 vs 0.59; shuffled lore 0.28), and once the kind is right it picks the right good at about 3 times
chance (cheese, beer, malt, garlic, silver, wool; p 0.02-0.04; on the Girsu archive 2.6 times, p 0.06). It still misses oil (taken as cheese) and cannot tell
sheep, lamb, pig and donkey apart. In a script that writes goods as words with units, the owner's idea gives a real but
modest signal, but it needs about 250 tablets to show (Z184; at Linear A's 34 it is lost among too few words). In
Linear A, whose records show only fractions and counts, the same lore gives nothing beyond the format.

## The ceiling, without any lore (Z178)
Even a perfect description of each crop cannot do better than the records allow. From what a Linear A tablet records
for each use (a fraction or a count, and the size of the number), wheat, figs, olives, oil, wine and cyperus can be told
apart at a balanced accuracy of 0.275 (chance 0.17); Linear B with the same view is at 0.31-0.36. So 'oil rather than
wine' is possible at best for about one use in three or four, in either script.

## Open for the owner
- A further known-answer script where meanings were recovered from number systems: proto-cuneiform (CDLI/ORACC) or
  Proto-Elamite. Needs a download; not done without the owner's go-ahead.
- Z179 gives a no-lore crop / people candidate for 26 unknown Linear A commodity signs (data/z179_la_sign_kinds.json),
  with its known-answer accuracy; whether any of it belongs in the paper is the owner's call.
- Whether to apply the candidate-list method to Linear A's commodity signs of unknown meaning (*304, *305, *308 ...).
  Not recommended as it stands: Z164 shows rare unknown signs win the crops by chance, and Z165 shows the lists separate
  kinds, not goods. At most: 'this unknown sign behaves like a crop / an animal / people', with the Z165 hit rate.
