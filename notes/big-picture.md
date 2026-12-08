# Where the decipherment stands (kept up to date)

Last review: 8 Dec 2026, small hours. Numbers come from `data/findings.json` (64 findings: 28 hold, 27 open,
7 against, 2 corrections), `data/hypotheses.json` (weighted support / undermining links) and
`data/pvalues.json` (130 p-values, 75 survive Benjamini–Hochberg). Every permutation test now uses 10,000 draws
(`data/perm10k.json`).

## 1. What the evidence now carries

| Layer | State | Main evidence |
|---|---|---|
| Sound values | Linear B values mostly work for Linear A (support 12 : 1) | Knossos names, Greek -o adaptations, sign company, held-out sign values |
| Language | not Greek (6 : 0); one language across Crete (5 : 1); does not inflect like Greek (0 : 7) | affix inventory (prefixes as strong as suffixes), vowel positions, Kober test only at word ends |
| Owner's H-a (Mycenaeans reused the shapes only) | strongly against (0 : 7) | values carry over; the same names are written at Knossos |
| Owner's H-b (words meant different things at different sites) | against (1 : 6) | Linear B shows the same locality; the cross-site tests are not able to tell local meaning |
| Owner's H-c (seal series are chains of provenance) | some support (seals as offices 6 : 0; chains 2 : 0) | rings cross sites; marks per seal |
| Accounting | KU-RO total, KI-RO shortfall, fractions as measures, fixed ration scales, grain words are recipients | arithmetic, ratios, held-out tests |
| Word kinds | persons, places, transaction terms and formula words can be told apart from usage (71% vs 26%, Linear B control 46% vs 25%) | roles3 |
| Lexicon | roles are stable across documents (68% vs 35% held-out); goods are not (+0.15 vs Linear B +0.50) | goodslexicon |

## 2. What a vocabulary guess can and cannot be checked against

Checkable on every document: a word's place (heads, closes, entry with a quantity), arithmetic for totals,
whether a person stands in a list with a quantity, closeness to a named place, the findspot (offering object or
clay). Not checkable: which goods a word names (Linear A writes goods with signs), and the meaning of formula
words (they are defined by where they are found). The vocabulary bench (`analysis/vocab_bench.py`) applies the
checkable rules with two nulls and works on Linear B with known meanings.

So: guesses at **kinds and roles** can be made and tested now; guesses at **meanings of words** can be tested
only for totals, persons and places, and only as groups. Published meanings from outside Linear A pass as a group
(0.69 vs 0.43 with meanings shuffled, p 0.0006); single words rarely can.

## 3. What would move things most (from the hypothesis graph's future finds)

1. A bilingual (T1) — fixes values and meanings at once.
2. Personnel lists outside Haghia Triada: about 60 persons (some 11 tablets) would test the -RE/-RU name ending.
3. The KN Zg 57/58 readings: the longest non-accounting text and a sequence of six fraction signs.
4. More offering texts from west Crete: is the formula pan-Cretan?

## 4. Next steps without new data

- Feed more published meanings into the bench (most remaining proposals are libation glosses or were chosen to fit
  known contexts; Nagy 1963's Greek-like headings and Davis 2026's Anatolian comparisons are the next sets).
- A document grammar: heading – entries – total, and what the words outside that frame are.
- Keep every new test at 10,000 draws, with a Linear B control at Linear A's size.
