# Where the decipherment stands (kept up to date)

Last review: 9 Dec 2026, night (after the factor interface, the edition cross-check, the sign-site and word-spread tests, the class gates and the site archaeology). Current counts are in the generated block under "All hypotheses" (from
`data/findings.json`, `data/hypotheses.json` and `data/pvalues.json`; rebuild with `analysis/bigpicture_build.py`).
Every permutation test uses 10,000 draws (`data/perm10k.json`).

## 0a. Update, 11 Dec 2026 afternoon: the method on a script with a known answer (Z153-Z153d)

The lore-prior model behind Z147-Z152 was run on Linear B (Knossos + Pylos) with lore simulated from the answer key, at four corpus sizes and three lore densities, in four pre-registered versions. None reads word kinds at Linear A's size and lore density (528 recurring-word uses, 10% of words with lore): kind accuracy 0.22-0.34 against 0.33 for always guessing the commonest kind. With the full Linear B corpus the best version reaches 0.44-0.50 against 0.29 (Z153 as first specified: 0.17), and even with every other answer given, held-out accuracy is 0.54 (`data/z153c_lb_scaling.json`). Per-archive fits and four answer-free word features (quantity spread, final-sign sibling, document count, cross-site) do not raise that ceiling. Consequence: Linear A word-kind outputs of the Z147 family are unvalidated. Class-level lore was then tested as well (Z153e): Linear A's own class statements, ported unchanged, add at most +0.05 at full size and on their own send every bound word to 'person' (0.24 vs majority 0.28). No tested model, feature set or lore form reads word kinds at Linear A's size on a script whose answer is known. Mycenaean lore written for Linear B (Z155) does not change this: the blind version (no knowledge from reading the tablets, as for Linear A) stays below the majority guess at full size, and removing reader-assigned series letters lowers the best Linear B ceiling from 0.54 to 0.40. A second known-answer script (Z156, Early Dynastic Sumerian accounts with their own lore) fails the same way: the EM model is at or below chance even when given every answer, and the best variant never beats guessing 'person'. The Z147-Z152 Linear A word-kind outputs should be withdrawn as evidence. Files: `data/z153_lb_key.json` … `data/z153d_key.json` (pre-registrations), `data/z153*_lb_scaling.json` (results).

## 0. Update, 9 Dec 2026 daytime: priors first, then tests

The owner asked that all known facts be treated as priors. `notes/priors.md` (from `analysis/make_priors.py`) now lists 74
published claims with sources, status and our tests; `notes/novelty-vs-priors.md` sorts our findings into those that
repeat a published claim (24), test one (32) and have no published counterpart found yet (44). Main points:
- **Language.** Prefix-and-suffix grammar, the e/o pattern, "not Greek" and "one language" were already published
  (Duhoux 1978, Packard 1974, Davis 2026). New screen (`candidatelanguage`): 17 languages respelled the Linear B way;
  the method recovers Greek, excludes Greek and the suffixing agglutinative languages, and finds no language as close
  as two Linear B archives are; respelled Hebrew comes nearest. Eteocretan is too small and Hattic has no corpus.
- **Script history.** Pierini's *34 holds against same-frequency signs (`sign34`), but otherwise the early Knossos
  deposits are not more Minoan than later ones (`knossostime`).
- **Administration.** Schoep's SA-RA2/TE exclusion is beyond chance, but the two terms have different scribes
  (`sarate`). Arithmetic anchors are nearly used up (`totalentries`). At Haghia Triada a seal carries several writing
  hands, against Pope's "scribes did the sealing" (`scribeseal`); Thebes looked one-to-one only on the nodules its editors could group (contrast withdrawn, Z345); its edition may tie
  hands to seals.
- **Scribes and word forms.** The weaker same-scribe sharing of word forms at Haghia Triada (10,000 draws) rests
  largely on which goods and common signs a scribe handled (`languagebylayer`).
- **Blocked.** Literature downloads wait for the browser pane; SigLA sign shapes would need a bulk scrape.

## 1. What the evidence now carries

