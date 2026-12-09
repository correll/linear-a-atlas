# Where the decipherment stands (kept up to date)

Last review: 8 Dec 2026, afternoon (after the constraint-optimisation steps 16–27). Current counts are in the generated block under "All hypotheses" (from
`data/findings.json`, `data/hypotheses.json` and `data/pvalues.json`; rebuild with `analysis/bigpicture_build.py`).
Every permutation test uses 10,000 draws (`data/perm10k.json`).

## 1. What the evidence now carries

| Layer | State | Main evidence |
|---|---|---|
| Sound values | Linear B values mostly work for Linear A (support 12 : 1) | Knossos names, Greek -o adaptations, sign company, held-out sign values |
| Language | not Greek (7 : 0); no candidate language identifiable at this size (word matching, vocabulary and name sound profiles all fail or tie, 8 Dec); one language across Crete (5 : 1); does not inflect like Greek (0 : 7) | affix inventory (prefixes as strong as suffixes), word-final e as an ending and o rare, Kober test only at word ends |
| Owner's H-a (Mycenaeans reused the shapes only) | strongly against (0 : 7) | values carry over; the same names are written at Knossos |
| Owner's H-b (words meant different things at different sites) | against (1 : 6) | Linear B shows the same locality; the cross-site tests are not able to tell local meaning |
| Owner's H-c (seal series are chains of provenance) | some support (seals as offices 6 : 0; chains 2 : 0) | rings cross sites; marks per seal |
| Accounting | KU-RO total, KI-RO lists of persons with one unit each (holds), fractions as measures, fixed ration scales, grain words are recipients | arithmetic, ratios, held-out tests |
| Dictionary (9 Dec, steps 16–47) | 359 of 995 word types have an entry. 158 have an exact kind at 80%+ (112 persons, 22 signs, 10 places, 9 accounting words, 5 formula words); 153 more are known to be a name (person or place) at 80%+; 39 are probable. 21 are groups of people, not individuals. Meanings proper: totals, 'owed', a dozen place names | evidence store calibrated on Linear B (90%+ → 92% right blind); second-round list votes 82–84%; name class 85–89%; lists of 6+ entries 83% (53 Linear B words: the weakest tier). `notes/dictionary.md` |
| Per-artifact score (9 Dec) | 104 artifacts of 4+ words: 47% of words read on average (25% on 8 Dec), 25 with none read (33), 52 at least half read (18); harsh mean 0.049 | dark ones: 9 short lists, 6 non-accounts, 6 heading-like, 3 without numbers (`notes/dark-artifacts.md`) |
| Language priors (8 Dec) | matching that requires form and meaning to fit finds Greek in Linear B (24 vs 10.6, p 0.0001; Hebrew 11 vs 7.9, Akkadian 2 vs 3.2) and needs about 40 terms with a semantic field; Linear A has about 15: Greek 4 vs 4.6, Hebrew 2 vs 2.8, Akkadian 2 vs 1.3. No language supported, none excluded by this test | data/language_hyp.json |
| Cultural priors (8 Dec) | in Linear B farm-goods documents the 25 commonest words are terms (23) not names (2); words on 6+ tablets are persons 8–14%; a quantity of 1 marks a person only inside runs of 3+ such entries (72% person or title) | data/concept_prior.json, frequency_prior.json, unit_lists.json |
| Word network (8 Dec) | 1,787 links from account structure; on Linear B a heading's kind cannot be read from its entries, frames of transaction words do not identify meanings, derivation pairs do mark places (Linear A has one); names stay at their site | network |
| Lexicon | roles are stable across documents (68% vs 35% held-out); goods are not (+0.15 vs Linear B +0.50) | goodslexicon |
| Published proposals (8 Dec) | 120 proposals from 14 sources: as a whole they fit (0.80 vs 0.35, meanings shuffled 0.43); 39 fit singly, 7 do not, 52 are too rare to judge | vocabbench |
| Lore and non-administrative texts (9 Dec) | cult and myth names match Linear A words beyond chance (14 vs 3.6 / 5.7), but the long matches are forms of da-ma-te and a-ta-na only; no myth name. Outside the accounts: 154 objects, 271 words, a quarter of them the offering formula, 165 of 172 other words used once; six texts (28 words) are the only possible connected text | lorenames; `notes/non-administrative-texts.md` |
| Phaistos Disc (8 Dec) | under fitted values the Disc behaves like a Linear A text (held-out 43% vs Linear A 42%, Greek 33%), but shape-based values are only weakly supported and generated readings do no better than on scrambled Discs | discdavis, discreadings |
| Literature check (8 Dec) | all findings labelled: 7 published (replicated), 27 partly published (our test new), 34 unpublished | `notes/2026-12-08-literature-check.md` |

