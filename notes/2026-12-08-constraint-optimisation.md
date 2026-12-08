# Vocabulary as constraint optimisation: report on the first day (8 Dec 2026, steps 16–32)

Plan: `CLAUDE.md`. Every number below is in a data file named in the `meaningsearch` finding.

## What was built
- **Evidence store** (`data/evidence.json`): one row per word and piece of evidence, each with the rate at which that
  kind of evidence is right on Linear B; combined per word into a kind and a probability. Shown on every word page
  and on `lexicon.html`.
- **Gates**: a piece of evidence is admitted only if it holds on Linear B (true kinds known), in each archive apart
  (Knossos, Pylos), and on Linear A's own outside-labelled words. A blind run of the whole store on Linear B: words
  given 90%+ are right 92% of the time.
- **Per-artifact score** (`data/artifact_coverage.json`), the owner's metric at the level of kinds.

## Numbers to quote
- 284 of 995 word types have evidence; **122 have a kind at 90%+** (139 at 80%+): 93 persons
  (names or recipient designations), 22 goods/vessel signs or names, 10 places, 9 transaction terms,
  5 formula words. This morning: 65 at 80%.
- 104 artifacts of 4+ words: on average 25% of their words are read at kind level; 18 are half or more
  read; 33 are dark. Harsh global mean 0.036.

## What works (passed its gates)
- List neighbours: a word takes the kind of the labelled words in its lists (81% right in each Linear B archive; 88%
  with two neighbours; 14 of 16 on Linear A's own labels).
- Unit lists: runs of 3+ entries with 1 each hold persons or titles (72%); a lone 1 means nothing.
- Frequency: words on 6+ tablets are rarely personal names (8–14%).
- Meaning-constrained language matching: a form match counts only if the meaning field fits. Finds Greek in Linear B
  (24 vs 10.6, p 0.0001) and not Hebrew or Akkadian.
- Endings separate titles from names in Linear B (73%).

## What failed, and is recorded as such
- A joint solver passing beliefs along lists: passes on Linear B at weak coupling, scores below the commonest kind on
  Linear A's labels. Not used.
- '100+ means place', name-versus-designation from slot features, heading kind from entries, argument frames.
- Language identification for Linear A: Greek 4 vs 4.6, Hebrew 2 vs 2.8, Akkadian 2 vs 1.3. Undecided, because Linear A
  has about ten accounting terms and the test needs about forty words with a known field.

## What the day changed in our picture
- Linear A's lexical (non-name) vocabulary in the accounts is very small: KU-RO, KI-RO and five rarer amount words, two
  or three heading terms. Almost everything else in the accounts is names, recipients and signs.
- Frequent 'persons' with goods-sized amounts (DA-RE, SA-RU, DA-RI-DA, DA-SI-*118) are recipients of allocations; their
  endings are those of the anchored names.
- Sealing words are not the sealer's name: one seal writes several words.
- The dark artifacts are dark for lack of anchors outside Haghia Triada, not for lack of method.

## What would help most
1. One or two identified names at Zakros or Palaikastro (a new Linear B text from east Crete would do): 21 words at
   Zakros, 12 of 13 on PK 1.
2. A value for sign *301 (22 word types, the formula's first word) or *118 (17).
3. The readings of KN Zg 57/58: a ritual inventory with about 15 sign groups beside goods signs — words with a field.
4. Larger glossed lexicons for Luwian, Hittite and Hurrian, to run the language test properly.
5. A Linear B answer key for Thebes, as an independent test bed.