| Layer | State | Main evidence |
|---|---|---|
| Sound values | Linear B values mostly work for Linear A (support 12 : 1) | Knossos names, Greek -o adaptations, sign company, held-out sign values |
| Language | not Greek (7 : 0); no candidate language identifiable at this size (word matching, vocabulary and name sound profiles all fail or tie, 8 Dec); one language across Crete (5 : 1); does not inflect like Greek (0 : 7) | affix inventory (prefixes as strong as suffixes), word-final e as an ending and o rare, Kober test only at word ends |
| Owner's H-a (Mycenaeans reused the shapes only) | strongly against (0 : 7) | values carry over; the same names are written at Knossos |
| Owner's H-b (words meant different things at different sites) | against (1 : 6) | Linear B shows the same locality; the cross-site tests are not able to tell local meaning |
| Owner's H-c (seal series are chains of provenance) | some support (seals as offices 6 : 0; chains 2 : 0) | rings cross sites; marks per seal |
| Accounting | KU-RO total, KI-RO lists of persons with one unit each (holds), fractions as measures, fixed ration scales, grain words are recipients | arithmetic, ratios, held-out tests |
| Dictionary (9 Dec night) | 656 word types in the evidence ledger. 160 have an exact kind at 80%+, 168 more are a name (person or place) at 80%+. 164 carry a class (82 individuals, 21 groups, formula slots, totals, heading terms); on Linear B 'individual' is right 38–54% (chance 13–24%), 'group' barely beats its base rate. 50 published readings are a separate layer (13 secure), with 6 conflicts flagged. Meanings proper: totals, 'owed', a dozen place names, the MA+RU wool sign | evidence store calibrated on Linear B (90%+ → 92% right blind); second-round list votes 82–84%; name class 85–89%; lists of 6+ entries 83% (53 Linear B words: the weakest tier). `notes/dictionary.md` |
| Per-artifact score (9 Dec) | 104 artifacts of 4+ words: 47% of words read on average (25% on 8 Dec), 25 with none read (33), 52 at least half read (18); harsh mean 0.049 | dark ones: 9 short lists, 6 non-accounts, 6 heading-like, 3 without numbers (`notes/dark-artifacts.md`) |
| Language priors (8 Dec) | matching that requires form and meaning to fit finds Greek in Linear B (24 vs 10.6, p 0.0001; Hebrew 11 vs 7.9, Akkadian 2 vs 3.2) and needs about 40 terms with a semantic field; Linear A has about 15: Greek 4 vs 4.6, Hebrew 2 vs 2.8, Akkadian 2 vs 1.3. No language supported, none excluded by this test | data/language_hyp.json |
| Cultural priors (8 Dec) | in Linear B farm-goods documents the 25 commonest words are terms (23) not names (2); words on 6+ tablets are persons 8–14%; a quantity of 1 marks a person only inside runs of 3+ such entries (72% person or title) | data/concept_prior.json, frequency_prior.json, unit_lists.json |
| Word network (8 Dec) | 1,787 links from account structure; on Linear B a heading's kind cannot be read from its entries, frames of transaction words do not identify meanings, derivation pairs do mark places (Linear A has one); names stay at their site | network |
| Lexicon | roles are stable across documents (68% vs 35% held-out); goods are not (+0.15 vs Linear B +0.50) | goodslexicon |
| Proposals vs the evidence store (9 Dec) | of 97 published proposals with a testable kind, 74% agree with the store (shuffled 34%); persons and places agree, goods etymologies (KU-NI-SU, DA-ME, KI-KI-NA) and minor transaction terms are the open conflicts | data/proposals_vs_store.json |
| Linear B key and gates (9 Dec) | series key 216 → 326 words (Pylos Jn smiths, Knossos As personnel); G2 90%+ right 92% (Knossos alone 88%), 'individual' 61% vs chance 30%, G5 still passed (78% vs 56%) | lb_gold_series.py, gate_blind_lb*.json |
| What a bilingual is worth (9 Dec) | ten glossed words: +1.3 settled kinds (little), language-test power about 49% → 68% (much), and sign values fixed directly | voi.json, language_test.json |
| Published proposals (8 Dec; 9 Dec +23 from the readings layer) | 143 proposals on 130 words: as a whole they fit (0.80 vs 0.38, meanings shuffled 0.43); 51 fit singly, 7 do not, 60 are too rare to judge, 18 untestable. The Davis–Valério heading and 'entity' words and Salgarella's HT 28 names fit where testable | vocabbench |
| Lore and non-administrative texts (9 Dec) | cult and myth names match Linear A words beyond chance (14 vs 3.6 / 5.7), but the long matches are forms of da-ma-te and a-ta-na only; no myth name. Outside the accounts: 154 objects, 271 words, a quarter of them the offering formula, 165 of 172 other words used once; six texts (28 words) are the only possible connected text | lorenames; `notes/non-administrative-texts.md` |
| Phaistos Disc (8 Dec) | under fitted values the Disc behaves like a Linear A text (held-out 43% vs Linear A 42%, Greek 33%), but shape-based values are only weakly supported and generated readings do no better than on scrambled Discs | discdavis, discreadings |
| Usage factors, P0 (9 Dec) | six factors measured the same way on both scripts, Linear B likelihoods shrunk toward 55 Linear A anchors: gate G5 passed (78% leave-one-out vs 56% commonest kind; shuffled anchors 47%; 80%+ bin right 79%) | data/factors.json |
| Owner's first hypothesis: site-bound signs (9 Dec) | complex and Linear A-only signs are single-site far beyond chance (0.44 vs 0.26, p 0.009; 0.43 vs 0.24, p 0.004); shared AB signs are everywhere; Linear B ligatured logograms behave the same way (0.70 vs 0.29). Reading: one syllabary, local accounting signs, not local scripts | data/sign_sites.json, sign_configurations.json |
| Crete-wide vs local words (9 Dec) | formula, transaction and religious words spread across sites; names stay at one (1.2 vs 2.4 sites). Affixes -TI, -TE, -JA, A-, I- pair up beyond chance; JA- only in the formula | data/word_spread.json, affix_ti_ja.json |
| Edition cross-check (9 Dec) | every object annotated green→red; 1,594 of 1,722 checked against Younger's 2024 edition, SigLA or by hand (12 of them known only from SigLA, annotated 9 Dec); four totals, 29 '*304/*308 = oil' labels and the MA+RU monogram corrected | annotations.html, data/corpus_corrections.json |
| Language priors with fine fields (9 Dec) | 27 terms with published meanings and Linear B fine fields: no language beats shuffled (Greek 5 vs 3.5, Akkadian 4 vs 2.6; Hittite, eDiAna Anatolian, Melchert's Cuneiform Luvian, Hurrian, Etruscan, Elamite 0). Power about 40%: no signal at this size | data/language_fine.json |
| Minoan administration (9 Dec) | Minoan hands (HT, KH, ZA) and HT rooms keep no commodity departments; Mycenaean archives matched to the same hand profile do (kappa 0.06/0.03/-0.11 vs 0.35-0.99); the HT specialists were the seal-holders (0.76) | data/specialisation.json |
| Archaeology per site (9 Dec) | 33 findspots described (buildings, uninscribed finds, production, cult). Excavated production does not predict the goods a site's tablets record (p 0.83): the tablets track what passed through an office. Outside the archives Linear A sits on sanctuary offerings and on traded objects | data/site_context.json, site_goods_test.json; `notes/minoan-life-by-site.md` |
| Second test bed, G3 (9 Dec) | the Cypriot syllabary holds Greek (Marion, Kurion) and non-Greek Eteocypriot (Amathus): vowel profiles separate them and put Linear A with Eteocypriot (98% of bootstraps); form matching against a Greek lexicon barely separates them (1.23x vs 1.17x) and stays excluded | data/cypriot_bed.json, cypriot_profiles.json |
| New finds (9 Dec) | KN Zg 57/58 (ivory ring and handle, Knossos, 2024 overview): the handle's run of six fraction signs is the only direct evidence for fraction order (our totals cannot fix fraction values); PK Za 27/28 libation tables; THE 7–12 from SigLA | `notes/recent-finds.md`, data/kn_zg57_58.json |
| Literature check (8 Dec) | all findings labelled: 7 published (replicated), 27 partly published (our test new), 34 unpublished | `notes/2026-12-08-literature-check.md` |

### All hypotheses

<!-- AUTO -->
Generated from the data files: 129 findings (53 hold, 49 open, 19 against, 8 corrections); 280 p-values in the ledger, 168 survive Benjamini–Hochberg at 5%.

| Hypothesis | Support : against (weighted links) |
|---|---|
| H1 Linear B sound values (mostly) hold for Linear A | 12 : 1 |
| H4 The language is not Greek | 8 : 0 |
| H9 Seals stood for offices with fixed procedures | 6 : 0 |
| H25 Knossos Linear B preserves Minoan names | 6 : 0 |
| H2 One language across Minoan Crete | 6 : 1 |
| H19 Prefixes A- and I- are grammar | 5 : 0 |
| H21 Conventions are set by the settlement | 7 : 2 |
| H11 KU-RO means 'total' | 4 : 0 |
| H7 The libation formula is a fixed liturgy | 3 : 0 |
| H13 Fraction signs are measures | 3 : 0 |
| H8 A-DI-KI-TE names Dikte | 2 : 0 |
| H12 KI-RO marks a shortfall | 2 : 0 |
| H14 SA-RA₂ is a store or allocation | 2 : 0 |
| H20 Seals trace chains of handling between sites | 2 : 0 |
| H29 KU-NI-SU is a Semitic loan for emmer | 2 : 0 |
| H31 Allotments followed fixed ration scales | 2 : 0 |
| H34 Minoan had three basic vowels, a, i and u | 2 : 0 |
| H10 Roundels are receipts naming people | 1 : 0 |
| H26 RI-KA-TA is Lyktos | 1 : 0 |
| H32 Linear A D was a fricative close to l/r | 1 : 0 |
| H33 The P, J and Z series had other values in Linear A | 1 : 0 |
| H22 Regional spelling or dialects | 1 : 1 |
| H35 Related to a Semitic language | 0 : 0 |
| H6 Related to an Anatolian language | 1 : 1 |
| H24 The Egyptian 'Keftiu' spell is Minoan | 0 : 0 |
| H15 Grain-linked words are recipients | 2 : 3 |
| H28 Cretan Hieroglyphic writes the Linear A language | 1 : 2 |
| H30 Minoan put the verb first (VSO) | 0 : 1 |
| H16 Scribes specialised by goods | 1 : 3 |
| H36 Scribes did the sealing themselves | 0 : 2 |
| H17 The Phaistos Disc is in the Linear A language | 1 : 3 |
| H27 Look-alikes of Greek place names reveal Linear A words | 0 : 2 |
| H3 Words meant different things at different sites | 1 : 7 |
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
3. The full KN Zg 57/58 edition (Anetaki II): the handle's six fraction signs in order would be a hard constraint on fraction values for all 160 documents with fractions (H13); the ring's sign groups have few parallels, so little vocabulary gain.
4. More offering texts from west Crete: is the formula pan-Cretan?
5. Linear A terms with a known field (now 27; 40+ needed for 74% power): every new secure reading raises the power of the language test more than any new lexicon does.

## 4. Next steps without new data

- (9 Dec) The bottleneck is no longer lexicons (Greek, Hebrew, Akkadian, Hittite, Luwian, Ugaritic, Hurrian are in) but
  Linear A terms with a semantic field. Raise that number from internal evidence: totals, owed, heading terms, place
  derivatives (-JA, -TI), the wool monogram; then re-run the language test.
- (9 Dec) Classes need their own Linear B-calibrated rates (done for individual, group, total); the next class check is
  place-derived forms (-JA, -TI) against Linear B ethnics (-ja, -jo).
- (9 Dec) Done: the 12 SigLA-only documents are annotated; *304/*308 'oil' labels fixed on all 29 objects (sign-by-sign alignment).

- A document grammar (heading – entries – total) to find the words outside that frame; two-word entries are too
  few (18) to settle modifier order, so this needs a different angle.
- The S/T-final place-name lead: tested 8 Dec on later model labels and rejected (finding `splaces`).
- Word-final e as an ending (9 Dec, `co/e_endings.py`): -TE leans to the offering texts (0.39 vs 0.21 of types, p 0.007), -ME perhaps (p 0.015), -RE/-SE/-NE do not (-RE are names). Linear B control (`co/e_endings_lb.py`): there the leaning endings are the dative -ne and the allative -de, cases of the recipient and destination; so -TE may mark the place or recipient of an offering; but without Dikte and the -MA-TE pair the lean drops to p 0.057, so it is a weak lead.
- Keep every new test at 10,000 draws with a Linear B control at Linear A's size, and check the power of every
  negative result before calling it 'against' (three were downgraded to 'open' or qualified on 8 Dec).
- Most published word meanings are libation glosses or etymologies chosen to fit known contexts; the bench can
  only filter those. New published proposals can be added to `analysis/vocab_bench.py` as they appear.