### All hypotheses

<!-- AUTO -->
Generated from the data files: 70 findings (30 hold, 31 open, 7 against, 2 corrections); 161 p-values in the ledger, 100 survive Benjamini–Hochberg at 5%.

| Hypothesis | Support : against (weighted links) |
|---|---|
| H1 Linear B sound values (mostly) hold for Linear A | 12 : 1 |
| H4 The language is not Greek | 7 : 0 |
| H9 Seals stood for offices with fixed procedures | 6 : 0 |
| H25 Knossos Linear B preserves Minoan names | 6 : 0 |
| H21 Conventions are set by the settlement | 7 : 2 |
| H2 One language across Minoan Crete | 5 : 1 |
| H19 Prefixes A- and I- are grammar | 4 : 0 |
| H11 KU-RO means 'total' | 4 : 0 |
| H15 Grain-linked words are recipients | 6 : 2 |
| H7 The libation formula is a fixed liturgy | 3 : 0 |
| H13 Fraction signs are measures | 3 : 0 |
| H14 SA-RA₂ is a store or allocation | 3 : 0 |
| H8 A-DI-KI-TE names Dikte | 2 : 0 |
| H12 KI-RO marks a shortfall | 2 : 0 |
| H16 Scribes specialised by goods | 2 : 0 |
| H20 Seals trace chains of handling between sites | 2 : 0 |
| H29 KU-NI-SU is a Semitic loan for emmer | 2 : 0 |
| H31 Allotments followed fixed ration scales | 2 : 0 |
| H34 Minoan had three basic vowels, a, i and u | 2 : 0 |
| H10 Roundels are receipts naming people | 1 : 0 |
| H26 RI-KA-TA is Lyktos | 1 : 0 |
| H32 Linear A D was a fricative close to l/r | 1 : 0 |
| H33 The P, J and Z series had other values in Linear A | 1 : 0 |
| H22 Regional spelling or dialects | 1 : 1 |
| H6 Related to an Anatolian language | 1 : 1 |
| H24 The Egyptian 'Keftiu' spell is Minoan | 0 : 0 |
| H28 Cretan Hieroglyphic writes the Linear A language | 1 : 2 |
| H30 Minoan put the verb first (VSO) | 0 : 1 |
| H17 The Phaistos Disc is in the Linear A language | 1 : 3 |
| H27 Look-alikes of Greek place names reveal Linear A words | 0 : 2 |
| H3 Words meant different things at different sites | 1 : 6 |
| H5 Mycenaeans reused the shapes only | 0 : 7 |
| H23 Inflects like Greek | 0 : 7 |
<!-- /AUTO -->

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
3. The KN Zg 57/58 readings (final publication forthcoming; the 2024 overview gives none): the ring is a ritual inventory, mostly logograms in panels with about 15 sign groups, not prose; the handle's run of six fraction signs would test the fraction values (H13).
4. More offering texts from west Crete: is the formula pan-Cretan?

## 4. Next steps without new data

- A document grammar (heading – entries – total) to find the words outside that frame; two-word entries are too
  few (18) to settle modifier order, so this needs a different angle.
- The S/T-final place-name lead: tested 8 Dec on later model labels and rejected (finding `splaces`).
- Word-final e as an ending: which e-endings (-ME, -TE, -RE, -SE, -NE) go with which contexts, once more pairs exist.
- Keep every new test at 10,000 draws with a Linear B control at Linear A's size, and check the power of every
  negative result before calling it 'against' (three were downgraded to 'open' or qualified on 8 Dec).
- Most published word meanings are libation glosses or etymologies chosen to fit known contexts; the bench can
  only filter those. New published proposals can be added to `analysis/vocab_bench.py` as they appear.
