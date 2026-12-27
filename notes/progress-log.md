# Progress log (moved from CLAUDE.md on 8 Dec 2026; append new entries at the end)

- D1 (first pass): Knossos LB keeps Minoan names (p 0.003 vs Pylos); place-name look-alikes fail the map test;
  RI-KA-TA = Egyptian ri-ka-ta (Lyktos) candidate (chance 0.006); Keftiu names no better than random.
  Next: Eteocretan texts (Gordon 1975 text in lit/texts), Hesychius Cretan glosses with commodity contexts.
- D2 (first pass): vocabulary sharing shows no distance decay (Mantel p 0.21); sacred-landscape test
  inconclusive (Pleiades too sparse). Next: fuller sanctuary list, geolocated transaction network.
- D3 (first pass): rule-based fusion of site/goods/position/object type; 4/4 Knossos names recovered (chance 0.009); with faces merged (7 Dec) 3/3, chance 0.026. Next: add clay fabric and sign-shape hands when available.
- D4 (first pass): regional sign-pattern divergence ≤ genre/KN-PY levels (one language); 49 classifiable words, ~3× at 2× corpus; tablets 8.5 words/50 docs vs graffiti 0.8. Word-order test beyond the formula not done (too little connected text).
- D5 (first pass): Davis's Table 8.2 Disc homomorphs beat permuted (p .027), frequency-matched (p .043) and scrambled-Disc (p .004) controls; earlier 'disc' finding caveated. Cretan Hieroglyphic part waits for a CH corpus (CHIC); Davis Table 9.2 mapping is recorded in the D5 notes.
- D5 CH: Davis Table 9.2 on Civitillo's CH index: passes permuted-value control (p .034) but not frequency-matched (p .56) or scrambled (p .30). Disc survives frequency control (p .043).
- D1 Eteocretan: skipped for now: corpus tiny (5 texts) and our only copy is garbled OCR; PHI Greek Inscriptions (IC III vi, Praisos) has texts if needed. Non-Cretan Egyptian names: 0/8 exact LA matches (control for RI-KA-TA).
- D3 revision: words right before a commodity sign are labelled 'recipient or kind of goods' (31 words): Linear B puts recipients in that slot, so position can't decide. Next for D3: an LB-trained classifier (Knossos/Pylos lists, where classes are known) applied to LA.
- D2 map: 'Word → place' layer (accepted/candidate/weak/rejected anchors) and 'Later place names' (165 Pleiades places) on the home map; data/anchors_map.json.
- Kadmos: works from an article page with ?licenseType=restricted + in-page pdf.js; site throttles (HTTP 202) after ~15 papers. Keep to ~1 paper/min. Remaining list: /home/claude/lit/dg.json minus texts/.
- D6 first pass: data/missing_docs.json; 17/23 of Del Freo 2016–21 new items held; gaps = Khania roundels KH Wc 1001–1025, KH Wa 2000s, KH Wd, HT We dome noduli; KN Zg 57/58 held without readings. Hallager's CMS-Beiheft chapter (Heidelberg Propylaeum) is behind a bot check — owner to open. Kadmos texts: 72 full texts now.
- Run analysis/add_literature_objects.py after build_site_data.py (adds POZg1, SYZb9 as provisional). word_glosses.json from /home/claude/lit/glosses.py. Loanword test: KU-NI-SU 3/3 grain (p .024), can't separate from recipient reading.
- KU ScholarWorks (Younger) PDFs W2100933537 W1608725009 W1916312294 W2098009361 W2060549477 are image scans (no text layer); OCR needs the files in the workspace (tesseract is installed) — base64 transfer too large; use device downloads once the pane's download prompt is accepted. Loading tesseract.js into third-party pages was blocked by the safety check: don't.
- D4 word order: formula_slots.json; first slot most fixed (11/15), can't test VSO. Library: 105 full texts (Valério 2016 thesis first 150 pp).
- Hallager 'The use of seals on the Minoan roundel' (CMS Beiheft) read: 171 roundels (1996) vs 150 in corpus; gap mostly uninscribed. Text in lit/texts_Hallager_CH07.txt (not in OpenAlex list). Browser downloads DO arrive in ~/Downloads, just delayed by minutes.
- OCR route works: browser download (arrives in ~/Downloads after ~1–3 min) → device_stage_files → /home/claude/lit/ocr.sh (tesseract). Done for 5 Younger KU scans. Library 111 full texts; Kadmos complete except W2007851869 (404).
- Run analysis/pvalues_build.py after changing findings (BH ledger on Findings page).
- Offline stretch (no downloads): Hypotheses page now ranks future finds by how many statuses they'd flip (bilingual top). New tests: D~R alternation 5.7× in LA vs 2.6× LB (p .03, weak; H32); nodule marks KU/KA/SI/RO in same mix on all busy seals (refines sealmarks; H9); within-tablet ration constancy (HT 123+124a olives:*308 ≈3.7:1); KI-RO heads unit-entry name lists with KU-RO = count on HT 88/94b/117a (entry p 1e-7, tablet p .20; H12). JA- prefix 'votive' signal is just JA-SA-SA-RA-ME (not recorded). Analysis scripts now copied into analysis/.
- Offline stretch, part 2: sign-company test (signs' in-word neighbours; LB consonant labels group in LA, p .004 freq-stratified; vowels don't, even with merged vowels; P/J/Z series loose → H33 lead). LB validation of role rules: 'followed by a number' = names only 7/19 in LB → label renamed 'local entry word'; headings 38/42 names. Knossos control for same-hand sharing (+20 vs LA +8.5). DI-KI-TE at Palaikastro (3/5 vs 1/21, H8). KU-RO audit split by damage (5 clean far-failures, likely carried totals). Prefix test vs LB whole-site vocab: I- LA-specific, A- excess also in Greek. Words differing in last sign co-occur by site in LB, not LA (H23 down). Findings carry 'added'/'updated' dates + a 'Recent' filter.
- Caution learned: never random-subsample a *vocabulary* for LB controls (breaks word families, gave a false contrast); use whole-site vocabularies or sample texts.
- Tried and dropped (too little data / not usable): LB to-so totals as a KU-RO calibration (60 tablets, almost all damaged or summary); MM→LM IB vocabulary continuity (21 MM word types; 14% vs 20% found later, p .26); east vs west sign-company (135 west words); admin vs votive sign-company (r .12 vs admin halves .13–.46); acrophony of one-sign abbreviations (ρ initial .46 vs overall .43). Sign predictor (company kNN) right 23% vs 7% chance; places RA₂→R, QA→K, TA₂→J. Literature word matching now handles subscripts (SA-RA₂ was being counted as SA-RA).
- Replications on SigLA readings (objects.json 'sigla_reading') now exist for sign company, endings, Knossos names, word-initial rates, prefixes (`analysis/*_sigla.py`). Use them as the standard robustness check for any new language test. Stats page has a 'Linear A against Greek' table built by analysis/structure_compare.py (rerun after changing those tests).
- Data caution: objects.json 'reading' is pyaegean's `translations` line from lineara.xyz (logograms in English, some words replaced by interpretive glosses like 'gives', 'this dedication'). Use 'words', pyaegean tokens or 'sigla_reading' for analysis; the object panel now flags glossed lines.
- Also tried, nothing: affixed-word share votive vs admin (34% vs 34%); writing density by scribe (p .21; broken tablets); acrophony of ligature components (p .11); brute-force values for *301/*118 via LB matches (2-sign words only, uninformative); mythic names (only I-DA, DI-KI-TU).
- Commodity-sign typing by co-occurrence + fraction rate + size (logogram_company): no usable validation (known goods each form their own class); dropped.
- Offline stretch, part 3: Linear A vs Greek structural battery (endings entropy, suffix pairs with -ME, vowel agreement/copy-vowel, word length; Cypriot as a second Greek script) → Stats table; ligatures shared across sites vs words; fractions by hand not site; CH and Disc fail the company test with Davis values; KI-RO lists recur with KU-PA₃-NU (exploratory). p-ledger skips rows with "kind": "control" or "exploratory". Findings have a sigla_replication field (badge). Object panel flags glossed reading lines. H8 reworded ("names Dikte"). Notes for the owner: notes/2026-12-07-offline-tests.md.
- Caution learned: the two faces of one tablet (HT 7a/7b…) are separate objects; in pairwise or nearest-neighbour tests they share hand, words and goods and inflate results. Exclude same-base pairs (re.sub(r'[a-e]$','',id)). Applied to scribegoods (+8.5 → +6.6, still p .034; MI holds with faces merged).
- Correction: /home/claude/dl/dbas/ht_seals.txt 'marks' field (e.g. RO=4/KA=4 for seal 11) is NOT a nodule count; use the corpus (objects.json seal + one-sign reading) or ht_catB.txt (nodule ranges). The nodulemarks finding was rebuilt on those (seal-specific mixes, p 7e-6) and its earlier "same mix" claim withdrawn.
- Conditional entropy of the next sign within words: LA 3.42 vs Greek 3.22–3.38 bits at equal size; uninformative.
- Genre (offering objects vs tablets), part 4: religious word families begin with I-/JA-/U- 33% vs 11% (LB religious series 5% vs 4%), are longer (3.6 vs 2.9 signs; LB 3.7 vs 3.6), and travel between sites more (0.73× vs 0.37× random; LB reverse 0.22× vs 0.50×); endings and compound-like words do not differ by genre. A-/JA- alternate on the same stems (3 vs 0.36). The Stats 'Linear A against Greek' table now has nine rows.
- Signs over/under-used in offering texts (JA, *301, I, WA up; KU, RO, RI down) mostly reflect the formula and KU-RO; not recorded. Religious I-/JA- words rarely have a bare form attested (I- 3/15, JA- 1/15). Rings use the KU/KA/SI/RO set more (7/9 vs stones 10/21, p .23; lead).
- Caution learned: entry-level permutations overstate tests where entries cluster on tablets (fractions by hand p .0003 → .04 when whole tablets are shuffled). Prefer tablet-level shuffles.
- Correction: loanwords KU-NI-SU 3/3 → 2/2 tablets (faces of HT 86 counted twice). roles2 document counts also count faces separately; re-run with faces merged is pending (would change word_roles2.json and dependent tests).
- roles2 faces trial (/tmp/roles2_faces.py): no role changes, 6 single-tablet words drop (PA-RA-NE → Knossos check 3/3), 125 words. Adopted 7 Dec (roles2.py merges faces; endingsroles re-run: final sign p 0.034 → 0.054, vowel p 0.15). Note roles2.py writes anchors/word_roles2.json relative to cwd (run from /home/claude/work).
- End of offline stretch (7 Dec, ~21:00). Mac repo ahead of origin by ~210 commits: owner to git push. Start next session from notes/2026-12-07-offline-tests.md ('Corrections and lessons', 'Next steps').

- 7 Dec (evening): Knowledge graph (Direction 8). `analysis/knowledge_build.py` → `data/knowledge.json`; seed of literature claims in `knowledge_seed.py` (paraphrase only, refs + local work ids; PROJECT list = our findings as grammar statements); rules R1–R14 in `knowledge_rules.py` (+R12/R13 in `knowledge_signs.py`); corpus measures in `knowledge_measure.py`. Rebuild after any change to findings/roles/words. New findings: affixinventory (prefix vs suffix signal, KN size-matched control, SigLA), nameendings (persons in 'word 1' lists end -RE/-RU/-U; KN control -o). Site: #/knowledge page.

- 7–8 Dec night: robustness battery. `analysis/robust/record.py` → `data/robustness.json` (shown under each finding). Zakros tablets mislabelled 'Stone vessel' by pyaegean → `analysis/support.py`. Rebuilt missing scripts: sign_neighbors_controls.py, series_cohesion.py, formula_slots.py; saved glosses.py, size_measured.py, affix_kn_subsets.py; prefix_lb.py guarded (`if __name__`). Status changes: formula (Palaikastro only), kober restated (word-end consonant effect, holds), nodulemarks/rings → open, votiveinitials/vowelagree → holds, alternations stays open (p 0.03). See notes file.
- 8 Dec (small hours): roles3 (word kind from usage against outside labels; `analysis/roles3.py`, Linear B control `analysis/roles3_lb.py`), power for name endings outside HT (`analysis/power_new.py`), chdiscstructure, greekadaptation; knowledge graph gets `usage_suggests` and adaptation as R17 lines; T15–T17 future finds.
- 8 Dec (night): owner asked for 10,000 permutations wherever feasible → `data/perm10k.json` ledger, `analysis/robust/setp.py` (edit a finding row + log). alternations corrected with a frequency-kept null. New: vocabulary test bench (`analysis/vocab_bench.py`, finding vocabbench), blind goods-loan test (`analysis/loan_goods.py`). Rule from now on: new permutation tests use 10,000 draws unless the run would take more than ~10 min.
- 8 Dec (early morning): goodslexicon (roles learnable, goods not), vocab bench v2 (meanings-shuffled null, arithmetic for totals, Linear B control), kiro and affixinventory → holds, vowelposition refined (late vowel is e alone; e-signs likeliest added endings, p 0.004; o rare), Strongest filter on Findings, `notes/big-picture.md` (+ `analysis/bigpicture_build.py`), `notes/2026-12-08-night-report.md`. Lead: S/T-final words look like places. Rule: never pipe a data-writing script into `head`.

- 8 Dec (late morning): CLAUDE.md reorganised around the constraint-optimisation plan (P0–P6). P0 started: evidence store (`analysis/co/evidence.py` → `data/evidence.json`); Linear B key extended (lb_gold.py 231 words; lb_gold_series.py 216 rare words from the Knossos D-series format). Lesson: calibrated hit rates already contain the prior; a 55% person prior on top gave 149 'confident' words instead of 61.
- 8 Dec: cross-site factor (co/crosssite.py): in Linear B, words at both Knossos and Pylos are almost never places (3/76 vs 52/155, p 1e-5) but as often persons as one-site words in the hand key. Of Linear A's 57 cross-site types, 15 are transaction terms, 7 formula words, 7 persons, 3 places, 25 without evidence.
- 8 Dec: quantity factor (co/quantity.py) and combination gate (co/combine_check.py); evidence store now 303 words, 87 at 80%+. Scripts under analysis/co/ must guard their main code (`if __name__`) because they import each other.
- 8 Dec: joint kind solver (co/solve.py): Linear B gate passed at coupling 0.2 (80%+ beliefs 90% right), strong coupling overconfident; Linear A leave-one-out 30–41% vs 52% majority → not used; new gate G5; '100+ → place' withdrawn.
- 8 Dec: co/anchors.py (55 anchors: roles3 labels + 13 Linear B name matches from Younger); blind check 9/9 rows 'person'; list_calibration, evidence and solve now use them. Evidence store 129 words at 80%+. Solver still fails G5 (62% vs 65%).
- 8 Dec: P2 first cut (co/concept_prior.py): fields and token shares; top-25 words are terms 23/25 in Linear B. name_vs_group: slot features do not separate names from titles.
- 8 Dec: frequency prior gated and added to the evidence store (6+ tablets counts against 'person'). Evidence store: 129 words at 80%+.
- 8 Dec: steps 21–22: offering_classes; language_test (meaning-constrained matching works on Linear B with Dodson's lexicon, bundled in pyaegean at data/bundled/greek/dodson.json). Never print a whole bundled lexicon to the tool output.
- 8 Dec: step 23 language hypotheses (co/language_hyp.py). Lexicons outside the repo in ~/Downloads/linear-a-lexicons (asd TSVs, Strong's Hebrew). Browser fetch works from cdn.jsdelivr.net with a commit hash; downloads can take minutes to land.
- 8 Dec: step 24: wide language run (no language supported); artifact_coverage baseline (mean 0.243, none read 36 of 104).
- 8 Dec: step 25 unit_lists replaces the median-quantity factor in the evidence store.
- 8 Dec: step 26: co/tokens.py (sign groups tokenised as words); dark artifacts are mostly non-HT (no anchors).
- 8 Dec: step 27 voi_anchors (P5 first cut). No new anchors available outside Haghia Triada from ab_matches (4 leftover matches are Pylos words on votive objects).
- 8 Dec: step 28 gate_blind_lb (G2 first pass): store honest at 90%+.
- 8 Dec: step 29 ending_classes.
- 8 Dec: step 30 gate_cross_archive; lexicon.html added (standalone, reads data/evidence.json and artifact_coverage.json).
- 8 Dec: steps 31–34: voi_signs, transaction_fields, sealing_words, sign_variants, readings (on lexicon.html); report notes/2026-12-08-constraint-optimisation.md.
- 8 Dec: step 35 totals_solve: KU-RO sums under one rule 9/32 exact, 13 near (chance 0.7, p 0.0001); failures are damage and known mismatches, not sectioning; totals fix only the 1/2 sign.
- 8 Dec: step 36 goods_fields (negative): goods-sign ties do not predict a goods meaning on Linear B (24% vs 22%); not a factor. ZA 15 lead not verified against the literature (search found nothing); not claimed.
- 8 Dec: step 37 voi: on LB at LA size, +10 anchors = +1.3 settled key words (71% right), +50 tablets = +1.5 (93%), +1 unit list = +0.2; best-placed anchors no better (vote splitting).
- 8 Dec: step 38 list_rules: current list rule beats independent-vote and adjacent-only rules in both archive directions; kept.
- 8 Dec: Thebes checked as G3 test bed: 24 parseable lists, 2 key words — not usable without a hand key. Report and CLAUDE.md 'Where we stand' updated (steps 35–38).
- 8 Dec: literature check of 24 strongest findings (publication_status.py): 7 published, 12 partly, 5 unpublished; greekadaptation corrected (8 of 14 pairs already known). Luwian retry: jsdelivr refuses the >50 MB repo; GitHub clone shows only a 29 KB Palaeolexicon Luwian list — no large lexicon available there.
- 8 Dec: Davis BSA 2026 Disc claim tested without his values: free values fitted by search give 87% real vs 85% relabelled (p 0.28, 1,000 runs; 1,000 scrambled at 78% but not like-for-like); none of 2,000 fits reached his 108/115.
- 8 Dec: disc_heldout (held-out, calibrated Disc test): Disc 0.43, LA 0.42, Greek 0.33, relabelled 0.37.
- 8 Dec: step 39 Hittite HPM lexicon (11,779 forms): no Linear A signal; LB control null as expected.
- 8 Dec: step 40 (negative): more LA terms with a field not obtainable from current texts; language test stays underpowered.
- 8 Dec: discreadings: generated structure-preserving Disc readings (LB/LA vocab); not better than scrambled; generator lacks power (positive control).
- 8 Dec: disc_solver (positive control passes when words known) and disc_sampler (10,000 glossed readings): no sensible reading; scrambled Discs fare about as well.
- 9 Dec (UTC): steps 41-43: second_evidence (round-2 list votes, name class), people_counts (groups), entry_slot; dictionary 284 -> 359 entries, settled 139 -> 267 (158 fine + 109 class), artifacts read 25% -> 42%, dark 33 -> 28. KU-PA-RI stays place.
- 9 Dec: step 44 person_or_place (negative): no feature splits 'name' into person/place on LA anchors.
- 9 Dec: step 45 lore_names: cult/myth names in Linear A 14 vs 3.6/5.7; strict 5 vs 0.13/1.0 (da-ma-te, a-ta-na forms).
- 9 Dec: step 46 nonadmin_profile: non-formula connected text = 6 texts, 28 words; notes/non-administrative-texts.md.
- 9 Dec: dictionary_build (notes/dictionary.md, 359 entries), dark_artifacts (28 classified), six non-formula texts: no shared stems.
- 9 Dec: step 47 entry slot by longest list (5: 57%, 6+: 83%); settled 267 -> 311, read 42 -> 47%, dark 28 -> 25.
- 9 Dec: annotate.py + annotations.html (1,710 objects colour-coded); HT 25 verified against Uchitel and Davis 2026: our 'two-word entry' reading withdrawn (lost numerals; 11 + 5 = KU-RO 16).
- 9 Dec (night): P3 Luwian/Anatolian list obtained: eDiAna lemma list (3,799 lemmata, 2,337 usable with meanings;
  read from the remake site through the built-in browser; local copy ~/Downloads/linear-a-lexicons/ediana_lemmata_all.tsv).
  `co/language_hyp.py` (ONLY=ediana): Linear A strict 0/14 form matches fit a field (shuffled 0.14); wide set 1/58
  vs 2.49 shuffled (p 0.98). No Anatolian signal in Linear A vocabulary at this size; Linear B control 2/38 vs 1.3
  (n.s., as expected for Greek against Anatolian). Also downloaded: Myrtos-Pyrgos (BSA 2024 postprint), PK Za 28
  (Del Freo, Zurbach, Knappett 2022), a Hittite-English glossary (HF ryfye181). Blocked: RILA-S1 (Torrossa, paid),
  Melchert's Cuneiform Luvian Lexicon page (bot challenge), SMEA 2025 PDFs (403).
- 9 Dec (night), P0 factor interface: `co/factors.py`. Lesson: Linear B's usage likelihoods alone do not transfer
  (LOO on Linear A anchors = the 56% majority), but shrinking them toward Linear A's 55 anchors does (78%). The
  sites and support factors carry most (ablation: -5.5 points each); position and spread add nothing. Vessel-name
  tokens must be excluded or they come out 'person'.
- 9 Dec (night), P3 with fine fields (`co/language_fine.py` → `data/language_fine.json`): 27 Linear A words with
  published meanings given Linear B's fine fields (total, owed, delivery, official, age group, commodity, place),
  fixed before the run. No language beats shuffled fields: Greek 5 vs 3.5 (p 0.19), Akkadian 4 vs 2.6 (p 0.17),
  Hebrew 2 vs 3.6, Hittite (two lists), eDiAna Anatolian, Hurrian, Etruscan, Elamite 0. Matches are look-alikes
  (KA-I-RO ~ Greek akairos, TU-RU-SA ~ thalassa). One to note, not to build on: MA-RU 'wool' ~ Akkadian mālû
  (matted hair, felt) in Oracc's glosses. Power at 27 terms is low (Linear B vs Greek: about 40%), so this is
  'no signal at this size', not a disproof.
- 9 Dec (night), P5 value of the KN Zg 58 fraction row: 160 documents carry 485 fraction signs of 14 kinds (A 701-732).
  Our totals cannot fix fraction values: in `totals_solve.json` every value tried for every fraction leaves the best
  rule at 8-9 exact totals (only J = 1/2 moves the count, by one). So a published order of six fractions on one
  object is the only direct, non-arithmetic evidence for their relative size; its value is high for the fraction
  system (a constraint on all 160 documents) and low for the vocabulary (the ring's sign groups have few parallels).
  When Anetaki II appears: re-run totals_solve with the order as a hard constraint and compare with Corazza et al. 2021.
- 9 Dec (night), G1 for the class 'total' (`co/total_check_lb.py`): on Knossos + Pylos the sum rule matches 19 of
  1,555 word-number positions (1.2%); Linear B's total words (to-so, to-sa) match 2 of 14 (14%, twelve times the base
  rate) but make only 10% of all matches. Lesson: a single sum match says nothing (most Linear B matches are chance:
  ko-wa, ko-wo); repeated matches on several tablets do (KU-RO 4 of 12, p 0.002). classes.py already uses only the
  position class from several tablets, so the single-match words (DU-PA₃-NA, A-I, SA-RU) correctly get no class.
- 9 Dec (night), P2 site archaeology as a prior (`site_goods_test.py` -> `data/site_goods_test.json`): for the 7 sites
  with 3+ goods documents, the share of documents naming oil, wine, grain, cloth/wool, metal and livestock set beside
  whether excavation found that production there. Sites with the evidence record the good no more often than sites
  without (mean difference -0.08; p 0.83 over all 5,040 permutations of the tags). Oil and grain run the other way:
  Haghia Triada, Zakros and Arkhalkhori record them often with no press or granary tag. Reading: the tablets record
  what moved through an office (receipts, rations, dues), not what the place made; archaeology is not usable as a
  per-site prior for goods or for the words tied to them at this resolution. Caveat: 7 sites, presence tags, and
  Haghia Triada + Khania hold most of the documents. Single-site leads (wine at Zakros, cyperus at Khania) stay leads.
- 9 Dec (night), Cuneiform Luwian: the owner downloaded Melchert's Cuneiform Luvian Lexicon (1993; the author's 2001
  online version, which he allows to be reproduced free). Parsed outside the repo into 766 lemmata with a meaning (691
  usable after normalising forms; second pass reads every unindented lemma line, not only those opening a ruled
  block). Added as a list to `co/language_hyp.py` (`cll_index`) and `co/language_fine.py`. Result null like eDiAna:
  Linear B control 0/22 (the list is too small to carry the Greek-style test), Linear A 1 of 6 form matches fits
  (shuffled 0.16, p 0.16), wide 2/28 vs 1.71 (p 0.57), fine fields 0/6. The one fit, SI-RU-TE (offering formula) ~ CLuw. šarlātta- (an offering
  of praise), is a look-alike to note, not to build on, like MA-RU ~ Akkadian malû.
- 9 Dec (night), P1 G1 for the classes as one system (`co/class_check_lb.py` -> `data/class_check_lb.json`): the
  cascade of `co/classes.py` run unchanged on Knossos + Pylos. 'individual' (counted with 1 person, or in a unit list)
  is right 38% with the hand key and 54% with the series key added, against chance 13% / 24% (p < 0.0001): a real
  lift, but it means 'likely a personal name', not 'a personal name'. 'group' (counted with 2+) is right 92% / 89%,
  but chance among keyed words before a number is already 87% / 75% (p 0.33 / 0.07): the class adds little in Linear B,
  where most such words are titles or places anyway. 'total' (sum match on 2+ documents) finds no total word in Linear B
  (only ko-wa): tablets with several goods break the sum rule, so the Linear A total class rests on KU-RO's own record.
  These rates are now attached to each class in `data/classes.json` and shown in the annotation tooltips.
- 9 Dec (night), site contexts 21 -> 33 (`site_context_data.py`): Kophinas, Vrysinas, Apodoulou, Poros (Knossos'
  harbour), Kythera (Haghios Georgios sto Vouno, KY Za 2), Samothrace (Mikro Vouni), Mycenae, Tiryns, Troy, Skoteino,
  Kamilari, Tel Haror. Pattern worth keeping in view: outside the palace archives, Linear A turns up mostly on cult
  objects at peak and cave sanctuaries (Kophinas, Vrysinas, Kythera, Psykhro, Skoteino, Iouktas) and on traded
  objects far from Crete (Tel Haror, Miletos, Samothrace, Troy, Mycenae); about 20 one-object findspots remain.
- 9 Dec (night), corrected numbers in the arithmetic: `co/corpus_corrections.load_lineara()` patches the numeral tokens
  (HT 107 86, HT 127b 292, HT 131b 452, TY 2 84) for `co/readings.py`, `co/totals_solve.py` and `total_words.py`.
  HT 127b now totals 292 = 156 + 72 + 24 + 15 + 11 + 14, but it is marked damaged so the totals score is unchanged
  (9 of 32 exact by one rule, chance 0.7). Commodity labels: *304/*308 rendered 'olive oil' now fixed on 29 objects
  (sign-by-sign alignment of the sign string with the transliteration), up from 13.
- 9 Dec (night), vocabulary bench: 23 published readings from the readings layer added to `proposals.py` (Davis and
  Valério 2020 headings and 'entities', Salgarella's HT 28 names, A-DI-KI-TE-TE, SU-KI-RI-TE-I-JA, RI-KA-TA as Lyktos,
  place adjectives as untestable). 143 proposals on 130 words; all together fit 0.80 vs 0.38 (shuffled 0.43, p 0.0001).
  New verdicts: MA-KA-RI-TE, *21F-TU-NE as headings fit; DA-RI-DA, PA₃-NI, DA-SI-*118, KU-ZU-NI as recipients fit;
  JA-*21F, PU-RA₂, A-RI-NI-TA as persons fit; RI-KA-TA and the place adjectives are too rare to judge.
- 9 Dec (night), G3 scoping with the Cypriot syllabary (`co/cypriot_bed.py` -> `data/cypriot_bed.json`): pyaegean's
  IG XV 1 holds Greek (Marion, Kurion; 154 word types) and the non-Greek Eteocypriot (Amathus; 106 types) in one
  syllabary, a ready-made known-Greek / known-non-Greek pair. Form matching against a Greek lexicon (word types vs the
  same syllables shuffled; all corpora cut to 106 types): Greek Cypriot 0.90x as written (the dead final -se/-ne
  defeats Linear B-style keys), 1.23x (p 0.05) once final consonant syllables are also dropped; Eteocypriot 1.19x /
  1.17x (p 0.12-0.14); Linear B 1.28x (p 0.04); Linear A 1.10x (p 0.24). So at this size form matching barely
  separates a Greek text from a non-Greek one in the same script: it confirms step 11 (form matching has no power) on
  a second script, and Linear A's 1.10x says nothing either way. The meaning-constrained test is the only usable one,
  and the Cypriot corpus has too few glossable terms to carry it. Eteocypriot remains a useful non-Greek control for
  sound-profile tests (vowel shares, word ends), which is the next G3 step.
- 9 Dec (night), G3 step 2 (`co/cypriot_profiles.py`): vowel profiles on the Cypriot pair. Eteocypriot (a 0.33,
  e 0.09) looks like Linear A (a 0.41, e 0.14); Greek Cypriot (a 0.25, e 0.25) like Linear B. Linear A is closer to
  Eteocypriot than to Greek Cypriot in 98% of bootstraps (all syllables) and 86% (word ends). The profile measure
  passes the known-pair control; kinship is not implied (Linear A's missing o is not Eteocypriot's). Finding cypriotbed.
- 9 Dec (night), P1 class check for place-derived forms (`co/derived_place_lb.py` -> `data/derived_place_lb.json`): on
  Linear B, does a word X with a partner X-ending mark X as a place? Only for the allative -de (pu-ro / pu-ro-de):
  bases are places 73% against 15% (p < 0.0001). Bases of -ja (17%), -jo (22%) and -te (0%) pairs are no likelier to be
  places than any keyed word (15%; p 0.63, 0.20, 1.0): Greek -jo/-ja make patronymics and adjectives of every kind,
  not only ethnics. This exact-suffix rule is the naive one: the ethnic pattern with the stem's last vowel changed
  and -i- inserted (ko-no-so / ko-no-si-jo, pa-i-to / pa-i-ti-ja; `derivation_pairs.py`, bases of 3+ signs) does
  mark places, 20 of 31 bases. So only that pattern counts as place evidence (Linear A has one: SU-KI-RI-TA /
  SU-KI-RI-TE-I-JA); plain X / X-JA and X / X-TI pairs do not, and the class 'place (derived form)' stays limited to
  words already of kind place. Linear A has two -DE pairs (RA-RI / RA-RI-DE,
  A-TA / A-TA-DE): too few to use.
- 9 Dec (night), P5 value of a bilingual, from measured curves (no new run): (a) for word kinds, ten newly identified
  words anywhere are worth +1.3 settled key words on Linear B at Linear A's size (`data/voi.json`, interval -4 to +5),
  less than fifty more tablets (+1.45, more reliable) — kinds spread along lists, and a bilingual's words mostly sit
  outside them; (b) for the language question it is worth far more: the meaning-constrained test's power on Linear B
  is 36% at 20 terms and 74% at 40 (`data/language_test.json`); Linear A has 27 terms with a fine field (about 49%),
  so ten glossed words from a bilingual would lift it to about 68%, twenty to about 74%. (c) A bilingual also fixes
  sign values directly, which nothing internal can (`co/sign_variants.py`: variants fix 6 of 44). So its value is
  small for the dictionary of kinds and large for the language and the sound values; a votive bilingual adds little
  to the accounts, an account bilingual (Linear A with Linear B or cuneiform) would add to both.
- 9 Dec (night), G2 Knossos-only variant (`G2_SITES=KN co/gate_blind_lb.py` -> `data/gate_blind_lb_kn.json`): the
  evidence store run blind on the name-heavy Knossos archive alone (84 judged words per draw). Calibration holds:
  90%+ right 92% (both archives: 92%), 70-80% right 89% (85%); the thin 80-90% bin 68% (73%). The store's top bin
  does not depend on Pylos' Greek-heavy vocabulary.
- 9 Dec (night), P0 larger Linear B key (`lb_gold_series.py`): two more tablet formats, Pylos Jn (bronzesmiths: the
  word before AES is a person) and Knossos As (NAME / PLACE VIR 1). Series key 216 -> 326 words (295 persons, 31
  places); 32 of 36 overlaps agree with the hand key once titles count as persons. Re-run on it: G2 90%+ right 92%
  (Knossos alone 88%); class 'individual' with both keys 61% vs chance 30% (p < 0.0001), 'group' 89% vs 71%
  (p 0.02); G5 still passes (78.2% vs 56.4%; 80%+ bin right 78.4%; shuffled anchors 46%; ablation: quantity,
  sites and support carry most). Evidence ledger 617 -> 640 words; 159 fine kinds and 168 names at 80%+.
- 9 Dec (night), P4 published proposals against the evidence store (`co/proposals_vs_store.py` ->
  `data/proposals_vs_store.json`): of 97 proposals whose word has a kind at 50%+, 74% agree with the store, against
  34% with the proposed kinds shuffled (p < 0.0001). By kind: persons and places almost always agree; transaction terms
  half; goods words never (the store has no way to call a word a commodity: goods are written with signs). Where they
  differ the store mostly calls Younger's 'possible transaction terms' (KI-RE-ZA, KI-RI-SI, KI-RU, KO-RU, MA-SI-DU,
  SI-DA-TE) probable names on usage alone (78%), and the Semitic goods etymologies (KU-NI-SU, DA-ME, KI-KI-NA) names
  from their lists: these are the open conflicts to watch. Fix made on the way: spelling variants of formula words on
  offering objects now carry the findspot row and are not overruled by the usage model (A-TA-I-*301-WA-E,
  JA-TA-I-*301-U-JA: religious, not 'name').
- 9 Dec (night), word-final e by ending (`co/e_endings.py` -> `data/e_endings.json`): share of word types found
  only on offering objects, against endings shuffled among types (10,000). -TE (44 types: 0.39 vs 0.21, p 0.007) and
  -ME (14 types: 0.50 vs 0.21, p 0.015) lean to the offering texts (SI-RU-TE, A-DI-KI-TE, JA-SA-SA-RA-ME); -RE (0.20),
  -SE (0.22) and -NE (0.30, p 0.19) do not, and -RE words are account names and persons (the -RE/-RU name pattern).
  With seven endings tested, -TE survives a Bonferroni correction (0.05), -ME does not. Reading: the e-endings are not
  one ending; -TE (and perhaps -ME) belongs to the language of the offering formula, -RE to personal names. Lead, not
  finding, until a Linear B control for 'ending by genre' is run.
- 9 Dec (night), G4 scrambled-corpus control for the usage factors (`co/factors.py`): every Linear A word token moved
  to a random word slot (10 scrambles) and the model re-fitted. Leave-one-out on the anchors falls from 78.2% to
  63.8% (majority 56.4%, shuffled anchor kinds 46.1%). What survives scrambling is word length, which belongs to the
  word itself; the usage of words in their documents adds about 14 points.
- 9 Dec (night), Linear B control for the e-ending lead (`co/e_endings_lb.py` -> `data/e_endings_lb.json`): in Greek
  the same measure (share of word types found only on religious tablets: KN Fp, Fs, Gg, Fh; PY Fr, Fn, Tn, Un 219/718)
  picks out -ne (0.26 vs 0.065, p < 0.0001: datives of n-stems, po-se-da-o-ne 'to Poseidon') and -de (0.21, p 0.0002:
  the 'to' ending of destinations); -te, -re, -se, -me do not. So an ending leaning to the offering texts is, in a known
  language, a case that marks the recipient or the destination of the offering. Linear A's -TE lean (0.39 vs 0.21) is
  the pattern such a case would leave; with A-DI-KI-TE / A-DI-KI-TE-TE (Dikte) among its words, '-TE marks a place or
  recipient of the offering' is the hypothesis to test next (a fixed slot in the formula, and pairs X / X-TE where X
  occurs elsewhere). Lead; the Linear A count is small (44 types).
  Which -TE words make the lean: A-DI-KI-TE, A-DI-KI-TE-TE (Dikte; formula slot 2 at Palaikastro), SI-RU-TE (formula),
  DA-MA-TE (Kythera ladle) and I-DA-MA-TE (Arkhalkhori axe), A-TA-NA-TE, A-RO-TE. The -MA-TE pair has been read as
  containing a word for 'mother' (Owens and others; compare Linear B ma-te-re 'to the Mother' on PY Fr), so part of
  the lean may be one word, not an ending. A test that separates the two: -TE words that are not -MA-TE, in slot 2.
  Run: without the -MA-TE words and A-DI-KI-TE(-TE), the -TE lean weakens to 0.33 vs 0.21 (40 types, p 0.057). So
  much of it is carried by a few names (Dikte, the -MA-TE pair); the rest is suggestive only. Status: weak lead.
- 9 Dec (night), G5/G4 for the list factor on Linear A (`co/list_vote_g5.py` -> `data/list_vote_g5.json`): leave-one-
  out on Linear A's own anchors (transaction words excluded as in the store). Only 16 anchors share a list with another
  labelled anchor, and 15 of them are persons: list votes get 14 of 16 (87.5%), the commonest kind 15 of 16, scrambled
  lists 81%. The gate cannot be decided on Linear A (no non-person anchors in lists); the list factor rests on its
  Linear B calibration (two archives held apart: 81/81%), as before. With transaction words allowed to vote, list votes
  fall to 57% (KU-RO and KI-RO stand in person lists) — which is why the store excludes them.

## 9 Dec 2026, night (P7: integrated findings; owner's paper criteria)
- Site-to-site text ties (site_channels.py): none beyond chance once the Zakros tablets are typed right
  (analysis/support.py); Linear B archives the same. Distance decay (distance_decay.py): only through the sanctuaries.
- Dialect geography, name-language map of the Knossos D series, cross-script name geography, archive composition,
  Pylos provinces without the district lists: all negative or not robust (scripts kept in analysis/net/).
- Channel ablation (channel_ablation.py): combined channels beat every single channel on Linear B (balanced accuracy
  0.41 vs 0.33, p 0.01); equal weighting can hurt (polity: words alone better) -> weights from the known answer.
- Answerability map (analysis/answer/answerability.py): grammar 95%, classes 90%, same state 30% (2x: 76%),
  provinces 20% at Linear A's size.
- Specialisation (specialisation.py, finding 'specialisation'): Minoan hands and rooms show no commodity departments
  (HT 0.06, KH 0.03, ZA -0.11 vs Knossos/Pylos/Thebes 0.5-0.99 matched, single offices 0.35-0.46); robust to
  single-commodity tablets, raw logograms, attribution noise (~75% needed), upper bound ~1/4 of Knossos; the
  specialists were the seal-holders (seal vs mark family 0.76). Figure paper/fig_spec.pdf.
- Literature-free dictionary re-run (audit/litfree.py): LOO 63% vs 53% majority.
- notes/paper-v3-outline.md: storyline for the owner (method + answerability; person-centred administration; grammar).
- 05:45Z: specialisation stabilised (400 reps per kappa, 200 matched draws). HT 0.06 vs KN 0.71, PY 0.54, single
  offices 0.35/0.47; every HT hand with 3+ tablets a generalist (diversity 0.44-0.78 vs median Mycenaean hand
  0.07-0.27) — no chief-scribe pattern; leave-one-hand-out 0.05-0.08. Caveat: KH and ZA (2-6 hands) are not
  distinguishable from one Mycenaean office led by a generalist chief scribe (Pylos Hand 1). Summaries vs primary
  records: Mycenaean summaries stay departmentalised. v3 draft with Table S1 and checker (16/16).
- 05:52Z: heading words at HT organise neither goods (kappa 0.01 vs Linear B 0.60, in 'specialisation') nor hands
  strongly (heading–hand 0.22 on 18 tablets vs Linear B 0.43, unmatched; too few to rank). Khania roundels carry no
  findspots in our data, so the mark-family-by-findspot test cannot be run there.
- 05:58Z: persons recorded by 3+ hands (names only): HT 7 vs Knossos 0, Pylos 0.3, Pylos without Hand 1 0.2 (matched;
  none reaches 7). Khania/Zakros caveat explained: their goods tablets are dominated by one hand (19 of 33; 4 of 8).
- 06:45Z: grammar with the matched design (Linear B drawn to Linear A's 785 word types, 200 draws): prefix/suffix
  balance 0.94 (accounts 1.14) vs 0.42 (0.28-0.58), robust to dropping any prefix sign (0.90-0.97), Cypriot Greek
  0.38; ending entropy -0.01 vs -1.05; e/o last:first 3.1 vs 1.8; sign-position propensity with Knossos: endings
  0.15 vs same-language Pylos 0.83, beginnings 0.65 vs 0.80. Table S2 in v3; checker 23/23. Scripts deterministic.
- 07:28Z: specialisation also holds on page-like tablets (HT 0.09 vs Linear B pages 0.55) and with Linear B restricted
  to HT's seven commodity classes (0.06 vs 0.77/0.60); seal vs mark family 0.77 against shuffled seals 0.00 (p 0.002).
  Marks as logograms on tablets show no clear goods mapping (KU with grain only) — not pursued.
- 07:48Z: answerability per archive: grammar 0.85 (KN) / 1.0 (PY), classes 1.0 / 0.6 at 1x. Kind mix of the keys is
  alike (persons 69% / 65%); Pylos draws hold fewer labelled words (~135 vs ~160). Caveat recorded: Linear A's
  word classes rest on 19 literature-free anchors plus Linear B tables (LOO p 0.37 on Linear A alone).
- 08:00Z: considered growing Linear A's literature-free anchors from the corpus itself. Not done: list-heading or
  position-based anchors would be circular (the word-class model uses the same usage features), the accounts'
  arithmetic singles out only KU-RO (meaningsearch step 3), and further Linear B name matches beyond exact and Greek
  -o/-a forms are near chance (greekadaptation: -e 10 vs 4.9). The caveat stays; more anchors need new evidence
  (a bilingual, or new accounts whose sums fix further terms).
- 08:07Z: HT hand provenance: 76 of 146 tablets attributed (edition hands via pyaegean), none uncertain, no conflicting
  hands across faces; unattributed tablets have the same goods mix — attribution did not select by commodity.
- 08:14Z: Linear B side with plain numeric hands only (no classes/composites): Knossos 0.76, Pylos 0.55 vs HT 0.06 —
  the Mycenaean departmentalisation does not come from grouped hand labels.

- 08:34Z verification re-run (PYTHONHASHSEED=0): affix_matched, grammar_matched, specialisation (DRAWS=1000, byte-identical on two runs), channel_ablation, answerability departments@1×. check_v3 24/24. Moved: only the KH/ZA "content words" ratio block in specialisation (sampling noise, largest 0.07 on a p5; not cited), ablation all-vs-best p 0.015→0.012 (not cited), one affix float repr. No κ or paper number moved. Fixed answerability.py merge, which overwrote the top-level sizes/draws on single-size re-runs; corrected sizes metadata to [0.125…4].

- 08:44Z Mycenaean seal control (analysis/net/seal_control.py, 10,000 shuffles). Thebes Wu nodules record seal letter, scribe and goods: seal->goods kappa 0.20 (p 0.008), seal->words 0.21; seal and scribe equal on the same nodules (0.35/0.35). HT seals drawn to Thebes's seal profile -> exact mark 0.45 (0.22-0.71); Thebes below 97% of draws (words: 91%). So: Minoan seals stronger than Mycenaean seals, Minoan scribes weaker. HT nodule hands write one mark each (44/51; scribe->mark kappa 1.00), so "the family follows the seal, not the scribe" was unsupported and is removed from v3; the "no Mycenaean counterpart" limit is replaced. Finding sealcontrol added (84). check_v3 29/29.

- 08:52Z Seal control stress test. Equal granularity: Thebes species (5.3 effective classes) vs HT commonest-5 marks + other (5.7): Thebes below 93% of matched draws; with sex (10.7) vs exact marks (8.6): 97-98%. Leave-one-seal-out over the 9 HT seals with 20+ nodules: 95.3-98.5% (dropping the big ring CMS II.6 11 makes it stronger, 98.5%). Paper now says "below 93-98%"; Fig. 2C gains a seal-writing pair (HT matched to Thebes profile with 5-95% bar vs Thebes seals), legend moved below. check_v3 29/29.

- 09:01Z Office test (analysis/net/office_test.py, 10,000 draws/shuffles). Dropping each archive's largest hand: Khania's other hands DO keep to their goods (kappa 0.52, p 0.02; Scribe 2 = spices only), like matched Mycenaean archives (0.50-0.63): Khania looks like a Mycenaean office with a chief scribe, so it no longer supports the contrast. HT without its largest hand 0.07 vs single offices without chief scribes 0.54-0.56 (0/10,000). Zakros uninformative. KH/ZA have no findspots and almost no seal IDs, so those routes are closed. Paper: KH sentence extended, "the finding is Haghia Triada's". Owner decision: title/Discussion still say "Minoan scribes"/"Minoan centres" in general. check_v3 31/31.

- 09:09Z Attribution-free desk test (analysis/net/desk_test.py; 2,000 draws, 10,000 shuffles). Tablets linked by a shared word (5 commonest dropped, goods never used): HT goods agreement 0.09 vs KN 0.61, PY 0.60, PY Room 8 0.62, KN I3 0.44 at 75 tablets (0-1.3% of draws as low); link density comparable to Pylos. Components-as-desks weaker (4-11%). With every goods-bound word also removed: HT 0.01, whole archives 0.38/0.24 (6.5-9%), single offices <= 0 -> cannot separate offices; supports, does not replace, the hand result. One sentence added to v3. Scoped-title wording drafted in notes/paper-v3-outline.md (owner decision, not applied). check_v3 32/32.

- 09:17Z Grammar stress test (analysis/net/grammar_robust.py, 10,000 sign bootstraps, 200 Pylos draws). Word-final rho LA vs whole Knossos 0.19 (CI -0.09..0.45) vs Pylos at LA size 0.87; gap 0.69 (2.5% 0.40, never <=0). Robust to sign set (0.14-0.21 vs 0.86-0.90), leave-one-out (0.15-0.26), top-5 removed (0.15). Holds in accounts (0.30 vs 0.85) and formulae (0.30 vs 0.82). New: word beginnings agree on accounts (0.66) but not formulae (0.24 vs 0.76). Paper numbers unchanged (not edited). check_v3 32/32.

- 09:25Z Genre check (analysis/net/genre_check.py). Formula word-initial rho 0.24 vs accounts 0.66 is not a size or repeated-word effect: accounts drawn to 208 types 0.60 (0.48-0.71, 0/10,000 as low); top-10 formula words removed 0.24; document-weighted 0.18. KU, QA, PA, SA begin account words but rarely formula words. Prefix balance is NOT formula-driven: accounts 1.12 vs LB 0.39 (0/200); formulae 0.74, uninformative (5.5%). Paper unchanged (rule: edit only if formula-driven). check_v3 32/32.

- 09:32Z Genre x geography (analysis/net/genre_geo.py, 10,000 shuffles). No site has 30+ word types in both genres; at a 10-type floor: HT, Knossos, Palaikastro. Rarefied JSD of word-initial profiles: same-site cross-genre = cross-site same-genre (D -0.007), but genres separate more than shuffled within site (p 0.03). Cannot tell whether formulae vary by region: recorded open. Document-level shuffles were tried first and discarded (cells fell below 5 types).

- 09:40Z Consolidation: CLAUDE.md P7 status line; outline summary, key-findings item 0 and index.html key finding rewritten (scoped to Haghia Triada, Khania office-like, Thebes seal control, withdrawn "whoever wrote them"); Table S1 now 26 rows (Thebes seals, HT/Khania without largest hand, desk test), caption names the extra data files; fits one page. Seal matched mean shown as 0.46 everywhere (0.455 rounds up; paper said 0.45). check_v3 32/32.

- 09:47Z Claim audit of the v3 abstract and Discussion (each claim against a data file + control):
  backed: seal-holders specialise (seal_control, specialisation); prefixes as well as suffixes (affix_matched); 1,381 words;
  same people by 3+ hands (7 vs KN 0); 19 anchors (litfree); grammar and departments answerable at 1x (0.95, 1.00).
  overstated, fixed: "territories need two to four times more text" -> territory power 0.6 at 4x, now "more than four
  times" (abstract, Discussion, site); "flax, wool, sheep and bronze each had their scribes and rooms" (literature-derived,
  not measured) -> replaced by the measured hand/room agreement at Knossos and Pylos; "small accounting vocabulary" ->
  "eleven words written by three or more hands, against about one at Knossos"; "among them owners of metal signet
  rings" (catalogue seal type + inference about owners) dropped from the Discussion.
  interpretation, kept as framed alternatives: "a smaller, more personal administration, or authority vested in persons".
  open, owner decision: abstract "Minoan scribes, unlike Mycenaean ones" and Discussion "The Minoan centres ... did not"
  are broader than the evidence (Khania office-like); scoped wording drafted in notes/paper-v3-outline.md.
  check_v3 34/34 (2 new checks).

- 09:55Z Audit of Results, Methods, captions and supplement text. Provenance: every number now traced to a value in the
  paper's 16 data files (new check_v3 check, verified to catch an injected wrong number; method constants allowed:
  1,735 objects, 400/500 draws, 100 pseudo-vocabularies, 10,000 permutations). Literature dependence found and removed:
  the Linear A word kinds behind "four accounting terms and seven persons" and "seven persons recorded by 3+ hands"
  come from the dictionary with published anchors (KI-RO, A-DU, QA-QA-RU, KU-PA3-NU are published anchors; SA-RA2 is
  'place' at 0.38, KA-PA 'person' at 0.43). The paper now reports the eleven multi-hand words without kinds and says
  why; the names-only row is gone from Table S1 (25 rows); Discussion "for the same people" removed. Other Results
  claims are measured (Mycenaean departments measured, Pylos district lists are the Linear B known answer).
  check_v3 34/34.

- 10:03Z Persons with one labeller (analysis/net/persons_labeller.py, 2,000 matched draws). Usage model trained on one Linear B archive, applied to the other and to Linear A, no Linear A anchors; threshold = max held-out F1 on Linear B (0.05; precision 0.69-0.70). Persons among the 11 multi-hand HT words: 5-6 vs KN 0.23 (0%) and PY 1.55 (4%); at 0.3: 2-3 vs 0.13 / 0.61 (4.6%). Holds vs Knossos, at the 5% level vs Pylos. Sentence restored in v3 with labeller, threshold and precision stated; outline item 1 updated. (Used this symmetric labeller rather than litfree.py's Linear-A-anchored dictionary, so that both scripts get the same labeller.) check_v3 35/35.

- 10:13Z Same-labeller audit of v3. Places where Linear A words carry labels: (a) multi-hand persons - already symmetric (b4217d6); (b) Fig. 2C names/terms used the evidence.json Linear A kinds against Linear B gold - asymmetric and literature-leaning: now the Pylos-trained usage labeller for both Haghia Triada and Knossos (threshold 0.3; at the F1 threshold almost every Knossos word is a person). Same pattern: names HT 0.07 vs KN 0.16 (23%), other words 0.08 vs 0.41 (3.5%), vs PY 0.48 (0.5%). (c) Fig. 1B word-kind channels: Linear B only, gold on held-out folds - no Linear A labels. (d) "19 anchors": a count, not a comparison. (e) Commodity classes: one logogram-to-class map for both scripts, and the raw-logogram test avoids the map. Methods now states the symmetric labeller. check_v3 35/35.

- 10:24Z Reproducibility: paper/rebuild_v3.sh (modes all/data/quick/paper; every step seeded, PYTHONHASHSEED=0; runtimes per step). Quick steps re-run and compared byte for byte with the committed data: seal_control, desk_test (both variants), persons_labeller (both), genre_geo, genre_check, grammar_matched identical. affix_matched was NOT: the "balance without one prefix sign" list took most_common(6) over a hash-ordered set, so ties at the 6th place picked KU or PI by hash seed (paper range 0.90-0.97 vs 0.90-0.95). Fixed: all signs tied with the 6th are kept (now 9 signs, 0.90-0.97, identical under hash seeds 0 and 1); check_v3 now checks both ends of the range; Table S2 regenerated. README gains "Reproduce the paper draft (v3)". check_v3 35/35.

- 10:38Z Hash-seed audit (PYTHONHASHSEED 1 vs 0, outputs compared byte for byte). Seed-independent as they were: seal_control, persons_labeller (both thresholds), genre_geo, genre_check, office_test, grammar_matched, grammar_robust. Fixed: desk_test and specialisation ("content words") took the five commonest words with Counter.most_common over hash-ordered sets; at Haghia Triada KA-PA and KU-PA3-NU tie for fifth. Now the five commonest plus every word tied with the fifth (as in affix_matched). desk_test changes: HT 0.09 -> 0.14 (74 tablets) against 0.43-0.60 (0.05-2.7% of draws as low, was <=1.3%); with goods-bound words removed whole archives no longer separate either (15-17%). Paper sentence, finding desktest (with a correction note), CLAUDE.md and notes updated. specialisation: only the uncited content-words blocks moved. Not yet audited: channel_ablation, answerability, the older grammar scripts. check_v3 35/35.

- 10:55Z Hash-seed audit, part 2. channel_ablation: test/fold sets iterated in hash order, so the paired-bootstrap p moved (0.012 / 0.009 by seed); now sorted, seed-independent, p 0.0085 (paper "p=0.01" unchanged). answerability: (1) the grammar pseudo-vocabularies were built from a set in hash order -> sorted; (2) one random stream was shared by every question and size in a run, so a question's power depended on what else ran before it (grammar at 1x: 0.95 in the full run, 1.0 alone; KN-only grammar 0.85 vs 0.9). Fixed: each question x size x archive now has its own seeded stream. With 20 draws the powers move within binomial noise under the fix (grammar 0.5x 0.75->0.6, territory 4x 0.6->0.75, classes 1x 0.9->0.85 with the channel fix). PENDING: data/answerability*.json still hold the old values (not reproducible by the new code); next: regenerate per question and size with more draws (100 where fast; polity per size), then update the paper's answerability numbers, Fig. 1A and check_v3. check_v3 35/35 on the old data.

- 11:15Z Answerability map regenerated with the fixed seeding (own stream per question x size x archive; PYTHONHASHSEED=0): 100 draws per point (polity 40, 20 at 4x in four STREAM chunks). Moved (old 20-draw shared-stream -> new): grammar 0.75/0.95/1/1 -> 0.74/1.00/1/1; word classes 0.35/0.90/1/1 -> 0.47/0.79/1/1; same state 0/0.30/0.76/1 -> 0.08/0.38/0.75/1; provinces 0/0.20/0.30/0.60 -> 0.04/0.14/0.40/0.62; departments 0.95 at 1/8x -> 0.94, 1.0 from 1/4x; integrated polity 0.13 -> 0.15; per archive grammar KN/PY 0.85/1.00 (same), classes 1.00/0.56 (was 0.60). Paper: Results numbers, "word classes nearly answerable (79%)" in the Discussion, Fig. 1A (legend moved below), caption draws; index.html; finding answerability (with correction note); check_v3 answerability checks now read the data and the text; rebuild_v3.sh answerability steps per question. check_v3 35/35.

- 11:42Z Hash-seed audit, part 3 (older grammar scripts). affix_inventory: seed-dependent bytes; cause 1, prefix_lb.pseudo built pseudo-vocabularies from a set in hash order (fixed: sorted), cause 2, BH rows with tied p in hash order (fixed: ties by sign); now seed-independent, numbers unchanged where quoted (i- 8 pairs vs 2.0 expected). position_entropy: seed-independent (1 s). vowel_position (~115 s): word list built from a set -> sorted; now seed-independent; the SigLA replication had grown from 321 to 331 words since the last run (input updated), so its ratios moved (last 4.0x -> 3.6x, 2.5-5.7) - finding updated, not quoted in v3. stats_more (sign_position; >170 s per run) and language_test, factors, cypriot_profiles (long): statically patched where order fed a shuffle (stats_more 'shared' sorted) but NOT re-run inside the call limit; their committed outputs stand. check_v3 35/35.

- 11:50Z Hash-seed audit, part 4. The sign-position block of stats_more (>170 s for the whole script) now has its own script, analysis/net/sign_position.py (3 s, own seeded stream, sorted signs; seed-independent); rebuild_v3.sh uses it. Re-run on the current corpus: initial rho 0.676 (p 0.0001), final 0.16 (p 0.14) - the committed 0.675 / 0.141 predate the SigLA additions of 9 Dec (four Linear A signs gained a use). Paper "rho=0.14" -> 0.16; signpos finding updated; new check. language_test (3 s), cypriot_profiles (4 s), factors (1 s): identical to the committed files under seeds 0 and 1. Every script behind v3 is now audited. check_v3 36/36.

- 11:57Z Staleness audit. Inputs: data/objects.json last changed 03:33Z (pyaegean 0.80.0 corpus is fixed). Every data file behind v3 has now been re-run after 03:33Z and is either regenerated or byte-identical to the committed copy: re-run today and identical - position_entropy (11:25Z), language_test, cypriot_profiles, factors (11:50Z), litfree (11:57Z), grammar_matched (10:30Z), seal_control, office_test, persons_labeller(_strict), genre_geo, grammar_robust, affix_matched (10:20-10:35Z); regenerated today - specialisation, desk_test, genre_check, channel_ablation, answerability (3 files), affix_inventory, vowel_position, sign_position (the only one that was stale against the corpus: fixed at 11:50Z). Nothing else moved. Tool versions recorded in README and rebuild_v3.sh.

- 11:59Z Owner (06:58 local): the method belongs in the one-sentence summary. v3 one-sentence summary now names the AI coding agent, the geospatial semantic knowledge graph and Monte Carlo validation against matched Mycenaean archives (claim scoped to "the largest Minoan archive"); abstract sentence 2 rewritten the same way (agentic coding, graph, optimised evidence weights, Monte Carlo); new Methods paragraph "Agentic workflow and knowledge graph" (graph contents, where optimisation enters, Monte Carlo validation, rebuild script and checker; states that the graph's literature layer is used by no test in the paper). Fixed while there: Methods still said 15-50 draws per size (now 100/40), and "Use of AI" pointed to Table S1 for the agent's problems (it lists controls) - now points to the progress log and correction findings. check_v3 36/36, 15 pp.

- 12:06Z Transfer to a third script (analysis/net/cypriot_transfer.py; 10,000 paired draws; seed-independent). Cypriot syllabary, Greek (154 types) vs Eteocypriot (106). Word-final rho vs Knossos FAILS as written (0.21 vs 0.27; Cypriot spells final consonants with a dead -e syllable) and WORKS with such syllables removed as Linear B would spell them (0.42 vs 0.27; power 0.58/0.64/0.94/1.00 at 25/50/75/100 types). Balance 0.37 vs 1.95 separates at 100 types (0.91), too few pairs below. Linear A 0.19 sits with Eteocypriot - provided it spelled word ends like Linear B. Paper: one sentence in the grammar section and a new limit (the ending test depends on spelling convention); finding cypriottransfer; check added. check_v3 37/37.

- 12:14Z Spelling convention of word ends (analysis/net/spelling_convention.py; 100 word types, 10,000 draws; seed-independent). A dead-vowel spelling (Cypriot Greek as written) piles endings on C+e signs: ending entropy -1.96, C+e 3.8x at word end. Without it: Cypriot Greek dropped -0.89/0.62x, Eteocypriot -0.81/0.99x, Knossos -1.06/0.76x, Pylos -0.95/0.84x. Linear A: -0.24 (-0.54 to 0.06), C+e 2.2x (1.4-3.6). The Cypriot-style convention is excluded as the source of Linear A's unlike-Greek endings; Linear A's C+e preference sits between the conventions. Limit sentence in v3 extended with these numbers; finding spellingconvention; check added. check_v3 38/38.

- 12:22Z Consolidation of the method transfer: Table S3 "The grammar tests on a third script" (paper/table_transfer.py from cypriot_transfer.json and spelling_convention.json; widths fitted, no overfull); Discussion "The approach is general" now cites it (Cypriot Greek vs Eteocypriot from 75 word types once spelling is aligned); key-findings item 1, outline summary and index.html updated; rebuild_v3.sh builds the table. v3 16 pp. check_v3 38/38.

- 12:29Z Layout and length. Overfull boxes fixed (author/affiliation lines broken; Table S1 last column 8.2 -> 7.9 cm); none left. Lengths vs Science (science.org information for authors, checked by search today): main text 2,415 words (limit 3,000) fits; 3 figures, 8 references, title 102 characters fit; abstract 181 words (ideal <= 125) and one-sentence summary 370 characters (limit 150 in the revised-article instructions) need cutting; Methods (701 words) belongs in the supplement. Cut plan with three <=150-character summaries and a 118-word abstract drafted in notes/paper-v3-outline.md for the owner, not applied. Discussion re-read: transitions hold; its "The Minoan centres ... did not" remains the open scoping decision. check_v3 38/38.

- 12:39Z Owner (07:35 local): make the main result one combined linguistic + archaeological finding. Tested the working claim "language organised by seals and document type, not by scribes" on the graph (analysis/net/language_by_layer.py, 500 matched draws, 2,000 permutations; analysis/net/language_by_context.py, all 553 Linear A documents with words). Result: NOT supported. Same scribe -> shared content word is as strong at Haghia Triada (0.067) as in matched Linear B (0.055-0.089); same scribe -> shared word-initial/-final signs is much weaker at HT (0.013/0.028 vs 0.088-0.122; 2-6% of draws); across all Linear A, scribe is the strongest link (0.10-0.12), site and object type small, genre nothing beyond object type. Finding languagebylayer (against). Narrower combined picture: Minoan scribes are linguistic units like Mycenaean ones but not economic ones. Paper unchanged; reported to the owner.

- 12:40Z People-or-goods follow-up (analysis/net/people_or_goods.py, 2,000 matched draws, same labeller both scripts, threshold 0.3): persons among a scribe's own repeated words HT 0.60/0.47 vs KN 0.58 (49% as high), PY 0.30 (16%) - no contrast; finding peopleorgoods (against). The 12:35Z wake-up's seal-geography task was deferred for the owner's combined-result request; next wake-up stress-tests the word-form contrast instead (seal geography later).

- 12:46Z Owner (07:44-07:46 local): the prefix/suffix result is in Davis's 2026 book (and Davis 2014; Duhoux 1978) - not new. Applied: v3 cites duhoux1978, davis2014, davis2026; one-sentence summary and abstract now say the matched test confirms an earlier proposal (no "unlike Greek" headline); grammar subsection retitled "A proposed Minoan grammar under a matched control" and opens with the prior proposal; Fig. 3 caption retitled; the red to-do on prefixes removed; index.html and key-findings reframed; the outline's draft abstract updated. Note for later: Davis's syllabotactic chapters (positions of syllables in words, Eteocypriot against Cypro-Minoan) likely overlap our positional-propensity and Cypriot tests - not yet read. check_v3 38/38.

- 14:05Z Owner (08:26 local): "is there another language Minoan survived into?" Candidate-language screen (analysis/net/candidate_language.py with candidate_corpora.py and lbspell.py; 10,000 draws at Linear A's 785 word types, affix balance 200 draws): other languages respelled with Linear B spelling rules and compared on word-shape signatures. Pipeline check passes (Iliad respelled sits by Pylos, 5.7; Knossos-Pylos 6.0; Iliad to Linear A 22.2). Nearest running text: Hebrew with clitics split (93% of paired draws; structural 0.7, inside the same-language distance 4.2), then Akkadian, Hebrew as written, Latin, Indonesian; Greek and the suffixing agglutinative languages (Turkish, Finnish, Hungarian, Georgian, Basque) are far. No corpus within the same-language distance on all measures (8.3 vs 6.0). Priors (Davis 2026 ch. 2; Duhoux 1978) favour an isolate with Hattic the only typological neighbour; no Hattic corpus, Eteocretan too small. Root-and-pattern test (root_pattern.py) fails its known-answer check. Finding candidatelanguage (open). Literature: Davis 2026 is in the library after all (txt_container/W7138899230 and chapters), so item 5 is unblocked; 391 hypothesis sentences extracted to linear-a-papers/derived/ (outside the repo). Downloads stalled because the browser pane is hidden; owner asked to reopen it.

- 14:20Z Priors, first pass (owner 08:26: "all known facts should already be a prior"): analysis/make_priors.py writes data/priors.json and notes/priors.md - 53 claims from the literature (Davis 2026 Appendix A, Salgarella 2024/2025, Facchetti 2017 review, 391 hypothesis sentences from 173 library texts), each with sources, status, our finding ids and whether we rediscovered it (14 rediscovered). Testable but untested: hurrian, cm-different, u-reduction, gra-land, feast, lb-from-tablets, radix, wine-variants, *34-minoan. Paper not edited (owner to see the list first).

- 14:35Z Priors, second pass: 10 more from 19 further Linear A papers (Younger 2015 on I-/A-/-TU meanings and roundel rim seals; Pope 1960 scribes sealed roundels; Uchitel 2007/2017 occupations and ships; Was 1971-74 metrology; Davaras 1972 second libation formula; Gordon 1976 HT 31; Chadwick 1959; Tomas 2014 Potnia). 63 priors; all finding ids checked against findings.json. Browser pane still hidden, downloads waiting.

- 14:22Z Root-and-pattern test at 2,000 draws (data/root_pattern.json): Linear A 1.09; Hebrew 1.08, Akkadian 1.09, Arabic 1.17, yet Tamil 1.09 and Hittite 1.09; fails its known-answer check, recorded in candidatelanguage. Mac was unreachable 14:14-14:20Z; built-in browser tools dropped from the session for a while, so the Zenodo/OpenAlex blobs fetched earlier may be lost.

- 14:30Z Untested prior tested: Pierini 2025 on *34 (analysis/net/sign34_deposits.py). Knossos tablets with findspot 1,627; RCT+NEP share 0.33; *34 on 5 of 6 early tablets (binomial p = 0.018); among 13 same-frequency signs only a2 (6/6) as concentrated. Finding sign34 (holds, small n); priors updated.

- 14:30Z Priors: added the three literature-origin entries of data/hypotheses.json not yet listed (KU-NI-SU Semitic emmer; seals as offices; grain-listed words as recipients, which our recipients finding rediscovered). 66 priors. Browser pane still hidden.

- 14:40Z Owner (09:32 local): "keep going". Priors from Davis 2026 chs. 4-6 and Epilogue: Packard 1974 and Davis ch. 4 already ran positional sign statistics with a Linear B control (so signpos, affixinventory, vowelposition, grammarrobust refine an existing method); Davis Part II's syllabotactic same-language tests are the family our onelanguage/chdiscstructure/candidatelanguage tests belong to; VSO predicts prepositional prefixes; Davis names no language family. 70 priors, 17 rediscovered. Library gap: Davis ch. 4 body (doi 10.1017/9781009562331.005) is not in the text - queue for download.

- 14:50Z Priors 74 (added SA-RA2 and TE per Schoep 2002 and Davis 2026; Younger's vowel harmony, which our vowelagree test speaks against; Younger's Linear A/B look-alikes). New notes/novelty-vs-priors.md sorts all findings into: repeats a published claim / tests one / no prior found (with the caveat that the library is still being read).

- 15:05Z Prior tested: Schoep's SA-RA2 / TE exclusion (analysis/net/sara_te.py, 10,000 permutations, Linear B pair control). 0 of 207 HT tablets carry both (20 each); chance 1.8%, within deposits 3.4%; Linear B exclusive pairs reach p<0.05 in 0-3%. Scribes almost disjoint (only Scribe 2 writes both), so scribal habit is not excluded. Finding sarate (open).

- 14:45Z Quick look (not a finding): on Linear A tablets, words ending -TI/-TE are followed straight by a number as often as other words (58% vs 54%; first word 24% vs 18%, n = 55 and 797); Linear B -ijo adjectives show the same small heading lift (24% vs 18%). Position cannot tell a toponymic adjective from a name, so the te-ti prior stays untested in meaning.
- 14:48Z Hattic check for the candidate-language screen: Wiktionary lists 6 Hattic lemmas; no open Hattic corpus exists (Soysal 2004 is the glossary), so Davis's Hattic comparison cannot be run by our method. Note: the hidden browser pane still fetches and reads pages; only file downloads fail.

- 15:50Z Re-ran the interrupted word_form_scribe stress test at 10,000 draws (in the cloud workspace; same code). Weaker same-scribe word-form sharing at HT holds overall (KN 1.8%/6.2%, PY 1.3%/2.3% of draws as low) but fades with goods held fixed (KN 13%/17%) or top signs removed (KN 8%/27%, PY 18%/9%). Added to finding languagebylayer; script and data now tracked.

- 15:10Z Opportunity item 2 (change over time at Knossos; analysis/net/knossos_time.py, 10,000 findspot permutations): early RCT+NEP deposits are not more Minoan than random sets of later findspots - Linear A words 1.8% vs 1.5% (p 0.09), -u endings 3.6% vs 3.4% (p 0.31), rare Linear A-shared signs 7.0 vs 14.6 per 1,000 (later higher, mostly *56). Only *34 (and a2) cluster early. Finding knossostime (against).

- 15:20Z Opportunity item 6 (arithmetic anchors; analysis/net/total_entries.py): 9 HT documents with checking KU-RO totals carry 45 entry word types; the ledger already has 39 as persons, 6 are new (*86-KA, DA-KU-SE-NE-TI, I-DU-TI, MA-I-MI, PA-DA-SU-TI, TA-RA); Linear B key says such entries are persons (76%) or titles (24%). The arithmetic route is nearly spent. Finding totalentries (open).

- 15:25Z Opportunity item 7 (seals; analysis/net/scribe_seal.py): Pope 1960's "scribes sealed their documents" tested. HT nodules: seal predicts hand weakly (kappa 0.24, 362 nodules, 13/17 multi-nodule seals have 2+ hands); Thebes Wu one-to-one (kappa 1.0); HT at Thebes's seal profile 0.46 (0.24-0.71), below Thebes in all 2,000 draws. Sealing and writing were separate jobs at HT. Finding scribeseal (against); prior scribe-seals now contested.

- 15:30Z scribeseal caveat checked in the data: the Thebes Wu edition's ten hands (alpha-kappa) map one-to-one onto ten seal letters in parallel order, and 30 of 59 nodules have no hand, so the data cannot show whether Thebes hands were identified independently of seals; finding text updated (HT half stands on its own). Opportunity item 3 (attribution-free palaeographic hands from SigLA): our local SigLA data hold sign values only; shapes live in SigLA's site (database.js is a 2.2 MB OCaml-marshalled blob, drawings per attestation; CC BY-NC-SA). Not feasible without bulk downloads and a decoder; parked, needs the owner's go-ahead.

- 15:35Z scribeseal robustness: with hands and seals of 5+ nodules (280 nodules, 11 seals, 14 hands) 6 of 11 seals still carry 2+ hands; every hand writes one mark only (attributions may partly follow the mark), yet several hands write the same mark under one seal (CMS II.6 117: KU by 4 hands) - one office, several writers. Finding text extended.

- 15:40Z notes/big-picture.md: new section 0 summarising today's daytime work (priors first; candidate-language screen; sign34, knossostime, sarate, totalentries, scribeseal, word-form stress test; what is blocked). novelty-vs-priors refreshed: 24 repeat, 32 test, 44 no prior found.

- 15:45Z Priors 78: from Salgarella 2024's sections on transaction terms (MA+RU wool; KA-I-RO/KI-RA balance and KU-RA/DA-I totals, too rare to test; A-DU also a prefix; heading terms by position). Schoep 2002 is not in the library (only cited); of Hallager on roundels we hold the CMS Beiheft chapter, not the 1996 volumes - both on the download list.

- 15:55Z OCR (device tesseract, 200 dpi) of the five scanned library papers that had no text layer: Younger on Hieroglyphic transaction terms and wool units, Rehak and Younger on the Pyrgos roundel and on Neopalatial administration, and a Cretan Hieroglyphic review (99 pages); extract_hyp rerun (3,117 candidate sentences). Priors 83: Hieroglyphic forerunners of KU-RO/KI-RO, double-mina wool units, roundel procedure (scribe holds, seal owners impress - fits scribeseal), inter-site sealing, the two Neopalatial political models. The three short Davis files are front matter, not scans. Page images kept outside the Mac folders.

- 16:00Z roundel-procedure prior (Rehak and Younger: impressions = transactions; scribe plus two seal owners) cannot be tested: data/objects.json records no impression counts for the 154 roundels (seal identity for 28 only). Needs Hallager 1996's catalogue. novelty-vs-priors refreshed.

- 17:15Z Owner (12:02 local): "yes download, also show browser pane". Pane shown. Saved: Zenodo batch 2 (37 PDFs), expanded OpenAlex list (1,337 works, 708 OA; 427 core-topic OA works not in the library, queue in linear-a-papers/incoming/queue2_core.json), Zenodo batch 3 (62 more PDFs). Library now 285 texts; 3,985 hypothesis candidate sentences. Non-Zenodo sites mostly block cross-site fetch; per-site saving is slow and some sites need approval. KEY PRIOR: Goi 2026 (preprint, 6 Dec 2026) already uses Linear B cut to Linear A's size as a test bed, tests ~130 languages with positive controls and fake word lists, and finds no match - close to our matched design and language screen; must be cited. Priors 86.

- 17:45Z SigLA download complete (owner's go-ahead 12:02 local): 827 documents, 5,189 sign drawings with readings and positions, in linear-a-papers/sigla/ (outside the repo, CC BY-NC-SA). Opportunity item 3 (analysis/net/sigla_hands.py; distances computed on the Mac from the drawings, 10,000 permutations run in the cloud workspace from the dumped matrix): published HT hands draw shared signs more alike (p 0.0001, also within findspot); same site not (p 0.65); nearest-neighbour hand assignment not yet possible (11% vs 7%, p 0.11). Finding siglahands (holds). Goi 2026 preprint shown in the browser pane at the owner's request.

- 17:50Z Owner (12:47 local): Goi 2026 is weak, one of many people applying Claude. Priors now have a separate 'preprint' tier for unreviewed 2025-26 preprints (Goi, Walter-Evans, Halloub): overlap to check, not known facts, and not counted as rediscoveries.

- 20:55Z Owner fetched four items (15:47 local): Davis 2026 ch. 4 (34 pp.), the Thebes Wu nodule edition (Piteros, Olivier and Melena 1990, 86 pp.), Hallager's "Sealing without seals", and a 6-page review of Schoep 2002 (not the book). Filed in linear-a-papers with text. Thebes edition: hands identified palaeographically; handling traces show the seal user normally wrote the nodule (about ten exceptions) - so the Thebes side of scribeseal is an observed practice, not an artefact; finding text updated. Davis ch. 4 confirms the affix list via Packard-style positional statistics with a Linear B control (already a prior). Priors 88. The Academia bundle also held an installer (.dmg), left unopened.

- 21:20Z Owner fetched more (16:13 local): Tomas 2010 (Linear A vs B religious administration), Schoep 2001 (Ktema 26, the role of the Linear A tablets - a short version of her 2002 argument), Weingarten and Hallager 1993 (five roundels from Malia), Perna 2016 (birth of administration and writing, KE-RA-ME-JA). The second download was the Schoep review again; the Academia bundles also held an installer (left unopened). Priors 92; library 304 texts.

- 21:35Z Owner (16:29 local): we don't cite preprints - recorded in CLAUDE.md. Schoep's 1996 Leuven thesis is not online in open form: catalogues call it unpublished; CRL lists an online copy for member libraries only (record 95955090-0d2a-55de-bc9c-5d5b8c46c3a6, refused our browser).

- 21:45Z Owner (16:37 local): rewrite the big picture in CLAUDE.md, then continue P2-P6. CLAUDE.md: 'Where we stand' rewritten for 9 Dec (priors first; language results all published or null; administrative contrast as candidate headline); North-star checklist updated (N2, N3 done/against; N4 parked; N5 one more try via seals; N6 headline candidates); outcome added to the 'main result' section; three owner entries re-dated to the night of 8 Dec.

- 22:00Z P2 gate run: concept prior held out on Linear B (`co/concept_prior_heldout.py`, 1,000 half-splits of 583 farm-goods documents). Frequency band predicts a key word's semantic field only slightly better than the base rate: +0.054 bits per word (5-95%: -0.04 to +0.14), accuracy 23.8% vs 22.4%. Not admitted to the evidence store as a per-word factor.

- 22:20Z P4: SigLA word readings rebuilt from the scraped sign records (`co/sigla_manifest_words.py` -> `data/sigla_words.json`): SigLA marks each syllabogram with the parity of its word, so parity changes give word division. Known-answer check on the 595 objects whose SigLA export we hold: 587 rebuilt identically, 1,005 of 1,008 words recovered. 153 objects gain a SigLA reading; `sigla_check` now compares 388 objects (was 350), 33 of them through the rebuilt words (18 agree, 8 with a real reading difference, the rest only partly recorded in SigLA). Objects with no cross-check at all: 127 -> 121. Annotation notes distinguish partial SigLA records from reading differences. Our corpus has a stray private-use character in RA-*164-TI on HT 17 (to fix in the corpus layer).

- 22:35Z P5: power for the scribe-seal result (`net/power_seal_deposit.py`, 2,000 draws per size). Deposits drawn from Haghia Triada's nodules look like Thebes (kappa >= 0.9) in under 3% of draws once they have 3 seals x 3 nodules (9 nodules), under 1.5% at 12. So one modest deposit outside HT with hands attributed decides whether HT's several-hands-per-seal practice is general. Recorded in data/power.json.

- 22:55Z P6: findings page now shows, under each finding, the published claims it repeats or tests (from data/priors.json; preprints left out per the owner's rule), plus three filters: repeats published work (24), tests a published claim (39), no published counterpart found (35). Checked in a headless browser: renders, no console errors.
- 22:50Z P5 follow-up: Hallager's 1996 roundel chapter already shows several hands on one Khania seal (seal 13, at least three hands) - added to the roundel-procedure prior. A quantitative Khania test needs his per-roundel seal catalogue; added to incoming/for_owner.md.

- 23:20Z Scribe-seal at Khania: SigLA document pages give each Khania roundel's and nodule's seal by CMS number (read in the browser pane; data/khania_seals.json, 99 objects). Joined to GORILA hands: 34 objects, 9 seals, 11 hands, kappa 0.44 (p 0.0001); roundels only 0.60; four seals with several hands, three hands with several seals. Haghia Triada at Khania's seal profile: 0.51 (0.26-0.79). So the Minoan pattern (sealer is not the writer) holds in a second deposit, against Thebes's one-to-one 1.0. Finding scribeseal updated.

- 23:40Z Seal -> mark at Khania (`net/seal_mark_khania.py`): 97 roundels and nodules, kappa 0.32, against 0.85 for Haghia Triada nodules at Khania's seal profile. The Haghia Triada pattern of seals tied to one commodity mark does not carry to Khania's roundels (document type may matter). Added to sealcontrol, caveat on specialisation. The sealer-is-not-writer result (scribeseal) does carry.

- 23:55Z SigLA seal lines read for all 827 documents. Cross-site seals: none among inscribed documents (KN Wc 3's SigLA entry repeats the Khania lions numbers, likely a data-entry carry-over; Hallager lists KN Wc 3 as a multi-seal roundel). Our Haghia Triada seal identifications agree with SigLA on 140 of 145 objects; recorded as a robustness check for scribeseal and sealcontrol, with the Khania results (scribeseal holds, sealcontrol weakens).

- 00:05Z N5 one more try (seals as the geographic channel): only 5 of 886 sealed objects carry a word of kind place (PA-SE-JA on HT Wc 3001/3002, seal 142; KA-KU-PA on HT Wc 3015/3016, seals 11 and 21; KN Zf 13). No inscribed document shares a seal across sites in SigLA. Too thin; N5 parked.

- 00:15Z P4 dark artifacts: 87% of word tokens on the 25 dark artifacts are found on that artifact only (half-read artifacts: 52%; all: 61%). Distributional evidence cannot reach them; recorded as a ceiling in CLAUDE.md.

- 00:25Z Second Mycenaean seal control: our Linear B corpus has KN Ws (21 sealings, hands 103/124) and PY Wr (20), but no seal identifications; Thebes Wu stays the only Mycenaean deposit with seal + hand. Big picture regenerated (101 findings: 47 hold, 37 open, 14 against).

- 00:40Z Khania drawings test (`net/khania_drawings.py`, 2,000 shuffles): does a seal predict how a sign is drawn, independently of the published hands? Inconclusive: same-hand pairs are not drawn more alike either (p 0.47; only 12 different-hand pairs of the same sign, because Khania hands mostly write one sign each), so single-sign 24x24 tracings have no power here. Not a finding; the scribeseal Khania result rests on GORILA's hands.

- 00:55Z P5 language side (`net/candidate_power.py`, 100 reference and 200 test draws per size): small Linear B Pylos samples land nearest to Greek (Knossos or respelled Homer) among 23 corpora in 80% of draws at 20 word types, 88% at 30, 99% at 60; Knossos alone is nearest only 36-49% (Homer and Knossos compete). An Eteocretan list of 30-60 word types would suffice for the screen; none in the library (Duhoux 1982 needed; added to for_owner.md).

- 01:05Z Eteocretan checked (Wikipedia summary of Duhoux 1982 and Guarducci, IC III): five certain inscriptions, two partly unsegmented; well under 20 reliably divided word types. Below what the word-shape screen needs (80% recognition at 20 types). Eteocretan cannot be screened; noted in CLAUDE.md.

- 01:20Z P6: Seals page gains 'Who sealed and who wrote: three deposits' (HT 0.24, Khania 0.44, Thebes 1.0) and a Khania seal table (seal, objects, GORILA hands, first signs; from SigLA). Checked in a headless browser: renders, no errors.

- 01:35Z N1: `net/network_graph.py` writes the single heterogeneous graph (data/network_graph.json: documents, words with kinds, sites, findspots, seals incl. Khania, hands, commodities; contains/found_at/in_room/sealed_by/written_by/records edges). P0 gold: a Pylos Cn rule (word after pa-ro = person) tried and dropped - only 1 of 4 overlaps with the hand key agree (line breaks put places after pa-ro).

- 01:55Z Owner question: is the 80%+ lexicon new? `co/lexicon_novelty.py` → data/lexicon_novelty.json (categories only, no text). Of 328 words with a kind at 80%+: a published kind agrees for 44 (readings layer or Younger 2024 calls it a place/name/term within 60 characters); conflicts for 7 (DA-RE and DI-KI-SE: we say person, Younger 'presumed toponym'; MA-DI; TA-TI; KI-KI-NA; E-*82; DA-I-PI-TA); 212 appear in Younger's texts with no kind stated nearby (transliterated, tacitly names); 65 not found in his text, mostly ligature and vessel-sign compounds whose notation differs (*309, *4xx-VS), so not evidence of novelty. Heuristic triage only; GORILA indices and Schoep 2002 not yet compared. DA-RE flags a weakness: it is a 'group' entry (people counted under it) yet the fine kind says person at 0.99 - a group entry fits 'men of a place'.

- 02:10Z Group entries (counted with 2+ people) checked on Linear B before changing anything: person or title 13 of 26 key words, place 8, transaction/qualifier 5 (data/people_counts.json). Added as a likelihood it raises 'person' (which in our store includes titles and designations), not 'place'; 8 more words crossed 80% including TE-KE and KU-ZU-NI that Younger calls presumed toponyms. Reverted: the Linear B rates do not support demoting group entries, and adding the factor would partly double-count the list evidence. DA-RE / DI-KI-SE stay open conflicts with Younger; the honest label is 'person or designation', and the site should say that 'person' includes titles.

- 02:25Z Novelty triage extended to the reviewed library (`co/lexicon_novelty_library.py`, 107 files, preprints excluded via OpenAlex type and host): kind stated and agreeing 28, differing 10 (adds DI-NA-U, DI-DE-RU, U-*49 as 'place' cues near words we call person), mentioned without a kind 220, not in the library 70. Combined with the readings layer and Younger: the 80%+ lexicon mostly gives an explicit, error-rated kind to words the literature transliterates without typing.

- 02:40Z Novelty triage, combined with the 143 published proposals (data/proposals_verdicts.json: Younger's online lexicon, Valerio, Gordon, Davis...): of 328 words at 80%+, 59 agree with a published kind (+7 by text cue), 14 differ (8 against a published proposal: MU-RU, KA-PA 'total', JE-DI, KU-NI-SU 'emmer', U-TI, DA-ME, KI-KI-NA, DA-MI-NU; 6 by text cue), 248 have no published kind (150 'name', 76 person, 22 other signs). Proposal categories mapped after a first pass had left place:<coords>, formula and recipient unmatched. No place, term or religious word is without a published kind: RI-RU-MA is Valerio's Riruma (2007). The lexicon's new content is the error-rated typing of untyped names, not new kinds.

- 03:05Z Calibration check for rare words (`co/coarse_by_uses.py` → data/coarse_by_uses.json, 60 draws): on Linear B the class 'name' from list votes is right 100% for words with 1-2 uses, 80-90% for 6+ uses. But the rare words in the key all come from the shepherd/place formats (series key); the hand key has none with 1-2 uses. So the rate for rare words is untested against rare non-names. 280 of the 328 lexicon words at 80%+ have 1-2 uses: the lexicon's error rate is optimistic for them until rare goods/term words enter the Linear B key (P0 item added).

- 03:25Z Rare non-names added to the Linear B key (`lb_gold_series.RARE_OTHER`: 40 descriptive words of PY Ta, KN Sd/Sf/So, PY Sa/Sh, KN Ra; the 5 also in the hand key are all non-names there). Rerun of `co/coarse_by_uses.py` (60 draws): rare non-names voted into 'name' 0 of 846 times; the name-class rates are unchanged. The list method does not push rare descriptive words into names; the residual risk is a goods or term word inside a list of names, which the inventories cannot test.

- 03:40Z Owner question (19:02 local): why are so many words seen once? Known answer: Linear A 1,373 readable word tokens, 988 types, 84% of types seen once. Linear B cut to the same number of tokens (200 draws): Knossos 80% (78-83%), Pylos 80% (75-85%). So the hapax share is mostly what any archive this small shows; Linear A sits at the top of the Linear B range (more sites, unique votive texts). It cannot by itself show a lost papyrus archive; the archaeological case for perishable documents (flat-based nodules that sealed folded parchment, Hallager; ink inscriptions; Pope 1960) is separate and published.

- 03:55Z Residual risk tested (`co/single_list_votes.py`, 40 draws): if a Linear B key word is seen in one list only, a non-name is voted 'name' 25% of the time (44% under 3+ unanimous votes, because long name lists also hold terms), a name 93%. One-list calibration P(name | vote): 0.875 (1 unanimous), 0.95 (2 unanimous), 0.70 (3+ unanimous; pooled rate was 0.94). Applied in evidence.py to words seen 1-2 times: KI-KI-NA 0.94 -> 0.70, MA-RU below 80%; 80%+ words 328 -> 326. Network graph, artifact coverage and annotations rebuilt.

- 04:20Z Owner (19:09 local): accounting terms should be easiest with numbers around them. `co/term_arithmetic.py` → data/term_arithmetic.json: five relations a term's number can have with its document (sum of entries before = total; sum after = heading total; total minus entries = balance; sum of a run elsewhere = sub-total; equal to another entry), exact up to rounding, each against the same check at every position. Only KU-RO passes (sum before 3 of 12 vs 2.9% chance, p 0.005). The bottleneck is preservation: of ~25 terms only KU-RO (14) and SA-RA₂ (6) have more than two occurrences with a number on an undamaged document; I-RA₂ 0 of 8, SI-KA 0 of 6, DA-KA 0 of 5, KI-RO 2 of 16. Leads (not significant after correction): QA-*310-I and DA-SI-*118 once each equal the sum of the entries after them (HT 8a, HT 99b).

- 04:30Z Lexicon novelty rerun on the recalibrated ledger (326 words at 80%+).

- 04:50Z Term fingerprint (`co/term_fingerprint.py`, 2,000 shuffles): eight positional features per term (number or logogram follows, first word, entries before/after, relative position, size of its number against the others, equals the sum before), matched to 18 Linear B terms in five meaning groups (total; owed or not delivered; delivered or given; assessed or due; land and payment). Gate on Linear B, leaving each term out: 39% right against 28% for the commonest group and 18% shuffled, p 0.08 - FAILS. Not applied to Linear A; the Linear A placements in data/term_fingerprint.json are not to be used. Position alone does not separate Mycenaean term meanings.

- 05:05Z Section-level arithmetic (`co/term_arithmetic.py` SEGMENTS=1 → data/term_arithmetic_segments.json): damaged tablets used inside intact runs; checks rise about 1.7x (sum-before 171 → 291). KU-RO firmer (5 of 22 equal the sum before, 3.1% by chance, p 0.0005). Checkable now: KI-RO 9, SA-RA₂ 15, A-DU 2, KA-PA 2; I-RA₂, SI-KA, DA-KA still 0. None of KI-RO, SA-RA₂, A-DU shows any of the five relations above chance. Leads only (many tests): DA-SI-*118's number equals a run of other entries 3 of 4 times (p 0.009 before correction; HT 85a, 99b, 122a). Accounting terms beyond KU-RO are not reachable by arithmetic in the surviving tablets.

- 05:20Z P1 heading class (`co/heading_kinds.py` → data/heading_kinds.json): on Linear B, a word that opens a document without its own number and with 2+ numbered entries after it is a place in 14 of 28 keyed cases (entries: 35 of 159; Fisher p ≈ 0.003) and a person in 1 of 28 (entries 31 of 159). Headings are places or functions, rarely persons. Linear A has 46 such heading words; several are labelled name/person in the store (KA-PA, JE-DI, PA₃-NI-NA, *21F-*118). Candidate factor 'heading slot' (place or title, not person) - needs the G5 gate on Linear A anchors before entering the store.
- 05:30Z G5 for the heading factor cannot be run: the only Linear A anchors among the 46 heading words are three transaction terms (A-DU, KI-RO, KI-RA), none a person or place. Note the contrast: anchored Linear A headings are terms, Linear B headings mostly places (1 transaction term in 28). Factor not entered; recorded as a lead.

- 05:45Z `co/untyped_recurring.py` → data/untyped_recurring.json, notes/untyped-recurring.md: the 35 words on 2+ documents with no kind at 50%+, each with sites, slots, logograms after it and neighbours. Groups visible: Haghia Triada headings (A-KA-RU, A-SI-JA-KA, MA-KA-RI-TE, KA-RU, SA-RO once); single words that end an inscription at scattered sites (JA-SA, A-MA, A-JA, RE-JA, A-NE: Iouktas, Malia, Palaikastro, Petras, Syme, Thera - short votive or owner inscriptions); words before a commodity sign (PA-SE GRA/VIN, KA-KU-PA CYP, KU-MI-NA-QE CAP). Ready for the owner to pick targets.

- 00:50Z Owner (19:48 local): note all decipherment ideas and do them one after the other. Plan P8 (Q1-Q8) written into CLAUDE.md; starting with Q1 (names as cribs).

- 01:25Z P8 Q1 done: finding 'namecribs' (holds). `net/name_cribs.py`, 1,990 shuffles in six chunks. Knossos: exact 7 (0.48), -o 14 (1.6), other vowel 4 (0.9), -jo/-ja 2 (0.17), A- dropped 1 (0.0); 27 of 28 matches are names/places (vs 67%, p 0.00002). New: Greek feminine -a beside masculine -o on one Minoan name (KA-TA-RE: ka-ta-ro, ka-ta-ra), ethnic -jo on a Minoan place (SU-KI-RI-TA / su-ki-ri-ta-jo; SA-MA-TI / sa-ma-ti-ja: SA-MA-TI likely a place), A-PA-RA-NE / pa-ra-ne. Pylos: 4 exact Greek look-alikes only. Calibration: LA at KN 1.6% exact vs KN at PY 12.4%.

- 01:40Z P8 Q2 (`net/formula_depth.py`, 10,000 shuffles within region): formula variants sit mostly at the word end (18 of 32) or start (10), but do not cluster in inscriptions (p 0.996; final changes p 0.87): too few formula words per inscription for 'depth' to show agreement. PK Za 11 changes three endings together (-E, -TI, -MI-NA), one case. Inconclusive; needs a Linear B lemma key to tell inflection from spelling.

- 01:55Z P8 Q3 (`net/bundle_order_lb.py`, 10,000 shuffles): Linear B (74 documents with 2+ of grain, oil, olives, figs, wine, cyperus) puts grain first (47 times before figs) and figs before wine and oil. SA-RA₂ bundles follow the Linear B majority order in 28 of 37 pairs (p 0.005), all Linear A documents in 82 of 123 (p 0.0009). Confound: 'commoner good first' (Linear A frequencies) fits 29 of 43 bundle pairs. Open: the shared order may be a general staples-first habit.

- 02:05Z P8 Q4 (`net/before_logogram.py`): Linear B gate fails - concentration on one commodity sign does not tell goods words (qualifiers, goods, functions) from parties (persons, titles, places): 69% leave-one-out vs 72% majority, 137 keyed words. Linear A placements not used.

- 02:15Z P8 Q5 parked (4 Linear A words before vessel signs; HT 31 vessel words are ligatures), Q6 partly done and blocked on dedication corpora, Q8 stated (no related language passes, so cognate-model decipherment does not apply). Next: Q7 joint constraint solver.

- 02:25Z P8 Q7 scoped, not built: the constraints act on separate unknowns (fraction values; kinds; spelling), and for kinds the evidence store is already the gated joint model; the message-passing solver failed G5 earlier. P8 complete: Q1 holds (namecribs), Q2 inconclusive, Q3 open (confounded), Q4 fails gate, Q5 parked, Q6 blocked on corpora, Q7 not built, Q8 stated.

- 02:35Z Correction to Q1: the -a forms are not a feminine of the Minoan names. In Linear B, qa-ti-ja is one man (KN As 1519, VIR 1), ku-ni-ta a group of men (KN B 798, VIR 3), ka-ta-ra goes with saffron (KN Np 85); they fit Greek masculine -a stems. sa-ma-ti-ja is a woman (KN Ap 639, MUL 1): the feminine ethnic of SA-MA-TI. Finding namecribs reworded.

- 02:50Z namecribs follow-up (`net/namecribs_contexts.py`, 10,000 draws): the 26 matched Linear B words stand on 79 Knossos tablets, mostly D sheep tablets (40) and personnel lists; early-deposit share 13% vs 12.6% for keyed Knossos names (p 0.44): no chronological concentration. Prior 'greeknames-o' now lists namecribs (Lejeune; Steele and Meissner 2017).

- 03:05Z namecribs robustness (record.py): holds without the published pairs (15 vs ~3.1), on SigLA's readings (23 vs ~2.9; Pylos none), and with 2-sign words (noisier). p-values rebuilt.

- 03:15Z Owner (20:01 local): more hypotheses. Plan P9 (R1-R8) in CLAUDE.md; starting R1.

- 03:25Z P9 R1 against (`net/shared_names_sites.py`): names shared with Knossos come from Haghia Triada, Zakros, Khania, Petras, Phaistos, Prassa in the same mix as Linear A names overall (no central bias, p > 0.2).

- 03:45Z P9 R2 not testable (2 Minoan-named shepherds with places), R3/R4 covered by existing findings, R5 against (HT sealing-device words: 5 of 31 on HT tablets vs ~14 for random words; Thebes control at chance), R6 not testable (HT roundels carry words, not mark families).

- 04:00Z P9 R7 inconclusive (names with ra2/pu2/ta2: 1 of 32 match Knossos, ~3 expected); R8 against - formula slot 2 holds places (5 of 13 are Dikte/Ida/Tylissos-type anchors, Fisher p ~1e-7), confirming the published reading. Note: the evidence ledger still lists RA-\U000fd1eb-TI (evidence.py reads the uncorrected corpus); to fix.

- 04:15Z Owner (20:07 local): standing rule - always generate new hypotheses; priority - simulated annealing of meanings for the few unknown multi-context words. Written into CLAUDE.md (rule + Plan P10 M1-M5); starting M4, the Linear B gate.

- 04:45Z P10 M4 Linear B gate (`co/meaning_anneal.py`, 20 splits, 30% of 341 words hidden, 11 classes): unary 40.5%, local 48.5%, annealed 48.6%, commonest 39.8%. Annealing adds nothing over using known neighbours (p 0.85); at Linear A-like sparsity (80% hidden) everything falls to the commonest class. Gate fails for now; M6 (stronger constraints: arithmetic ties, variant ties, whole-tablet commodity profile, coarser classes first) added.

- 05:10Z P10 M6: coarse classes + whole-document commodity sign, 19 Linear B splits: local 73.2% vs commonest 66.0% (p 0.0005), annealed 72.8% (no gain, p 0.24). Variant ties: 41 pairs in the key, 63% same class. Structural reason: Linear A's 60 unknown multi-context words share a document in only 38 pairs (3 with 2+ documents), mostly via KU-RO - a nearly disconnected constraint graph, so annealing has nothing to propagate.

- 05:25Z P11 S1 fails at Linear A-like sparsity (90% hidden, scored on non-party words: all methods below the 'goods' baseline of ~74%). Owner (20:15 local): story-based world building from his novel set at Knossos - Plan P12 (W1-W5) with guard rails (story = hypothesis generator; gate genre assignment on Linear B series). Manuscript stays outside the repo.

- 05:45Z P12 W3 Linear B gate (`co/story_genres_lb.py`): signature genres right for 68% of 4,202 documents (commonest 42%); commodity genres well recovered (metal 87%, vessels 83%, livestock 71%), social genres poorly (people 39%, offerings 28%; offerings look like ration tablets). The story's social occasions (festivals, teams) need clues beyond commodity signs.

- 01:25Z (10 Dec) P12 W4 (`co/story_genres_la.py`): 516 Linear A administrative documents get one signature genre each and calibrated probabilities from the Linear B confusion matrix; about 74 people lists expected (24 by signature, 20 at HT), 0 offerings by signature on tablets. New Plan P13 (T1-T6) on telling kinds of people list apart (team vs workers vs recipients vs participants), each gated on Linear B personnel series.

- 01:35Z P13 T2 fails its Linear B gate: rower and worker lists (PY An) share fewer words than random length-matched Pylos documents (ratio 0.39) and fewer than festival recipients (Fn 0.79), the reverse of the prediction; word overlap tracks names vs recurring terms, not stable groups. Linear A people lists likewise below chance (0.63).

- 01:45Z P13 T1 fails its Linear B gate: PY An rower/worker lists have no recurring size (modal share 0.24 vs 0.41, p 1.0); PY Aa/Ab recur (0.71) only through their fixed women/girls/boys format. Linear A people lists show no recurring size either. T2 rerun at 10,000 draws gives the same verdict.

- 01:40Z P13 T3 fails as posed: on Linear B, group nouns (ko-wa, ko-wo) also head ration tablets, so 'heads people lists, never on goods' finds nothing; recurring headings of Linear B people lists are places (pu-ro 12) or group nouns (ko-wa 5). No Linear A people-list heading recurs.

- 02:05Z (10 Dec) P14 (owner: images and findspots as priors): data/iconography.json (23 figural works, own descriptions). I1 fails (site image priors do not predict site genre mix, exact p 0.70). I2 confirms Rehak and Younger 1998 on our data: no bull, bull-leaping or cult ring among the 24 seals on inscribed Khania objects; those rings sealed perishable documents. I4 tentative: HT Villa magazines vs Casa genre mix differ (p 0.026), Linear B gate pending.

- 02:15Z P14 I5 passes: on Linear B, findspot adds to the genre signature (Pylos 80.0 -> 84.6%, Knossos 70.5 -> 80.0%, bootstrap intervals above zero). The HT room prior (Villa vs Casa) can enter the joint annealing (W5). P13 T4 folded into P14. New I7 (local personnel).

- 02:40Z (10 Dec) Owner asked for Heraklion-museum artifacts of the Linear A period on the map: data/artifacts.json (40 objects, own descriptions, source links) and a 'Museum artifacts' map layer (stars around their site; tooltip; tap opens the source). New I9 (raw materials vs *118) and I10 (vessel shapes vs vessel logograms).

- 02:50Z P14 I9 not significant: *118 on 6.4% of documents at the copper-ingot sites (HT, Zakros) vs 2.7% elsewhere, exact p 0.11 over 36 site pairs.

- 03:05Z Artifact photos (Commons links, credited; none stored) and sign links on the map card (data/sign_objects.json). New I11 (acrophony) and I12 (local pictograms).

- 03:20Z P15 G1 logged (quick run; Knossos->Pylos +8 points, reverse 0) and G1b word-class layer: on 231 Linear B gold word types (5 folds), slot evidence 30.7% -> joint with document genres 36.4% (p 0.037); places, titles and religious words gain, persons lose; genres gain ~1 point. Owner asked to keep working all night.

- 03:35Z P15 G2 ablation: only the document-genre factor helps the class layer; cross-site, frequency and one-each-run type features add nothing to the joint model on Linear B (G10 not supported, weak test with two sites).

- 03:50Z P15 G8: at Linear A density (thinned Linear B, six draws) the joint word-class model still gains in every draw, pooled +6.0 points (29.7 -> 35.7%). Fixed a genre-list bug for thinned runs (full-data numbers unchanged). Next: G3 run on Linear A.

- 04:15Z P15: with a representative Linear B key (56% persons) the word-class model's genre factor hurts unless P(genre|class) is learned on inferred genres (then +3.5 points, p 0.018; post hoc). The Linear A run (G3) fails: one word at 0.8 (KU-RO, misclassed), implausible class mix, non-monotone calibration. New G11 (archive transfer inside Linear B), G12 (slot tables learned inside Linear A from anchors), G13 (isotonic calibration).

- 04:30Z P15 G11: inside Linear B, word-class tables do not carry between archives (Knossos->Pylos 16.7%, Pylos->Knossos 9.9%, below the commonest class), but work inside an archive and the genre factor adds 7-12 points there (Pylos 49->61%, Knossos 76->83%). Explains the Linear A failure; next G12 (learn inside Linear A from anchors).

- 04:45Z P15 G12 gate: inside one Linear B archive, ~39 anchors shaped like Linear A's give balanced class accuracy 0.53 (Pylos) / 0.74 (Knossos) vs 0.25 chance; the genre factor adds 12-17 points; EM adds nothing. New G14 (Linear A anchor run), G15 (leave-one-anchor-out on Linear A).

- 05:05Z P15 G14/G15: the word-class layer learned inside Linear A from its own anchors (27 persons, 1 place, 3 transaction) splits names from non-names in a way the model never saw: predicted non-names on 2+ documents are at 2+ sites 47.5% vs 14.0% for predicted names (p 0.0005 within document-count strata). Leave-one-anchor-out persons 26/27, transaction 2/3. New G16-G18.

- 05:20Z P15 G18: Linear A name/non-name classes vs published categories: pre-registered comparison fails (47% vs 42%, p 0.17); post hoc on unambiguous categories 66% vs 52% (p 0.027). 18 confident non-name words listed (SA-RA2, A-DU, DA-RE, MA-DI, KA-PA, SA-RU ...).

- 05:35Z P15 G13: calibrated (isotonic, from the Linear B anchor gate) Linear A classes: 278 of 766 types at 0.8+, 13 of them non-names; words on 3+ documents reach 0.8 at 72% vs 35% for one-document words. G16 blocked (one accepted place on administrative documents), G17 deferred (no goods/title anchors). New G19-G21.

- 05:55Z P15 G21: the Linear A name/non-name split does not depend on the genre factor (removed or shuffled: unchanged, p <= 0.0007); it comes from slot patterns learned from Linear A anchors. G19: all 13 confident non-names survive every anchor drop and 10%-relabel run (41/41); KU-RO held out is still classed non-name at p 1.0. New G22 (paper statement checks), G23 (where the non-names are found).

- 05:59Z P15 G23: the 13 non-names are rarely on people lists (13.8% vs 33.1% for matched names, p 0.0001) but, against the prediction, also less often on totalled accounts (27.7% vs 40.8%, p 0.019). Literature credit: SA-RA2 (Schrijver 2014), A-DU (Pope 1958; Younger 2024; Salgarella 2025), KA-PA (Gordon 1957; Pope 1958). New G24 (commodity-like vs entry terms), G25 (totals and personnel in Linear B).

- 06:02Z P15 G22 library check of the 13 non-names (preprints not used): 5 agree with published term readings (SA-RA2, A-DU, KA-PA, KU-PA, SA-MA), 3 disagree (MA-DI a name; DA-RE a place; *306-TU in a name list), 3 unclear, 2 without readings (TE-RI, A-RI). New G26 (list-run feature to catch names standing before numbers).

- 06:04Z P15 G26 fails (list-length feature does not move MA-DI, DA-RE, *306-TU back to names). G25: Linear B totals go with land and bronze allotment tablets (named holders with amounts), as Linear A totals go with name lists - same accounting habit in both scripts. New G27.

- 06:55Z P15 G27: in Linear B the only cue that separates persons from terms standing before numbers at both sites is the number of documents (persons on fewer; AUC 0.39 / 0.28). The Linear A non-names are frequent words (mean 6 documents vs 1.5 for name anchors), so frequent names (MA-DI, DA-RE) are expected errors. New G28 (frequency-matched rerun).

- 07:10Z RETRACTION: the Linear A name/non-name split of G14 is a word-length artifact (all 13 'non-names' have two signs, like the KU-RO/KI-RO anchors; without the length feature the split and the crosssite check vanish, p 0.53). G13/G19/G22 lists are frequent two-sign words. New G29 (length-safe anchors), G30 (length check on all earlier Linear A word-class results).

- 07:25Z P15 G30: earlier Linear A word-class results survive the length check (roles3 0.714 -> 0.690 without length, p 0.0001; evidence store and combined_kinds show no two-sign shortcut). Only the overnight anchor model was length-driven.

- 07:40Z I11 acrophony: not supported, low power (Linear B control finds only O with o- words; Greek monograms do not co-occur with their full words). G29 blocked (no length-safe non-name anchors in Linear A administrative documents).

- 07:50Z P15 G1 extended grid: Knossos-tuned weights stay at shared-word 2 / room 0.5 (not a grid-edge artefact); Pylos -> Knossos gains nothing with any weights. New G32 (gain by shared-word degree).

- 08:00Z P15 G32: the genre gain from shared words is confined to well-connected documents (Pylos degree 21+: +19.6 points; nothing below degree 6). Knossos and Linear A are mostly unconnected (66% and 66% of documents share no word), so little gain is possible there.

- 08:15Z P15 G31: on Linear A the genre model mostly relabels well-connected documents as 'other' (hub words like KU-RO tie everything together); not trustworthy as it stands. New G33 (drop hub words from the tie, Linear B first).

- 08:30Z P15 G33: the Pylos genre gain comes entirely from frequent genre-specific words (ko-wo, ko-wa, o-na-to, ko-to-na, pe-mo, to-so-de); without words on 20+ documents it is gone. Linear A's frequent words cross genres, hence G31's collapse to 'other'. New G34 (tie restricted to genre-concentrated words, measured on signatures).

- 08:45Z P15 G34: a tie restricted to signature-genre-concentrated words keeps two thirds of the Pylos gain (60.1%); on Linear A it changes 8 of 516 genres - Linear A genres stay at their signature values.

- 08:55Z P14 I7: Linear B names cluster in one findspot (Pylos 25% vs 11%, p 0.023; Knossos 27% vs 8%, p 0.0001); Haghia Triada tablets same direction, 38% vs 31%, p 0.16.

- 09:05Z P14 I12 not supported: goat logogram not commoner at goat-image sites (p 0.39); vessel logograms rarer at stone-vessel sites (p 0.76). Images and accounts track different things, as in I1.

- 09:15Z P13 T5 fails its gate (festival lists not more equal, p 0.19; Linear A contrast circular). I10 marked infeasible (no vessel-shape typology).

- 09:25Z P16 H1 fails its gate: room spread does not separate persons from terms in Linear B (Pylos p 0.52; Knossos reversed) - series are stored by room, so terms cluster too.

- 09:35Z P16 H2 fails its gate (genre-concentrated frequent words in Linear B include more persons, 21% vs 11%); H3 not run.

- 09:50Z P17 K1: the scribe is a strong genre prior on Linear B (Pylos +11.5, Knossos +20.0 points, intervals above zero), stronger than findspot. K2: at Haghia Triada scribe predicts genre beyond findspot at p 0.069 (Scribe 9 people lists, Scribe 2 aromatics, Scribe 8 oil/rations).

- 10:00Z P17 K4: an unsupervised scribe tie in the factor graph lifts Pylos genres 54.7 -> 59.1% alone and 64.2% with shared words (room tie: 55.2 / 62.8%); no gain at Knossos.

- 10:10Z P17 K5: scribe tie moves 5 Linear A documents to people lists (output only). K3 not supported (only Scribe 9 writes people lists; its other documents rarely carry KU-RO).

- 10:20Z P17 K6: the scribe tie does not change within-archive word-class accuracy (Pylos 60.8 vs 61.3%, Knossos 83.3% both).

- 10:30Z P18 L1: hand spread separates persons from terms at both Linear B sites, but REVERSED from the prediction (persons more hands per document: 0.65 vs 0.38-0.41, AUC 0.73-0.76). Length-free; next L2 as a confirmatory test across archives.

- 10:40Z P18 L2: hand spread as a type feature in the anchor gate gives no consistent gain (Pylos 0.585 vs 0.591, Knossos 0.751 vs 0.736); most words have too few documents with a known hand.

- 10:50Z P18 L3: Haghia Triada evidence-store names have higher hand spread than non-names (same direction as Linear B) but only 17-21 words qualify; n.s.

- 11:00Z P19 M1: scribe-based rescue of 'other' documents is informative on Linear B (15.6% / 49.1% right vs 3.2% / 8.3% chance) but not net-positive, since most 'other' documents are truly other. 44 Haghia Triada candidates listed. M2 next (which rescues to trust).

- 11:10Z P19 M2: trusting scribe rescues by genre dominance works at Knossos (0.63-0.88) but not at Pylos (dominance 1.0: 0-8%); no rule carries across archives; stopped.

- 11:20Z P20 N1/N2: same-genre scribes share slightly more vocabulary at Knossos (p 0.0003) but not at Pylos or Haghia Triada; tiny effects, not usable.

- 11:35Z 10,000-permutation tests for the Linear B genre priors: scribe (+0.115 / +0.200) and findspot (+0.072 / +0.084) gains are never reached by shuffled labels (p < 0.0001 each).

- 11:45Z Overnight p-value ledger (data/pvalues_overnight.json): 29 pre-registered tests, 6 survive BH 5%, all Linear B (I5 x2, K1 x2, I7 Knossos, N1 Knossos); no Linear A test survives.

- 11:55Z P21 O1: Haghia Triada scribes are about as specialised as matched Linear B scribes (0.13 vs 0.14 / 0.13), wide limits. New O2 (office size and hand mobility).

- 12:05Z P21 O2 inconclusive: Haghia Triada hands work in 2+ rooms at 0.52 (tablets), between Pylos 0.75 and Knossos 0.34; findspot granularity differs too much.

- 12:15Z P22 Q1: scribal specialisation cannot be replicated at Khania (4 hands) or Zakros (5 hands): estimates -0.05 / -0.13 inside very wide matched Linear B intervals.
- 05:59Z P23 drafted (word type without length). R1-R3 on Linear B (`co/lengthfree_cues_lb.py`): next token and heading position carry class beyond length at both sites (p 0.0001) but point opposite ways at Knossos and Pylos; carried across archives they fall below length alone (KN->PY 0.26 / 0.38 vs 0.42). Quantity passes at Pylos only. I3 seal motifs: descriptive only (one geometric seal on name-only roundels, figural seals on commodity roundels; 1 vs 7 seals).
- 06:02Z P23 R4 passes (no length is better on Linear B); R6 3 anchors per class suffice for person/place; R5 Linear A has 1 place anchor -> chance. R7-R9 drafted.
- 06:03Z P23 R7 fails (2 place anchors, LOO 0/2). R8: HT is a third tablet format (names before bare numbers), JS 0.71/0.69 vs KN-PY 0.67.
- 06:04Z R9 moot; R10-R12 drafted (heading-commodity cue: VIR/MUL lists -> persons).
- 06:11Z R10 fails (VIR/MUL lists name groups, not persons; PY 4.6% persons), R11 moot, R12 fails (only PA-SE-JA recurs, counted as 20 men). R13-R14 drafted.
- 06:12Z R13 passes both gates narrowly (varying quantity -> non-person, transfers); R14 within-site only; R15 (post hoc) 7/27 LA crib persons recur with varying numbers vs 4.9% in LB (p 0.0003); R16 drafted.
- 06:17Z R16 inconclusive (crib persons lean same-office, p 0.18); R17-R19 drafted.
- 06:17Z R17 fails (LB recurring persons not same-hand); R18 moot.
- 06:23Z R19 no gain (qspread inside archive); R20-R21 drafted (anchor-free place/term rule).
- 06:23Z R20 fails (anchor-free rule picks terms at KN, nothing at PY); R21 moot.
- 06:24Z R22-R23 drafted (commodity -> word type, transfer gate).
- 06:24Z R22 fails on power (rho 0.80, p 0.16; livestock->persons both sites); R23 moot; R24 (post hoc) and R25 drafted.
- 06:28Z R24 fails (livestock rule does not transfer); R25 moot; R26 drafted (final-sign siblings).
- 06:30Z R24 fails; R26 half (siblings -> fewer persons, both sites); R27 half; R28 reversed (crib persons have MORE siblings, 16 vs 6.8); R29 passes narrowly post hoc; R30-R31 drafted.
- 06:35Z R30 crib selection artifact confirmed (LB partners 18 vs 8.9 siblings, p 0.0003); R32 post hoc: R15 shrinks to p 0.036 with stem-matched baseline (first written ~0.07, corrected); cribs stand, R15 partly open. R33 drafted.
- 06:41Z R31 fails badly (series holdout 0.18 vs 0.82); R32 superseded; R33 sibling explained by selection (p 0.10), recurrence NOT (7 vs 1.7, p 0.0016) -> R15 stands; R34-R35 drafted.
- 06:47Z R34 in between (LB recurring persons are flock owners); R35 n/a (7 words never before commodity, small bare numbers); R36 post hoc: LB has no analogue -> R15 is a format question; R37 drafted (KU-RO balance).
- 06:47Z R37 fails narrowly (1 balancing doc HT88 with PA-JA-RE; HT117a KI-DA-RO in the untotalled list after KU-RO 10).
- 06:48Z P23 closed (R1-R37). P24 drafted: S1-S3 unit lists as a person source.
- 06:53Z S1 fails threshold (same direction, p 0.03/0.05); S2-S3 moot; S4-S5 drafted (positive-unlabelled person ranking).
- 06:53Z S4 passes (PU AUC 0.91/0.86); S5 fails (KU-RO, PA-I-TO rank person-like); S6 drafted (number size).
- 06:54Z S6, S7 fail (known LA non-persons stay person-like); S8 drafted (anchor contamination test on LB).
- 06:59Z S8: S5-S7 bar too strict (LB fails it too); contamination 30% collapses LB ranking. S9: cribs ~10-20% contaminated (2-5 of 27), upper bound. S10 drafted.
- 07:00Z S10: recurring 7 are most name-like (not suspects); bottom 5 named. S11 fails low power (I-JA-TE once off-admin). S12 drafted.
- 07:05Z S12: dropping the 5 doubtful cribs: person share 0.99 -> 0.70; S13: no random 5-drop gets below 0.88 (but selection by atypicality caveat); S14 drafted (LB control).
- 07:06Z S14: LB atypical-drop lowers person share only 6-8 pts vs LA 29 -> moderate support that some of the 5 cribs are non-persons. S15 drafted (length leak check for the S12 non-persons).
- 07:11Z S15: no length leak, crosssite p 0.12; S16 pooled non-persons p 0.045 (forking paths); S17 'place' class behaves like terms; S18 drafted (logogram adjacency).
- 07:11Z S18 withdrawn (circular); S18b passes (10+ numbers 38% vs 28%, p 0.035); S19 drafted (random-prune comparison).
- 07:17Z S19: 0/20 random-pruned pass both (but 6-38 non-persons vs 229: power confound); S20 drafted (power-matched).
- 07:18Z S20: power-matched, 20/20 random models point the right way on both checks; S10 five dilute (post hoc dose pattern). S21 drafted (one-crib dose-response).
- 07:24Z S21: numbers dose-response rho -0.77 p 0.0001, cross-site none -> fails as pre-set; unpruned model already shows both signals. S22 drafted.
- 07:25Z S22 fails: unpruned model right direction at all cuts, p 0.10-0.23; significance needed data-driven pruning. S23 drafted (exact-match cribs only).
- 07:28Z S23 fails reversed (6 exact cribs: both checks negative). P24 verdict: no robust split. S24 drafted (are 6 anchors enough? LB).
- 07:35Z S24 fails; numbers referee invalid at Pylos (true classes -0.06). P23-P24 wrap-up written. P25 drafted (U1-U3: referee validity, cross-site referee on LB, artifacts vs genres).
- 07:41Z U1/U2: both referees (numbers, cross-site) fail on true LB classes; S16-S23 withdrawn as evidence.
- 07:41Z U3 infeasible (artifact selection, building-level findspots); U4 fails (validated referee shows no split, p 0.85). U5 drafted.
- 07:47Z U5: LB gate passes (0.90/0.82, LOO 0.90/0.87); LA LOO 0.26 -> fails. U6: HT-only cribs 14%, non-HT 42%. U7 drafted (format-matched LB).
- 07:53Z U7: HT-like LB documents reproduce the LA failure (LOO 27%/16%; small n) -> format explains it. U8 drafted.
- 07:54Z U8 passes (LB HT-like lists: persons always 1, both sites); U9 fails (LA cribs 1 in 34% vs 33%; totals never 1). U10 drafted.
- 07:59Z U10: LB amount lists never give persons 1; U11 fails (reversed); U12: crude type rule invalid in LB; same-layout comparison: LB persons 26/26 vs LA cribs 10/29. U13 drafted (fractions).
- 08:05Z U13: cribs carry fractions like other entries (amounts, not heads); U14: PY amount-list persons recur-varying 42% -> R15 explained, cribs stand. U15 drafted.
- 08:11Z U15 fails (ration signs 29% both); U16 fails (cribs do not cluster, 3 vs 4.85). U17 drafted (LB control).
- 08:16Z U17: LB persons do not cluster either -> U16 uninformative. U18 drafted (fraction arithmetic).
- 08:17Z U18: whole sections balance 9/20 (p 0.0001), fraction sections 1/5 (p 0.20, too few). U19 drafted.
- 08:23Z U19: 2 of 4 fraction misses under 1; U20 drafted. Morning summary banner added at the top of the overnight notes.
- 08:28Z U20 passes on 2 cases (HT 9a, HT 13; p 0.018): 12 of 25 totals consistent. U21 drafted (LB near misses).
- 08:29Z U21 weak (KN 10 totals: 2 near misses, p 0.05; PY 0 cases). U22 drafted.
- 08:34Z U22: Pylos near misses not above chance (1 vs 1.9); pooled 3 vs 3.0. U23 drafted.
- 08:36Z U23: LA totals sum the lines above more often than LB (+0.35 vs +0.11, CI 0.004-0.47). U24 drafted (single-commodity LB).
- 08:41Z U24: LB single-commodity totals (4) excess 0.31 ~ LA 0.35, CI covers 0; U25 drafted.
- 08:41Z U25 untestable (2 unit totals). U26 drafted (layout profile of KH/ZA/PH vs HT/KN/PY).
- 08:42Z U26: ZA ~ HT (0.20); KH, PH midway HT/KN-B; none like PY. U27 drafted.
- 08:46Z U27 untestable (KH+PH: 4 cribs, no varying words). U28 drafted (Zakros count/fraction).
- 08:46Z U28 same mixed picture at Zakros (6 crib entries). P26 drafted (power: V1, V2).
- 08:53Z V1: A and B coincide at q~0.29, where LA sits -> count check cannot decide without list type. V3 drafted.
- 08:53Z V3 fails, both reversed (6 and 9 crib entries).
- 08:59Z V2: R13 referee would have power 0.95-1.0 at 765 words under LB rates; U4 null = poor split OR amount-list persons. V4 drafted.
- 09:04Z V4: with amount-list person rate the referee flips, power 0 -> U4 null explained; word-type question closed for present data. V5 drafted.
- 09:11Z V5: no difference, uninformative (null mean 0.73). V6 drafted (object type of cross-site words).
- 09:11Z V6: 11/15 cross-site words split cleanly by object type; V7 drafted. Overnight banner updated.
- 09:17Z V7 withdrawn (circular); V8 descriptive contexts; limits paragraph drafted in overnight notes; V9 drafted.
- 09:23Z V9: offering objects move 4 admin documents (back to signature); V10 drafted (clay vs stone vessels share words with tablets).
- 09:23Z V10 reversed (stone vessels share tablet words 8/56 vs clay 2/55); V11 drafted.
- 09:28Z V11: shared stone-vessel words all outside the formula; V12 drafted.
- 09:34Z V12: shared words are ordinary tablet entries (8/10, p 0.39). P26 closed; P27 drafted (W1 owner decision, W2 S4 robustness).
- 09:35Z W2: hand-key S4 AUC 0.60/0.62 -> wide key is format-defined, position results circular; W3 rerun list drafted; correction banner added.
- 09:36Z W3: hand key - R13 direction survives, U8 survives at PY, R26 weakens, S4/U5 fail -> S9, S14, U5-U7 contrasts withdrawn; banner updated.
- 09:41Z W4 part 1: R6 person/place on hand key 0.67-0.75 (wide 0.78-0.86) - survives at lower level; G-series pending.
- 09:41Z W4 part 2: G11 on hand key - genre factor +10-12 pts within archive survives; slot-only weak; PY->KN with genres 0.50 vs 0.43.
- 09:46Z W4 done: G12 hand key 0.45/0.64 (wide 0.53/0.74); G6/G8 were hand key. Banner updated. W5 drafted (redo figure from hand-key numbers).
- 09:53Z W5: figure panel (b) redrawn from the hand key, checked visually, caption updated. W6 drafted (site audit).
- 09:53Z W6: findings.json clean of overnight numbers; 5 older scripts use SERIES_GOLD (factors, combine_check, quantity, list_rules, solve); W7 drafted.
- 09:59Z W7: older calibrations on hand key - G5 holds; quantity 'one->person' 0.51->0.29; lexicon persons@0.8 381->310; list_rules bins reshape. Flagged for owner; findings untouched. W8 drafted.
- 10:05Z W8: ten overnight scripts rerun on hand key; crib conclusions (U10, U13, U14) survive; S1 weakens; others unchanged or uninformative. W9 drafted (lexicon changes for owner).
- 10:05Z W9: 108 of 916 lexicon words change kind@0.8 (77 lose person, 29 gain place); W10 drafted.
- 10:10Z W10: all 29 new hand-key places are offering-object words -> new artifact; W11 drafted (exclude offering words).
- 10:11Z W11: without offering objects no LA word is place@0.8 (was 85/114); all 86 published places are offering-object words. Flagged; W12 drafted.
- 10:17Z W12: factors lexicon feeds knowledge.json (site graph), lexicon.json (site Lexicon tab), evidence.json and ~30 downstream scripts. W13 drafted.
- 10:17Z W13: 79 weak factor 'place' rows on offering words; 10 confident places rest on anchors/lists. KU-PA-RI conflict; W14 drafted.
- 10:23Z W14: KU-PA-RI once, before VIR 50 at Petras; store/seed say place, crib default says person -> likely crib contaminant. W15 drafted.
- 10:23Z W15: only 3 of 27 crib persons have a Linear B person partner; 24 assumed. W16 drafted.
- 10:28Z W16: partner slot scores (AUC 0.67 reliability); 11 above person median, MA-TE-RE/I-JA-TE lowest. W17 drafted.
- 10:29Z W17: clean cribs behave like the rest (1: 36%, fraction 18%). W18 drafted (stands / withdrawn table).
- 10:29Z W18: hand-over table at the top of the overnight notes.
- 10:35Z G20/G24 marked moot (G14 withdrawn). S4 not supported (crib partners not concentrated by hand, p 0.16). S6b drafted.
- 10:41Z S6b: LB -ja before MUL 32%/43% vs VIR 3%/4% (p<0.0001); LA has only VIR signs (0 of 14 -JA). S7 drafted.
- 10:46Z S7 untestable (14 VIR entries, no repeats); words counted in men listed. S3b drafted.
- 10:53Z S3b not supported (roundel-only words' endings like tablet words, p 0.75). S5b drafted.
- 10:58Z S5b: LB aligned lists share words above chance (p 0.0001); LA cross-site same-commodity lists share no words. S5c drafted.
- 11:04Z S5c: HT same-commodity lists do not align (3 vs 3.0); PY yes, KN no. S5d drafted (order-free).
- 11:11Z S5d: entries recur with commodity at PY and KN (p<=0.0005), not at HT (p 0.17). S5e drafted.
- 11:16Z S5e: HT true-commodity lists still no (+0.06, p 0.24, 25 lists). S5f drafted (power via Pylos subsample).
- 11:22Z S5f: power at 25 lists ~0.695/0.58 (PY/KN) -> HT null weak evidence. S8 (G9 on hand-key offering-free lexicon) drafted.
- 11:28Z S8: lexicon 0.8+ share falls with documents (1 doc 56%, 4-9 docs 14%) -> over-confidence on hapaxes; flagged. S9b drafted.
- 11:34Z S9b untestable (hand key has 4 hapaxes; LB-only model never reaches 0.8) -> LA 0.8 calls rest on anchor-shrunk tables only. S10b drafted.
- 11:40Z S10b: 0.8+ calls right 82% (1 doc) / 91% (2+ docs) on anchors; person-heavy set. S11 drafted.
- 11:41Z S11: 95% of non-anchor 0.8+ calls are 'person' (337/353); 16 transaction. S12 drafted.
- 11:41Z S12: 16 transaction calls all two-sign (length); without length all 0.8+ calls are person and G5 gain is 2 pts -> factors lexicon nearly uninformative; flagged. S13 drafted.
- 11:47Z FIX: restored co/unit_lists.py + data/unit_lists.json (overwritten by S1 at 06:53Z); S1 moved to co/unit_lists_s1.py.
- 11:52Z S13 started: unit-list factor rate 75% -> 63% (person or title) on hand key. Overnight loop stopped: owner back.

- 10 Dec 2026 11:59Z: evidence store rebuilt on hand-key / no-length calibrations; co/factors.py usage rows dropped; 140 words at 80%+ (was 160). Old store in data/evidence_prev.json, LEGACY=1 reproduces it. Site not rebuilt (owner). New hypotheses X1-X4 (P28).

- 10 Dec 2026 12:14Z: site rebuilt from the corrected store (a9c2c79). P29 commodities vs livestock: Y1 counted/measured gate passes on Linear B (0.94/0.88, p 0.0001); Linear A livestock check fails by one fraction each on *21 and *23. Y2-Y5 queued.

- 10 Dec 2026 12:44Z: owner's day goal (brute-force alignment, recurring words only, Linear B as evidence not gate). Z5 context profiles: Linear A check passes (p 0.0009 / 0.0007 with the search inside the null); targets partly stable; Z6-Z8 queued.

- 10 Dec 2026 12:53Z: Z6 passes (no support feature), Z7 half (no cribs: check passes, person votes shrink); 36 of 98 targets stable over six runs. Z9-Z10 queued.

- 10 Dec 2026 12:54Z: Z9 subset sums: detector finds KU-RO totals (p 0.0003) and to-so (KN p 0.0075); the 6 stable 'transaction' targets 0 of 7 (weak no). Z11 queued.

- 10 Dec 2026 13:14Z: Z12 crossword: Linear B evidence positive (exact 8/60 vs 1/60, classes 59% vs 26%), Linear A check fails (KU-RO -> ko-wa, names -> UNKNOWN) with Linear B-set weights. Z13 queued.

- 10 Dec 2026 13:18Z: Z13 Linear A-tuned crossword fails (0.62 vs commonest 0.60, null p 0.089; KU-RO -> PERSON). Layout-bound features suspected; Z14 queued (layout-invariant features).

- 10 Dec 2026 13:25Z: Z14 (entry features) and Z15 (phrase features) fail: to-so ranks 28th / 23rd for KU-RO. Linear B profiles do not carry to Linear A at word level. Z16 queued: crossword with functional labels and script-free tests (arithmetic first, Z11).

- 10 Dec 2026 13:27Z: Z11 totals search: KU-RO on top (q 0.07), nothing new; only 13 words testable; Z17 queued. FIX: CLAUDE.md had been truncated by my Z12 edit at 13:1x (slice without the tail); restored from 22c5485. Lesson: after editing CLAUDE.md, check its line count did not drop.

- 10 Dec 2026 13:33Z: Z17 power: only 1 of 98 targets settleable word by word. Z18 (literature: Schoep 2002 types) passes: recurring words are type-bound (p 0.0018; Linear B series p 0.0001); 17 targets in one type. Z19-Z20 queued.

- 10 Dec 2026 13:41Z: Z19 passes (types differ in known-word kinds, p 0.007), Z20 half (type III = few commodity signs, not more 1s), Z10 does not single out KU-NI-SU (its list-mates share the grain tie). FIX: three of today's scripts used pyaegean's raw object type (Zakros tablets as stone vessels); patched; Z5b rerun queued. Z22 (recurring entry groups) queued.

- 10 Dec 2026 13:47Z: Z5b rerun with the Zakros fix: checks still pass (0.804 / 0.750); 4 of the 36 stable calls change (A-JA, NU-TI no longer religious).

- 10 Dec 2026 13:54Z: Z22 recurring groups: Knossos yes (p 0.005), Pylos no, Linear A no (groups mix totals with entries); Z23 entries-only: no power (all known members persons). TA-I-AROM warns that groups share slots, not kinds. Z24 (layer association search) queued.

- 10 Dec 2026 13:58Z: owner 08:57 local: no Linear B usage patterns; guess whole tablet readings and cross-reference them as a crossword. Plan P31 (Z25-Z28) written.

- 10 Dec 2026 14:01Z: P31 Z25 (tablet grammar; rules amended once; 4 KU-RO breaks left) and Z26 (8 literature readings clash with the tablets under the rules: DA-ME / QE-RA₂-U grain kinds and KU-NI-SU emmer vs the crib persons SA-RU, DI-DE-RU; KA-PA total; SA-RA₂ group; 4 heading readings).

- 10 Dec 2026 14:07Z: Z27 joint reading fails (4/14, p 0.18); Z29 crossword with given letters passes narrowly (5/14, p 0.03; persons propagate through lists); Z30 fill shows an artifact (entries labelled TOTAL to escape the list rule), readings not used; Z31 tightened rules queued.

- 10 Dec 2026 14:11Z: Z31 tightened rules: no improvement; same rules give 2 or 5 of 14 depending on search budget, so layout alone has no well-defined best reading. Z32 (commodity spread as content constraint) queued.

- 10 Dec 2026 14:18Z: Z32 assumption fails (crib persons are commodity-bound too); Z33 passes: recurring words are bound to commodity families (3.0 vs 3.85, p 0.0002, sides merged). Z34 (readings deliverable), Z35 (scribe or commodity?) queued.

- 10 Dec 2026 14:21Z: Z35: commodity binding holds within scribe (p 0.0013), scribes explain part. Z34: notes/readings-2026-12-10.md written (101 tablets as guessed sentences). Z36, Z37 queued.

- 10 Dec 2026 14:25Z: Z36 all literature readings cross-referenced; against KU-RO's own break rate (11.8%), clashing: grain readings of DA-ME, QE-RA₂-U, KU-NI-SU; KA-PA 'total'; 4 heading readings (weak); fitting: KU-RO, PO-TO-KU-RO, KI-RO 'owed', A-DU 'bakers' / 'assessment', MU-RU 'issued'. Z38 (fraction values by brute force) queued.

- 10 Dec 2026 14:30Z: Z38 fraction values by exhaustive search (3M sets in 2 s): fails on power; only 1/2 pinned (HT104); no value set rescues any other KU-RO section. Z39 (unmapped fraction glyphs) queued.

- 10 Dec 2026 14:32Z: Z39 nothing to test; Z40 hapaxes rarely split into recurring words (3 of 231); Z41 63 of 538 hapaxes are a recurring word + one sign (p 0.001; -JA, SI-, KA-, A-). Z42 (stem families as crossings) queued.

- 10 Dec 2026 14:36Z: owner 09:34: more crossings; use Kaphtor's Semitic dictionaries (not its conclusions). Fetched to ~/Downloads/linear-a-lexicons/kaphtor/ (licences recorded, author glosses and Linear A readings left out). Z43-Z44 pre-registered.

- 10 Dec 2026 14:37Z: Z42 stem families: variants share their stem's commodity (13/16, p 0.04) and type (10/21, p 0.06); usable as flagged extra crossings.

- 10 Dec 2026 14:40Z: owner 09:38: Navarre-AI/linear-a ingested (outside the repo; loader co/navarre.py; alignment data/navarre_alignment.json). Z46-Z47 queued.

- 10 Dec 2026 14:41Z: Z46 SigLA sign map (95/96); real reading/division differences on target documents listed (HT95a/b, HT9a, HT97a, ZA4a, ZA15a, HT122a); Navarre-only documents add 11 word uses after de-duplication.

- 10 Dec 2026 14:44Z: Navarre-only records pulled in as an opt-in overlay (data/navarre_additions.json, co/corpus_plus.py): 73 records, 38 with words; recurring 154 -> 156.

- 10 Dec 2026 14:45Z: SolariResearch/linear-a-project ingested as a reading copy (no licence; outside the repo); corpus adds nothing; Hurrian list kept as rival-language control (Z48). Z49 (*301 as goods sign) queued.

- 10 Dec 2026 14:48Z: Z47 branch points: 42/98 targets have a use under a disputed reading/division; the HT95 grain group branches on both faces, but the Z26 grain clash also holds on unbranched HT86a/b.

- 10 Dec 2026 14:50Z: Z43 Semitic dictionaries as crossword candidates: at chance (mean 8.95 vs shuffled 8.94; 3+ consonants p 0.70); KU-RO keeps kl / kalû 'all'. Z44 not run; Z48 Hurrian list too small.

- 10 Dec 2026 14:58Z: owner 09:55 (loans via trade). Domain fix: SA-MI-DA-E 'fine flour' no longer survives (wine tablets); MI-NU-TE 'portion/measure' does. Z50 no trade-field enrichment; Z51 method finds cumin / ku-pa-ro loans in Linear B but misses sesame and gold (ḫ -> k); Z52 commodity-specific matches at chance (4 of 5 are grain words in the HT86/95 group). Z53 (three-legged loan argument), Z54 (grain-variant words) queued.

- 10 Dec 2026 15:00Z: Z54 grain-variant words inconclusive (DA-ME takes two grain variants: recipient-like); Z49 *301 on tablets too rare to test.

- 10 Dec 2026 15:07Z: Z53(c) ḫ -> K: Linear B loans 4/5 found, Linear A matches still at chance. Readings worksheet refreshed (variants, disputed readings, leaps of faith).

- 10 Dec 2026 15:13Z: owner 10:08: download what you can. Got Soriga 2017 (Mari, Crete, textiles and purple) and van der Poel 2019 (Leiden BA, Semitic/Pre-Greek doublets); Sørensen and Alberti not reachable. Z53(a) first look: channel goods are textiles/prestige items, not grain measures. Z55 (Minoan as go-between) queued.

- 10 Dec 2026 15:14Z: Z55 no Pre-Greek conduit signal (1 of 14 vs 1.5 shuffled). Z48b Anatolian rival (701 entries): same small excess over chance as Semitic (x1.11 vs x1.08); no language stands out.

- 10 Dec 2026 15:21Z: Z56: recurring words bound to scribes (p 0.0003) but not to findspot rooms (p 0.79). Z57 queued. Also drafted the owner's Medium article 'Linear A needs more data, and physical AI can find it' as a Claude Doc (owner 10:18).

- 10 Dec 2026 15:3xZ: Z57: adding a same-scribe rule to the joint fill recovers 6 of 14 strict knowns by leave-one-out (null mean 1.96, p 0.0099), one more than Z29. Seal crossings (Z58) and stacked scribe+seal (Z59) queued. Medium draft revised per owner 10:27: physical record and access as the limit, INSCRIBE (Bologna) cited, robots toned down.

- 10 Dec 2026 15:4xZ: Z60 (owner link to INSCRIBE viewer): 72 Linear A objects modelled; they carry 7% of the unknown recurring words' uses and 5 of 32 disputed documents. Haghia Triada holds most disputed documents and has 3 models. Shortlist of disputed documents without a model recorded. Z61 queued. Article updated with the INSCRIBE viewer and these counts.

- 10 Dec 2026 15:4xZ: Z58: seals give no power (HT seals sit on nodules/roundels), but 21 of 98 targets never occur on a tablet and 19 on only one; DA-KA, I-RA2, SI-KA are one sealing batch under seal 11. Z62 (single-sign nodule marks as abbreviations) fails, p 0.55. Z63 queued: rerun the fill on the 58 targets with 2+ tablets.

- 10 Dec 2026 15:4xZ: Z63 fails: the fill gives 45 of 58 board words a stable role, but shuffled text gives 40 on average (p 0.19). Stable roles reflect the search, not the tablets. Only the aggregate leave-one-out carries signal. Z64 (per-word targeted permutation) queued.

- 10 Dec 2026 15:4xZ: Z64 fails: no single board word has tablet evidence for its role after BH (nominal: PU-VIN as TOTAL, KA-PA as TRANSACTION; chance level). Z59 moot. Z65 (pool by stem family) and Z66 (power check with KU-RO planted) queued.

- 10 Dec 2026 15:4xZ: Z66: the Z64 margin test had no power (planted KU-RO p 0.81); a role-identity test does (planted KU-RO p 0.005). Z67 with it: no single word passes BH, but 6 of 40 at p < 0.05 vs 2 expected (P 0.014); five are GOODS (PU-RA2, I-QA-*118, QA-NU-MA, PI-SA, PA-SE). Z68 held-out check queued.

- 10 Dec 2026 15:5xZ: owner asked for hypotheses from the added repos. Pre-registered Z69 (GORILA sign variants as handwriting crossings), Z70 (GORILA/lineara disagreement as noise), Z71 (Semitic branch-specific reflexes), Z72 (Bronze Age vs later lexica: the trade-route test for MI-NU-TE / SA-MI-DA-E).

- 10 Dec 2026 15:5xZ: Z68 untestable (the GOODS words have 2 tablet uses each, almost all at HT). Z72 fails: Bronze Age Semitic lexica match no better than later ones (x1.22 vs x1.24 over random; neither passes the shuffled-sign null). The trade-route argument for MI-NU-TE and SA-MI-DA-E gets no support from timing.

- 10 Dec 2026 15:5xZ: Z69 untestable (GORILA tableau gives one exemplar per variant). Z70 fails: keeping only tablets where GORILA and lineara agree exactly gives 3 of 14, random drops of the same size 4.3 on average. Z73 queued: recovery against tablet count, to put a number on 'more data'.

- 10 Dec 2026 16:0xZ: owner 10:57: build a fabric of cultural lore. notes/lore-fabric.md + data/lore_fabric.json (19 travelling culture words). Z74, Z75, Z77 fail; Z78 (stem + 1 partners) passes against random Semitic words (p 0.010) but Z79 shows most of that is consonant make-up (p 0.08 against shuffled consonants). Candidate pairs carried forward as leads: KU-MI-NA-QE cumin, MI-NU-TE measure/mina, KA-DI jar (on wine tablets), A-KA-RU/QE-RA2-U kor (on grain tablets). Article: fraction-sign paragraph rewritten to explain the test (owner 11:00).

- 10 Dec 2026 16:0xZ: Z73: recovery above null rises with tablet count but shallowly (rho 0.77, criterion 0.9 not met); order of magnitude ~24,000 tablets for 10 of 14. Correction: Z57's 6 of 14 was one search seed; 20 seeds give mean 4.85 (range 2-6). The pass against the null holds; the gain over Z29 does not.

- 10 Dec 2026 16:1xZ: Z80 fails: the lore readings as a prior lower leave-one-out recovery slightly (4.15 vs 4.85, 20 seeds). Article (owner 11:11): added 'What the machine rediscovered in a day' (KU-RO, the half, tablet types, scribes, known loans; 80+ hypotheses in a day) and 'What I think I found' (tablet grammar, joint fill above chance, words keep company, word families, leaps of faith and the lore web).

- 10 Dec 2026 16:1xZ: Z81 (Mari Kaptara and Egyptian Keftiu goods as weights) fails, p 0.11; Crete's exports are almost absent from the tablets (TELA on 1 document). Z82 (staple vs prestige lore) fails in the predicted direction (p 0.10-0.15). Z83 queued: one combined lore score per pair.

- 10 Dec 2026 16:2xZ: Z83: combined lore score separates context fits top vs bottom third by 28 points, p 0.08; not a pass. Next for the fabric: more lore entries fixed in advance (list v2).

- 10 Dec 2026 16:2xZ: Z84: lore list v2 (10 new entries fixed in advance) does not replicate the v1 excess (p 0.42); combined v1 + v2 score p 0.06. The fabric ranks leads but confirms none on today's corpus.

- 10 Dec 2026 16:2xZ: Z65 (families pooled) fails with one family: KU-PA reads GOODS (q 0.065). Exploratory Z85: KU-PA's family sits on CYP documents 3 of 7 (p 0.01), matching Mycenaean ku-pa-ro (cyperus), written with CYP. Strongest lead of the lore fabric; found by looking, so Z86 pre-registers a replication.

- 10 Dec 2026 16:2xZ (recorded 18:4xZ; Mac offline 16:30-18:48Z): Z86(b): the KU-PA₃ words never sit on CYP documents (0 of 11), so nothing in the corpus replicates the KU-PA/CYP lead; it waits for new documents.

- 10 Dec 2026 18:4xZ: Mac back after 16:30-18:48Z offline; Z86(b) recorded. Z71: branch-specific Semitic reflexes: Akkadian p 0.0065 vs shuffled, the other branches 0.016-0.12; nominal pass only (about 0.065 after correction, no Akkadian-only target, excess from one-consonant reflexes). Z87 queued: drop one-consonant matches in all dictionary tests.

- 10 Dec 2026 18:5xZ: Z87 (2+ consonants only): Akkadian-branch reflexes p 0.0045 vs shuffled (0.010 vs random), Anatolian 0.002 vs shuffled (0.12 vs random); actual Akkadian words at chance. Mixed; no language confirmed. Z88 (split-half replication) queued.

- 10 Dec 2026 18:5xZ: Z88: the excess over shuffled spellings replicates in split halves for both Akkadian reflexes (15/20) and Anatolian (18/20), so it reflects Linear A phonotactics, not a language. Z89 queued: Semitic against Anatolian head to head.

- 10 Dec 2026 18:5xZ: Z89: Akkadian reflexes vs Anatolian head to head, equal lexicon sizes: Semitic leads by 1.36 vs 1.02 expected from phonotactics (p 0.066). Not a pass. Z90 queued: same on the 58-word board with the commodity filter.

- 10 Dec 2026 19:0xZ: Z90: Semitic vs Anatolian on the 58-word board: same lean (p 0.086), not larger. Hint only.

- 10 Dec 2026 19:0xZ: Z61: forcing SigLA's alternative readings shows which disputed tablets matter most: HT62+73 (moves ~10 of 58 roles vs 3 noise), HT95b (7), HT39 and HT9a (5). None has an INSCRIBE model. Z91 queued for a proper noise floor.

- 10 Dec 2026 19:0xZ: Z91: with a proper noise floor (95th percentile 6 role changes), two disputed readings matter: HT62+73 (SA-RA vs SA-RO-QE, 10) and HT95b (DA-ME vs DA-ZA, 7). These are the first objects to examine.

- 10 Dec 2026 19:1xZ: Z93 worksheet for the owner (HT62+73 and HT95b in both readings). Z94 exploratory: among words on CYP documents, KU-PA has the highest share (2 of 4) apart from SI-CYP; KA-KU-PA also on a CYP document.

- 10 Dec 2026 19:1xZ: KU-PA lead strengthened by layout: KU-PA family words stand next to CYP on KH5, KH29 and two HT roundels (KA-KU-PA CYP). Z95 adjacency test queued.

- 10 Dec 2026 19:1xZ: Z95: the KU-PA family is the word right before CYP 4 times in 88 (chance 0.39); p 0.005 after fixing a tokenisation bug found after the first run (0.05 before). Best single-word lead: KU-PA ~ the CYP commodity (Mycenaean ku-pa-ro).

- 10 Dec 2026 19:2xZ: Z96 (word before each commodity sign) passes only through repeated lines in single documents; Z97 at document level: no pair passes (best: RE-ZA family before figs on three sites, p 0.015; KA-PA before VIR; DA-ME and KU-NI-SU before grain). Z98 queued: do lore and layout agree beyond chance?

- 10 Dec 2026 19:2xZ: Z98: the lore list fixed before today and the layout's leading word-sign pairs do not meet (0 of 7). The KU-PA/CYP meeting came from lore added after looking.

- 10 Dec 2026 19:2xZ: Z92: on form alone, at equal lexicon size, Semitic (Akkadian reflexes), Anatolian, Elamite, Hurrian and Etruscan all match Linear A's recurring words at chance (excess 0.00 +/- 0.06). No family stands out.

- 10 Dec 2026 19:3xZ: Z99: day summary written (notes/summary-2026-12-10.md): 101 hypotheses, 84 run; headlines for the article.

- 10 Dec 2026 19:3xZ: Z100: unknown words ending in -JA stand in heading slots 65% of the time vs 37% for other words (p 0.0101, a hair above the pre-set 0.01). Z101 queued: all endings with BH.

- 10 Dec 2026 19:4xZ: Z101: across 20 endings none passes BH; -JA and -SI lean to headings, -I never heads a list (0 of 14), all at q 0.095. Z102 queued: endings as one system.

- 10 Dec 2026 19:4xZ: Z102 PASS: taken together, word endings predict whether a word heads a list or is an entry (p 0.008; 0.005 without knowns). Grammar from layout alone. Z103 queued: endings as a crossing in the fill.

- 10 Dec 2026 19:4xZ: Z103: the ending prior lowers the fill's recovery of knowns (4.05 vs 4.85, 20 seeds), as the lore prior did (Z80). Z104 queued: is that a scorer calibration problem?

- 10 Dec 2026 19:4xZ: Z104: the priors do not move any known's unary role; the ending prior's drop is real (Mann-Whitney p 0.02), the lore prior's borderline (p 0.06); the harm comes through crossings, by pushing unknown neighbours into roles that break the knowns' tablets.

- 10 Dec 2026 19:5xZ: Z105: the ending-slot pattern learned at Haghia Triada does not predict slots at other sites (p 0.57). Z102 holds for HT-dominated data only. Z106 queued: split HT by scribe.

- 10 Dec 2026 19:5xZ: Z106: within Haghia Triada the ending pattern transfers only weakly between halves of the scribes (median p 0.14; 6 of 20 splits p < 0.05). The ending signal looks like local/scribal convention. Z107 queued: endings vs tablet type.

- 10 Dec 2026 20:0xZ: Z107: endings also track Schoep tablet type (p 0.0085) but less strongly than slot (ratio 1.37 vs 1.88). Z108 queued: slot within each tablet type.

- 10 Dec 2026 20:0xZ: Z108: within each tablet type, endings do not predict slot (p 0.80). The Z102 ending-slot link is mostly document-type composition, not grammar. Summary headline corrected.

- 10 Dec 2026 20:0xZ: Z109: word-commodity binding weakens to a trend within tablet type (p 0.074). Z110: word-scribe binding holds within tablet type (p 0.0002). Scribes are the most robust crossing.

- 10 Dec 2026 20:1xZ: Z111: words' tablet-type binding within scribe p 0.011 (just misses 0.01). Owner 15:14: lore v4 (material culture) planned; Z112 (vessel signs) and Z113 (room contents) pre-registered; findspots exist for 200 of 437 tablets in 7 places.

- 10 Dec 2026 20:1xZ: Z112 (lore v4): liquid vessel signs share documents with VIN/OLE more than tripods/basket (p 0.007), but on three documents only; vessel lists are mostly inventories of the vessels themselves.

- 10 Dec 2026 20:2xZ: Z113 untestable: the local papers give room contents pointing to a commodity for only 1 of 7 tablet findspots (HT 24, wool, found with loomweights). Needs excavation room inventories (HT Villa and Casa, Zakros, Khania) and findspots for the 237 tablets without one.

- 10 Dec 2026 20:3xZ: Y3 fails: livestock documents are not found away from Haghia Triada more than goods documents (54% vs 52%). Z114 pre-registered: libation-formula words on sanctuary objects (known-answer check for lore v4 stream 4).

- 10 Dec 2026 20:3xZ: Z114 PASS (known answer): libation-formula words sit on 40% of inscribed objects from sanctuary sites vs 8% elsewhere (p 3e-06). Find context works where it exists. Z115 queued: other sanctuary words.

- 10 Dec 2026 20:3xZ: Z115: beyond the formula, inscribed objects repeat only 9 words; none ties to sanctuaries (best I-DA-MA-TE on the two Arkhalkhori axes, p 0.05).

- 10 Dec 2026 20:3xZ: Z8 untestable (roundels lack findspots); Z116 fails (roundel goods match local tablets at chance, p 0.14); Y5 closed (its Linear B part dropped per owner). Summary headlines updated with Z109-Z116.

- 10 Dec 2026 20:5xZ: Mac offline 20:44-20:55Z (no loss). Z117 skipped: the Met Open Access API and Wikidata are unreachable from the shell and WebFetch. Y4 closed (depends on Linear B usage).

- 10 Dec 2026 20:5xZ: Z117 via the browser (owner 15:58): 91 of 809 Met records before the API served bot-protection pages (stopped); 71 Minoan objects, mostly cups, bronze tools and gold jewellery. Museum holdings do not reach the tablets' staples; stream 3 needs excavation production evidence.

- 10 Dec 2026 21:0xZ: Z118: stem + 1 variants share a scribe with their stem no more or less than chance (3 of 17, p 0.40); variants often come from other scribes and sites.

- 10 Dec 2026 21:0xZ: owner 16:02: build the lore from the full descriptive text. Lore v5 step 1: mention index over 235 local text files; 1,067 of 1,721 documents are described somewhere. Z119 pre-registered (descriptive context as a crossing, independent terms only).

- 10 Dec 2026 21:0xZ: Z119 fails (p 0.99): term counts in windows around sigla reflect the papers' topics (sealings dominate), not find contexts. Next lore step L5-2: sentence-level fact cards with find verbs, hand-checked before testing.

- 10 Dec 2026 21:0xZ: L5-2: automatic fact cards from the local texts: 71 cards, precision about 0.53 on a hand check of 30. Next: hand-curated cards from peer-reviewed editions, with a source-quality tag (no preprints in tests).

- 10 Dec 2026 21:1xZ: owner 16:09: drill into HT 24 (wool, loomweights). notes/lore/HT24-wool.md written: find context, wool ligatures (MA+RU, MA+RU+ME), weighed side b (*118), wool documents elsewhere. The claude command line is not enabled on the Mac shell; descriptive text written here instead. Z120 pre-registered: wool as a commodity.

- 10 Dec 2026 21:1xZ: Z120: wool too rare to test (4 occurrences). L5-3: source classes for the 235 local files (101 peer-reviewed, 58 preprint/self); 17 curated cards. Caveat: Younger writes *303 where our corpus has CYP on the KU-PA documents; the KU-PA/CYP lead depends on *303 = CYP.

- 10 Dec 2026 21:1xZ: KU-PA lead downgraded: the corpus's 'CYP' on those documents is A303, unidentified in Navarre's sign table and in Younger; the ku-pa-ro link has no support. What remains: KU-PA family beside A303 (layout).

- 10 Dec 2026 21:2xZ: sign-name check: GRA, VIN, OLE, OLIV, NI, livestock supported by the editions; CYP (A303) and *301/*304/*305/*308/*188 unnamed. Lore fits through CYP (KU-PA, cumin, sesame, saffron) are fits to an unnamed sign. Cloth (TELA = WA) may be undercounted.

- 10 Dec 2026 21:2xZ: owner 16:22: religious artifacts and shapes. Z121: libation tables carry formula words 45% vs 14% on other inscribed objects (p 0.002), but shape and place are not separated (p 0.09). Z122 queued: which formula parts sit on which object types.

- 10 Dec 2026 21:2xZ: Z122: object types do not differ in how much of the offering formula they carry (p 0.71). Z123 queued: ritual words on tablets with oil or wine.

- 10 Dec 2026 21:2xZ: Z123: the offering-formula words never occur on the 437 administrative tablets; only I-DA (Mount Ida) appears twice at Zakros. Religious and accounting texts share no vocabulary.

- 10 Dec 2026 21:2xZ: owner 16:26: depicted genders and animals may be named in the formula. Z124 (votive figures by sanctuary vs formula variants) and Z125 (seal motifs beside words on roundels) pre-registered.

- 10 Dec 2026 21:2xZ: owner 16:27: celestial symbols as priors for the religious texts. Z126 (religious crossword, held-out place names) and Z127 (deity-name lexicon with gender and celestial domain) pre-registered.

- 10 Dec 2026 21:3xZ: Z124: votive repertoires are much the same at all peak sanctuaries (web sources: Lupack 2012, Zeimbekis thesis, Penn Museum on Syme), so no gender test; but the formula's variant spellings all come from Palaikastro (east Crete): a regional tradition. Z128 queued: east Cretan spellings beyond the formula.

- 10 Dec 2026 21:3xZ: Z128: no east Cretan spelling tradition beyond the formula (p 0.84).

- 10 Dec 2026 21:3xZ: Z125: on 16 HT roundels, figurative seals (animals, men, a woman) go with goods signs, the talismanic 'fly' seal with names or places (p 0.006); but the fly roundels all share one seal, so this is one office's practice. Data in data/seal_motifs.json.

- 10 Dec 2026 21:3xZ: Z127: formula words do not resemble the neighbouring pantheons' deity names (1 match, SI-RU-TE ~ Šaḥar 'dawn', vs 1.2 by chance; p 0.81). List fixed first in data/lore_deities.json.

- 10 Dec 2026 21:4xZ: Z126: the religious crossword as set up recovers no held-out place, but all four known places in the formula stand right after A-TA-I-*301-WA-JA (p 0.0005, post hoc): a place slot. Its other 8 occupants are candidate place names. Z129 queued to test that on held-out evidence.

- 10 Dec 2026 21:4xZ: Z129: the place-slot words never occur on tablets (untestable), but 5 of 8 are from Syme with a different word on each table: the slot after A-TA-I-*301-WA-JA names the origin (home place or dedicant), not the sanctuary.

- 10 Dec 2026 21:5xZ: Z130: the offering formula's five anchors are always written in the same order (43 of 43 pairs, p 0.0001). Summary headlines updated with the evening's religious findings.

- 10 Dec 2026 21:5xZ: Z131 worksheet (notes/lore/formula-crossword.md): with the evening's priors, slot 3 (U-NA-KA-NA-SI) is forced to 'offering' by the oil sign fused to it at Syme; slot 1 (A-TA-I-*301-WA-JA) is act or deity; slots 2, 4, 5 open.

- 10 Dec 2026 22:07Z: Z132: goods signs fused into words on inscribed objects. Only Syme table SYZa2 has fused words in the formula slots (offering and origin); without it, 0 of 3 (p 1.0). Fails as pre-registered; the slot 3 = offering constraint in the crossword rests on that single table.

- 10 Dec 2026 22:13Z: Z133: JA-/A- alternation. Only 3 pairs in the corpus, no more than chance (p 0.16). All 6 pair members occur only on inscribed objects, but that rests on SA-SA-RA(-ME); without it the one remaining pair (JA-WA-PI/A-WA-PI on a Knossos object and a Petras vessel) gives p 0.065. The prefix is a feature of the religious register at most, not shown to be grammar.

- 10 Dec 2026 22:19Z: Z134: no recorded celestial imagery on any inscribed Linear A object, so the celestial prior cannot be tested yet. The only celestial mentions near object ids in the local texts are interpretive claims (preprints, one thesis). Rosettes appear on roundel seal impressions (Hallager), which never carry the formula.

- 10 Dec 2026 22:21Z: Z76 (open since 16:0xZ) run: dictionary matches restricted to lore domains (spice, cloth, grain, wine, vessel, measure, metal) do worse than shuffled-sign words (Semitic p 0.82, Anatolian p 0.96). Lore weighting does not rescue the dictionary step.

- 10 Dec 2026 22:22Z: X3 (open since the corrected store) run: the six two-sign words that lost 'transaction' never stand where KU-RO stands (0 of 12 uses; p 1.0), as pre-registered. KU-RO itself meets the position rule in 17 of 37 uses, KI-RO in only 2 of 16.

- 10 Dec 2026 22:25Z: Y2 run: in Linear B, livestock dominate the sealed nodules at Thebes (0.98 vs 0.01 on tablets, the known Wu animal sealings), but not at Knossos. In Linear A, roundels and nodules lean to livestock too (p 0.029 with Y3's sign list, 11 documents), but the pre-registered sign rule missed the numbered livestock signs, so the correction came after a look. A lead, not a finding. Lesson: check that a sign rule matches each corpus's encoding before pre-registering it.

- 10 Dec 2026 22:28Z: Lore batch 3: nine curated cards on the wool documents (HT 12, PH 3, KH 43, KH 44, and where the wool ligatures occur). An older BSA article puts 'presumably HT 12' with the 45 noduli that Younger and Schoep put with HT 24; both are wool tablets. Z37 still waits on owner corrections (none in notes/readings-2026-12-10.md).

- 10 Dec 2026 22:34Z: Z135/Z135b: tablets from the same room or deposit do not share more words than tablets from other rooms of the same site (Haghia Triada p 0.094; Khania and Zakros p 0.26 on 29 documents). Lore batch 4: five cards on the Khania and Zakros deposits. The owner proposed a meaning tree with a random-walk draw (22:32Z); it is not built yet and awaits his go-ahead.

- 10 Dec 2026 22:40Z: Meaning-tree specification written to notes/meaning-tree.md (owner's idea, 22:32Z). Key design point from M4/M6: a tree alone would repeat the flat annealing's failure (disconnected constraint graph), so documents get their own nodes in the walk to link the unknown words. Not built; it waits for the owner's go-ahead and then the Linear B gate (Z136).

- 10 Dec 2026 22:45Z: Day summary updated with the evening's results (notes/summary-2026-12-10.md, evening section).

- 10 Dec 2026 22:55Z: JA-WA-PI / A-WA-PI looked up (no test): A-WA-PI is on a silver pin from a Knossos tomb (with crocus blossoms) and JA-WA-PI on a storage jar in the Petras magazines. The pair crosses from personal and religious objects into storage, unlike the formula words. Day schedule ends.

- 10 Dec 2026 23:43Z: Z136 / Z136b, the owner's meaning tree, built (analysis/co/meaning_tree.py) and gated on Linear B. It does not beat scoring each word on its neighbours (depth 1.41 vs 1.40, p 0.39) and its claims are right 65% of the time, under the 75% bar. All methods sit just above the trivial claim 'administrative > party' (1.31). Two lessons: cooled restarts are not uncertainty (fixed in Z136b by sampling), and the per-occurrence likelihood is overconfident. Linear A not run.

- 10 Dec 2026 23:43Z: Z137: the scribe predicts a tablet's goods family better than its words do, in Linear B (0.87 with both vs 0.67 words only) and in Linear A (0.48 vs 0.34, p 0.006, 82 tablets). In Linear A the words alone point to the wrong goods more often than the bare prior does. The scribe, not the vocabulary, carries the goods in Linear A.

- 10 Dec 2026 23:44Z: Z138: stems shared between inscribed objects and tablets after stripping A-, I-, JA-: 2, fewer than chance (4.6; p 0.97). The registers stay separate even at the stem level.

- 10 Dec 2026 23:46Z: Z140 (owner's reading of A-KI-RO as axe, cow, cross): the 'cow' sign KI is not more frequent inside words on livestock tablets (4 of 36 tokens vs 31 of 325; p 0.47); the axe test has no metal tablets. Low power: only 36 word tokens on livestock tablets.

- 11 Dec 2026 03:27Z: Z136c, the owner's tree drawn all at once (his choices: object category decides register; families commodities / food / livestock; all-at-once sampler): the joint weights collapse onto one draw in 20,000 (effective sample size 1), so it fails; the per-word version equals the other methods. Owner then redirected: a hypothesis generator, possibly on the website.

- 11 Dec 2026 03:32Z: Site: hypothesis generator on every text page (owner's request): button, annealing animation, randomness dial, a reading per word with the share of runs that land on the same kind, and a log of all hypotheses generated. Data: data/generator.json (analysis/generator_build.py).

- 11 Dec 2026 03:44Z: Site: the word list (lexicon) sorts by any column (click a header; click again to reverse; the 'Sort' menu still works and clears the column sort). The 'Word patterns' tables below it sort the same way. Checked in a headless browser.

- 11 Dec 2026 04:10Z: Generator revised: one row (Linear A over short readings), plain English from a rule-based expert system, an English rating with its rules, and 'Maximise the rating' (re-annealing with the rating added).

- 11 Dec 2026 04:13Z: Generator: the vague 'formula word' reading for offering-formula words found on tablets is replaced by three concrete candidates: deity ('the deity Jasa'), offering ('jasa (an offering)') and sacred title ('the sacred Jasa'). Deities and titles count as recipients and offerings as goods in the English rating. A heading with no entries no longer ends in a dangling colon.

- 11 Dec 2026 04:18Z: Generator English fixed after the owner's HT 31 example: words built on a vessel sign (*410-VS, *415-VS-SU-PU) read as named vessels ('10 supu vessels (*415)'), words built on another numbered goods sign (*815-QA-PA3) as named goods; goods read 'amount item', people 'name amount'; whole numbers on one line are added (30 10 was printed as 3010) and amounts no longer run across lines, except an amount written on the line right after its word; a word without an amount inside a list becomes a sub-heading ('Kidema*323na: 400 *815; ...'); KI-RO as a sub-heading reads 'owed:'.

- 11 Dec 2026 04:28Z: Z142/Z142b: the generator's stability means something on Linear B. Built like Linear A (priors trained on 42 words in Linear A's mix, settled words fixed, the site's code unchanged), a word whose kind comes up in 50%+ of runs is right 78-84% of the time vs 49-60% below 50% (replicated over 10 new training draws, p 0.0001). The pre-registered 0.8 bar was almost never reached (3 tablets), so the useful threshold, 0.5, was found after the first look and then replicated. On Linear A, 84 of 514 tablets have mean stability 0.5 or more.

- 11 Dec 2026 04:35Z: Generator English: vessel signs get English names from Younger 2024's sign list (*402 cup, *410 tripod cauldron, *415 jar, *416 pithos, ...); syllables written on a vessel sign read as its name ('10 supu jars'). Our corpus's *815 on HT 31 is Younger's *402VAS (straight-sided, handleless cup): HT 31 now reads '... 400 cups; 300 supa3ra cups; 3000 pataqe cups'.

- 11 Dec 2026 04:37Z: Z143 (owner's idea: 100 hypotheses per tablet, then maximise the joint probability of each word's meaning across all tablets): on Linear B it does not beat the per-tablet readings or the word's prior alone (word accuracy: prior 0.591, per-tablet 0.576, consensus 0.567, iterated 0.565). The joint step redistributes what the priors already say; more information per word is what is missing.

- 11 Dec 2026 04:49Z: Site: new Evidence page 'Hypothesis generator' (#/evidence/generator) explaining the prior tree (with a diagram), the joint score and annealing, the English rules, the rating, and the Linear B tests (Z142b: kind share 0.5 or more right 78-84%); each text page's generator links to it and now states that calibration. Home page: a new title and intro describing the whole site, with four cards (Places, Texts, Words, Evidence); the map instructions moved under them.

- 11 Dec 2026 05:01Z: Z144, the corpus-wide joint reading learned on Linear A alone (owner's go-ahead; Linear B not used): mean-field EM over all word types with list-mate coupling recovers 55% of the 42 labelled Linear A words left out one at a time, against 48% for the position prior (p 0.31) and 74% for the existing usage model. The exact corpus optimum (CP-SAT, proven optimal) equals the per-word argmax, because the graph is nearly disconnected. Fails as pre-registered. Linear B, reported only: 50% vs 41% majority.

- 11 Dec 2026 05:08Z: Z145 (owner: drop the one-off words, optimise the recurring ones): on the 154 words that recur, the corpus model gets 59% of the 22 labelled ones vs 36% for the baselines (p 0.15) and 77% for the usage model. Fails on power, as predicted. Dropping the one-off words removed Z144's drift (religious 356 -> 6). The joint optimum still equals the per-word best (only 92 links among 154 words). Reading list of all 154 recurring words: data/z145_recurring_readings.json.

- 11 Dec 2026 05:12Z: Z146: arithmetic on the 21 recurring words read as transactions finds nothing (best q 0.82); KU-RO is recovered as a total (9 of 32 uses, p 0.0001), but PO-TO-KU-RO (2 uses, sums of subtotals) defeats the contiguous-sum detector, so the pre-registered control rule failed. The target words have too few numbered uses for arithmetic to decide them.

- 11 Dec 2026 05:25Z: Z147 designed and pre-registered (owner: lore as the scoring model; a probabilistic language model with global optimisation, updatable by new finds). data/lore_statements.json holds the first 19 statements (13 secure, 3 contested switches incl. human sacrifice, 3 geography/modelling assumptions), each with source, verification flag, observable and effect.

- 11 Dec 2026 05:32Z: Lore extended to 28 statements (20 secure): votive axes, inscribed pithoi in magazines, where libation tables were found (sanctuaries and houses), inscribed jewellery from tombs, ladles, sealed documents outnumbering tablets, KO Za 1, a distance-based place prior. The owner's Zenodo link (Schuemann 2026, IO Za 2) is already in the local papers with four companion preprints; under the no-preprint rule they are listed as excluded, not used. The KO Za 1 lore card relied on one of them and said 'votive deposit'; corrected to Younger's 'chance find'.

- 11 Dec 2026 05:37Z: Big picture set by the owner: a method paper (probabilistic model + global optimisation + lore and geography priors), tested on held-out lore. Site-level lore compiled (105 statements from site_context/site_life/sites, unverified) and the iconography themes of 40 Heraklion objects.

- 11 Dec 2026 05:45Z: Q3 part 1: lore L24 (Anetaki ivory 'sceptre' KN Zg 57-58 in a Knossos town cult building, Kanta et al. 2024) and L25 (PK Za 28, Petsophas libation table, Del Freo et al. 2022). KN Zg 58 and PK Za 28 are in our corpus; KN Zg 57 is not (a test case for the update step).

- 11 Dec 2026 05:52Z: Q3 part 2: lore L26-L29 from Perna 2014 (KE-RA-ME-JA): Linear A's span and spread, survival by fire and discard after a cycle (a snapshot corpus), pictorial seals without words, Hieroglyphic alongside Linear A in the Protopalatial period. Curated lore: 34 statements.

- 06:00Z 11 Dec: Q3 part 3. Schoep 2002 (via Nikoloudis, Minos 37-38) gives L30 (tablets = staples, sealed documents = other goods), L31 (TE vs SA-RA2), L32 (KI-RO deficit, PO-TO-KU-RO), L33 (wine+figs apart from barley), L34 (word+integer lists = people, interpretive), L35 (new contested switch: quantity_direction). L14 source updated with both sides. Hallager working paper excluded (P02). 41 statements.
- 06:07Z 11 Dec: Q3 part 4. Del Freo 2024 Rapport 2016-2021: L36 (KH roundel sign follows the seal: KH 13 on 21 roundels, AB 61 on 12), L37 (Linear A on ritual objects in cult buildings: KN Zg 57-58, THE Zg 16), L38 (Zominthos marks are masons' marks). Caveats: L18 Knossos wine pithos may be Linear B (LM IIIA); L26 possible LM IIIA1 painted cup at Khania. 44 statements. Left: Salgarella CUP Element.
- 06:13Z 11 Dec: Q3 part 5. Salgarella 2025 (Cambridge Element) section 6: L39 (tablet entry structure; A-DU assessment), L40 (roundels, noduli as receipts), L41 (hanging nodules label goods moving to and from outside), L42 (register by material: 90% clay administrative), L43 (inscribed stone vessels: a small elite of dedicants), L44 (grain signs: keep 'grain' generic), L45 (ingots, weight, graffiti). 51 statements. Left: Salgarella sections 7-9.
- 06:21Z 11 Dec: Q3 done. Salgarella 2025 sections 7-9: L46 (HT 28 balance ledger), L47 (fixed goods order on HT mixed tablets), L48 (grain-tablet entries = places; LB-based), L49 (more transaction words: DA-I, KU-RA, KA-I-RO, KI-RA, A-DU, KI-RI-TA2), L50 (libation-formula slots, Davis 2013), L51 (A-SA-SA-RA-ME across scripts), L52 (shared place names; LB-based), L53 (affixes -TE/-TI, I-, -JA), L54 (Minoan words in Greek: wool, fig, KI-KI-NA), L55 (isolate, agglutinative), L56 (only accounts and cult survive), L57 (no signatures). 63 statements; 2 tagged basis=linear_b_comparison. Next: Q4.
- 06:28Z 11 Dec: Q4 done. Switches verified by web search against peer-reviewed sources: L11 (Marinatos 1986; HT sarcophagus is c. 1400 BC, late), L12 (Wall, Musgrave & Warren 1986 BSA 81: 79 of >=199 bones cut-marked; Anemospilia disputed by Marinatos 1993 and Jusseret et al. 2013), L13 (Eller 2012 JMA: single goddess is Evans's construct), L14 (Christakis 2011 AJA: mobilisation for elites, not redistribution; two axes). L53 tagged basis=linear_b_comparison. Next: Q5 data assembly.
- 06:35Z 11 Dec: Q5 part 1. T1 hold-out units fixed before any model code (data/z147_bindings.json; CLAUDE.md Z147 addendum): 9 secure units (cult objects, sealed documents, tablet entries, KI-RO/KU-RO, sacred mountains, offering word, I-DA-MA-TE, fused goods signs, wool words) and 2 interpretive (other transaction words, KI-KI-NA). Overlapping statements held out together. Concepts total, assessment, balance added.
- 06:43Z 11 Dec: Q5 part 2. analysis/co/z147_data.py: 1,721 documents, 1,359 word occurrences, 976 types, 151 recurring (528 occurrences); document classes from ids; wool family; fused goods signs split (SY Za 2). Bound recurring words per T1 unit; two clarifications fixed before any model code (subscript matching; word-list units take precedence over class units). 8 testable secure units (U10 wool untestable). No model fitted.
- 06:50Z 11 Dec: Q5 done. analysis/co/z147_factors.py compiles the lore into fixed score terms: 359 unary (126 from T1 units; G02, G01/G04 distance, G03, L47), 49 L15 scribe pair terms, switch terms for L12, L13, L14 (two axes), L35 and Linear-B-based L48/L52/L53 (off by default). L36 and L33 not compilable. Pre-registered (reported only) a T1 run with geography off. Next: Q6 model.
- 06:57Z 11 Dec: Q6 part 1. z147_model.py (kind emissions by mean-field EM, lore fixed; Gibbs marginals) and z147_map_cpsat.py (exact MAP; OPTIMAL, 15 of 151 words moved by the scribe pairs). Default sanity: KI-RO owed, A-DU assessment, JA-SA-SA-RA-ME/U-NA-KA-NA-SI liquid offering, I-DA-MA-TE female deity, but KU-RO a good: frequent words' emissions swamp one log-unit of lore. Weights kept; exploratory M2 (per-word averaged emissions) declared for T1, reported only.
- 07:06Z 11 Dec: Q7 T1 run. FAIL: 2 of 8 testable secure units recovered (U1 cult objects p 0.001, U2 sealed documents p 0.018); geography off 1 of 8; exploratory M2 2 of 8. Held-out single words fall to a within-kind tie (all read 'deity:female'): the model recovers registers, not meanings. All CP-SAT fits OPTIMAL.
- 07:13Z 11 Dec: Q8 T2 done. Estimator fixed first (normalised lore prior, plug-in EM, per-word mixture likelihood). Silent: human sacrifice +0.13, goddess +0.88, purpose 0.00, quantity +1.48. Speaks: palace centralisation on vs off -21.3 (-19.0 without geography), but only because the model's place kind is learned from formula/mountain names; entries look like persons. Within-kind switches are unidentifiable here.
- 07:20Z 11 Dec: Q9 T3 done. No switch hostage: concept changes 1.3-17.9%, kind changes 0-2%; human sacrifice on 11.3% concepts but 0.7% kinds (tie-breaks). Register-level reading robust; concept level undetermined.
- 07:27Z 11 Dec: Q10 T4 done (descriptive). Removing one of the 20 most connected documents moves 2-21 concepts, 1-5 kinds; RE-ZA, I-KA, I-TI, DU-RE-ZA-SE, DI-DE-RU flip repeatedly (boundary words). Next: Q11 methods write-up (doc).
- 11:51Z 11 Dec: Q11 done: methods doc https://claude.ai/artifact/RRFNdjikgeBXrjnyxchsLS (problem, lore, model, inference, T1-T4, lessons, reproducibility). (The loop stalled 07:34-11:50Z while the doc call waited.) Z148 pre-registered: concept signatures from concept definitions (sums, deficit after total, formula slots), T1 rerun exactly.
- 12:00Z 11 Dec: Q12 Z148 done. FAIL 3 of 8 (Z147 2 of 8). KU-RO reads 'total' with all its lore held out, from the sums (8 of 37 uses): first meaning the texts produce. JA-SA-SA-RA-ME and U-NA-KA-NA-SI land on liquid offering but p 0.08 (single-word units). Slot-numbering flaw in the pre-registration reported, not changed.
- 12:07Z 11 Dec: Z149 PASS (pre-registered, independent held-out lore L47): HT heading words read as transaction concepts with their lore removed, 10/22 (Z148) and 11/22 (Z147) vs ~3.5 by chance, p 0.001; kind level only.
- 12:13Z 11 Dec: Z149 added to the methods doc; morning section in notes/summary-2026-12-10.md. Loop stopped.
- 12:18Z 11 Dec: Z150 value of lore (owner 12:14Z reframing). Class-level lore (concept signatures, locality, object classes) carries the model; a single word's kind spreads almost nothing to other words (<= 0.045 nats; 2% of kind entropy in total), all of it through Haghia Triada and Zakros tablets.
- 12:25Z 11 Dec: Z151 research agenda (preposterior simulation, 5 replicates): second HT-sized archive -15.3 nats kind entropy (of 34.5), find contexts for all tablets -12.7, five fixed words -3.9, seal owners -0.06, ration signature -0.4/+0.9.
- 12:33Z 11 Dec: Q15 Gibbs check of Z151: ranking holds; Gibbs entropies equal mean-field (words nearly independent given emissions); parameter uncertainty is the open issue.
- 13:12Z 11 Dec: Z152 archive forecast FAIL (rho 0.54, p 0.12). Big HT tablet deposits forecast well (ratio 0.9-1.3); sealing-rich archives (Khania, Portico 11) worth 10-23x the forecast: real archives bring new words, simulated ones only repeat known ones. Z151 archive value is a lower bound.
- 13:44Z 11 Dec: Z153 Linear B scaling test FAIL on all four parts (key fixed in ba04c51 before any fit). Kind accuracy below the majority guess at every corpus size and lore density (full Linear B 0.17 vs 0.29 at f = 0.1); at Linear A's size 0.22 vs 0.33. Oracle diagnostic: given every key word as lore the model still classes only 39-42% of them right; the latent clusters follow tablet format because emissions are summed over uses. Lesson: a lore-prior mixture must be shown to align its clusters to kinds on a known-answer script before any Linear A kind is read off it. Z148 port found a double-counted entry in the sum signature (word + logogram + number); Linear A effect to check.
- 15:30Z 11 Dec: Z153 retried as Z153b (pre-registered, 0086a0a): lore clamped, or emissions learned from lore words only. Both FAIL, as predicted: on full Linear B anchors-only reaches 0.43-0.50 vs majority 0.28-0.30 (Z153: 0.17), but at Linear A's size and lore density 0.29 vs 0.33. Kinds become readable on Linear B only with several thousand occurrences and a quarter or more of the key known; Linear A has neither. Z148 double-count check: 8 Linear A words change by one count (KU-RO sums 8 -> 9); Z148-Z152 unaffected in substance.
- 16:00Z 11 Dec: Z153c (pre-registered 7ee75b9): per-archive tables add nothing (gain about 0 over pooled anchors-only); the leave-one-out ceiling with all other key words known is 0.54 (majority 0.28). The Z147 feature set cannot carry word kinds at 0.8 on Linear B under any fitting; new features first, each judged against this ceiling.
- 16:08Z 11 Dec: Z153d (pre-registered 9ab59e0): four answer-free word features lower or keep the 0.54 ceiling (all four 0.52 averaged, 0.55 summed); grid unchanged. End of the Z153 series: the Z147 model family does not read kinds at Linear A's size on Linear B under any of four model and feature changes. Lesson: a key of frequent words hides cues that were found on the wide key (R13, G27); test new features on the population they will be used on.
- 16:10Z 11 Dec: Z153e (pre-registered 62874ed): Linear A's class lore (U3, L47, G02, U10) ported to Linear B adds +0.01-0.05 at full size, +0.07-0.14 at c = 0.1, never reaching the majority guess at f <= 0.25; the rules alone send every bound word to 'person' (0.24 vs majority 0.28). Lesson: broad concept-set statements plus a concept-count prior produce a 'person' tilt; check the kind-level effect of every lore rule on a known-answer corpus before it enters a model.
- 20:01Z 11 Dec: owner asked for culture-specific lore (Mycenaean for Linear B) and dedicated lore repositories for other scripts. Design note notes/design-lore-repositories-2026-12-11.md: one repository per culture, the Linear A schema plus a provenance field (A/P/N blind, T informed); the blindness problem flagged (Mycenaean and Sumerian culture is mostly known from the tablets themselves); series letters in Z153 were a reader-assigned leak. Z155 (Mycenaean lore) and Z156 (Sumerian, ORACC) planned, not pre-registered.
- 20:14Z 11 Dec: drafted the blind Mycenaean lore repository (data/lore/mycenaean/) for the owner's audit; binding counts computed without the answer key. Only 2 of 38 statements verified in the library; the blind arm cannot see metal or land records (their signs are not pictographic).
- 23:16Z 11 Dec: Z155 (pre-registered 188c5f2; lore frozen 54b7526, unaudited): Mycenaean lore on Linear B FAILS in all arms; blind EM +0.02-0.04 over Z153e at full size, still below the majority; blind anchors lose 0.03-0.12 against Z153e because series letters and editorial sign labels are gone; informed arm adds +0.05-0.08. Lesson: rules.json rules that boost several kinds equally decide nothing on their own; the series-letter leak was worth up to 0.14 of the anchors ceiling.
- 01:31Z 11 Dec: Z156 (pre-registered d34ea07): ED IIIb Sumerian (ORACC, 3,362 tablets) with a Sumerian lore repository FAILS in all arms; EM at or below chance in balanced accuracy, even with every answer given (oracle balanced 0.15); anchors-only best (balanced up to 0.42) but never beats guessing 'person' (0.74). The 'names local, terms travel' rule binds 817 personal names in Sumerian. Lesson: a modelling assumption that held loosely on two Linear B archives fails on a many-city corpus; and the summed-evidence EM is broken independently of lore and script.
- 01:53Z 11 Dec: owner: withdraw the Z147-Z152 Linear A word kinds. Done: CLAUDE.md entries Z147-Z152 tagged [WITHDRAWN], a note under the Big-picture method paragraph, a '_withdrawn' field in data/z147_t1-t4, z148_t1, z149_heading, z150_value_of_lore, z151_agenda, z152_archive_forecast, and correction finding 'loremodel' (data/findings.json, 103 findings). None of these results had been on the site or in data/findings.json before. The methods doc (claude.ai artifact) still describes the model and must be corrected by the owner.
- 05:35Z 12 Dec: owner's idea tested at word and sign level overnight. Z157 (Sumerian words, IP over a goods inventory) FAIL 0.14; iterations on Girsu reach 0.21-0.27 and give 0.14 on the held-out archives. Z158 (Linear B signs, informed lore, exact assignment) FAIL 0.23 / 0.17; greedy beats one-to-one. Z159 (top-3 candidate lists, Linear A-like observables) 0.36-0.49, bar 0.5. Presence of a good in the lore adds 0.02-0.07. Lessons: (1) the optimiser is not the limit, the evidence linking a form to a specific good is; (2) lore must DISTINGUISH the goods it lists (measure, abundance rank, companions), presence alone does not; (3) a hard one-to-one constraint hurts when the scores cannot tell goods apart.
- 06:20Z 12 Dec: Z160-Z165. Coupling hurts lists (Z160); Linear A fractions give no clear dry/liquid class (Z161, p 0.06); lore ladder: presence alone reads nothing, oracle lore 0.52-0.75 exact (Z162); lore from a neighbouring archive does not carry (Z163); Linear A known signs: 1 of 10 without shrinkage (rare signs win, Z164), 5 of 10 with shrinkage chosen on Linear B but only at kind level (Z165). Lesson: the idea works in proportion to how precisely lore describes each good's behaviour in the records, and no non-oracle source gives that precision; in Linear A it sorts signs into kinds.
- 04:50Z 12 Dec: Z166-Z167. Z165's Linear A hits come entirely from the hand-written size lists and vanish when those lists change by one bucket (median 2 of 10). The Linear A result is withdrawn to kind level only.
- 04:55Z 12 Dec: Z168. Kind level: a no-lore format rule (sex marks, fractions) 9 of 11 known signs vs lore 4 of 11; the lore never beats the rule under 300 perturbations. The idea adds nothing in Linear A beyond the format.
- 04:59Z 12 Dec: Z169. Lore error tolerance on Linear B: exact readings halve at ~15-20% error in the lore; hand-written lore behaves like 25-40% error.
- 05:04Z 12 Dec: Z170. Per-component lore error: typical quantity sizes matter most, measure mix least (predictions wrong).
- 05:09Z 12 Dec: Z171. Equal-change control for Z170: each lore detail permuted among goods costs 0.16-0.41 exact; measure mix leads at Pylos, abundance at Knossos. Z170's 'sizes matter most' corrected.
- 05:14Z 12 Dec: Z172. Held-out oracle: lore from the same archive's other tablets reads 0.44 / 0.35 exact (in-sample oracle 0.75 / 0.52 was overfitted). Honest ceiling 0.35-0.44.
- 05:19Z 12 Dec: Z173. Linear B kind level: lore beats the no-lore rule (+0.12-0.26) only by naming textiles/metals/equipment; on crops/animals/people the rule wins (post hoc), as in Linear A (Z168).
- 05:23Z 12 Dec: Z174. Z173's post-hoc finding confirmed at Thebes (rule 6/6 vs lore 4/6) and the Argolid (6/7 vs 1/7).
- 05:28Z 12 Dec: Z175. Within-kind choice: hand lore 2.4x chance at Pylos, 1.55x at Knossos (fails 2x at both); held-out oracle 3.5-3.9x; Linear A 3 of 4 (n too small).
- 05:33Z 12 Dec: Z176. Within-kind choice survives without abundance (2.6x / 1.6x); abundance alone 2.3x at Pylos, 0.67x at Knossos. Abundance helps the kind, not the good.
- 05:37Z 12 Dec: Z177. With Linear A-like observables the size lists carry the within-kind choice; sex marks only the kind. Next list Y1-Y4 drafted in CLAUDE.md (Y1: lore-free separability ceiling of Linear A's known crop signs).
- 05:42Z 12 Dec: Z178 (Y1, Y2). Lore-free ceiling: six crop signs separable from what each use records at balanced accuracy 0.275 in Linear A (bar 0.30, missed narrowly; above chance p 0.003), 0.31-0.36 in Linear B. Any lore of this form can choose oil rather than wine in about one use in three to four, at best.
- 05:47Z 12 Dec: Z179 (Y3). No-lore kind candidates for 26 unknown Linear A commodity signs (crop 14, people 12), with flags for signs whose kind the rule cannot name (vessels, talent) and one parsing gap (CAPm).
- 05:52Z 12 Dec: Z180. No-lore kind rule robust to its thresholds (LB 0.72-0.83, LA 9-10 of 11); threshold-sensitive unknown signs: *304, *301, *306, *312.
- 05:57Z 12 Dec: Z181. Sumerian words: lore 0.66 vs unit rule 0.59 at kind level (+0.07, below the 0.10 bar); lore knows bread, beer, garlic, reed, timber are counted yet not animals.
- 06:02Z 12 Dec: Z182. Controls confirm Z181's small edge is lore content (shuffled 0.28, best unit rule 0.59, lore 0.66).
- 06:09Z 12 Dec: Z183. Sumerian words: lore picks the right good within a kind at 2.8-4.2x chance (p 0.02-0.04, incl. post hoc checks without 'field' and per concept). Oil itself goes to cheese.
- 06:11Z 12 Dec: Z184. Sumerian within-kind signal passes only at 250 tablets (11/20 draws); 34 and 100 fail (8/20, 5/20).
- 06:17Z 12 Dec: Z185. Sumerian ablation: measuring units carry kind and within-kind; abundance nothing; hand-written size lists hurt (flat sizes get oil right, post hoc).
- 06:22Z 12 Dec: Z186. Girsu: size lists neither help nor hurt (Z185 post hoc not confirmed); full lore within-kind 2.6x, p 0.06 (Z183 weaker here).
- 06:31Z 12 Dec: Z187. Word level, Linear B: goods words sit on their own goods' tablets (recall 0.80) but are 0-7% of the words tied to those tablets (oil 1 of 34). Context gives the domain, not the meaning.
- 06:35Z 12 Dec: Z188. Second cues lift word-level precision only to 0.075 (3 of 40); post hoc, a third of the kept words describe goods (cloth types, chariot fittings), the rest are shepherds and places.
- 06:40Z 12 Dec: Z189. Z188's post-hoc 'kept words describe goods' not confirmed with the independent key (0.34 vs 0.20, p 0.06; places largest group).
- 07:03Z 12 Dec: Z190. CAPm parsing gap is harmless: CAP becomes animal, Z168 rule 10 vs lore 5 of 11, Z164/Z165 unchanged.
- 18:08Z 12 Dec: Z191 CAPm fixed and Linear A tests rerun: no conclusion changes (Z168 rule 10 vs lore 5 of 11). Decisions made: Z179 kinds and the lore thread stay out of the paper; no good-level lists; proto-cuneiform next (87 MB CDLI file, download go-ahead pending).
- 18:10Z 12 Dec: Z192 pre-registered: proto-cuneiform test (15 goods, Uruk lore written blind, parser self-tested). Waits only on the 87 MB CDLI download.
- 18:16Z 12 Dec: X4 done: the site already reflects the corrected store (lexicon rebuild byte-identical; knowledge graph differs only in 16 Louvain word-group facts, environment-dependent). No rebuild. `python -I` ignores PYTHONHASHSEED; seven overnight scripts checked under two hash seeds: identical.
- 18:22Z 12 Dec: Evidence tree designed (notes/evidence-tree-design.md). Z193: Pylos room finds add nothing (oil already right; oil magazines exactly right, NE Workshop lore wrong). Z194: rooms alone send oil to a rare sign (PO) in the oil rooms, not OLE; layers only work joined.
- 18:24Z 12 Dec: Z195-Z196 full evidence tree on Linear B: at Pylos all four layers help (0.318 vs 0.182 for writing alone), each new layer at the edge of chance (p 0.05 / 0.065); at Knossos the tree is no better than writing alone.
- 18:28Z 12 Dec: Z197: the tree's Pylos gain does not replicate on halves (30% of halves, bar 70%); co-occurrence adds nothing at Thebes or Mycenae+Tiryns; abundance helps everywhere.
- 18:33Z 12 Dec: Z198-Z199: joining the writing evidence as a proper likelihood (summed over a sign's uses) + abundance reads 0.30-0.33 of signs at both palaces (Knossos halves 0.328 vs 0.198 averaged, confirmed); the room layer still cannot name oil (family-level), and small archives do not gain.
- 18:43Z 12 Dec: Z200: tempered join (one dependence parameter, fitted on Knossos) does not carry to the small archives; fitting on exact accuracy is too noisy.
- 18:43Z 12 Dec: Z201: a dependence parameter fitted on Knossos by log score (rho 0.2, at most ~5 effective uses per sign) carries: Pylos 0.364 exact, best log score at Pylos and Thebes; summing is grossly overconfident. New default join.
- 12 Dec: method for joining lore and word-type statistics (notes/method-evidence-tree.md); every lore statement mapped to a factor at each of 7 layers (data/lore/factor_map.json, analysis/co/factor_map.py: 64 statements, 40 merged factors, 0 double-count flags); research report committed (reports/, research_notes/).
- 12 Dec: Z202 lore vs counted goods tables FAILS (counts from the other palace hurt at the palaces, help at Mycenae+Tiryns; merge beats double counting on log score 3 of 4; exact accuracy has tie-breaks - Z201 Pylos 0.364 is 0.327 tie-aware); Z203 fitted lore weight FAILS (Knossos picks lore only); Z204: the counted measure mix is what does not transfer, the size mix helps small archives, sex share helps palaces; Linear A keeps the lore tables alone.
- 12 Dec: Z205 lore leakage PARTLY (lore resembles both palaces' pooled counts; counts incl. the test palace beat it); Z206 smoothed counts MATCH 2 of 3 (replace lore at small archives, not between palaces). Method doc: lore must be frozen before seeing the target's counts; Mycenaean goods lore is an upper bound.
- 12 Dec: Minoan lore statements (22, images/finds/channel) frozen and added to the factor map (86 statements x 7 layers); method doc: images enter by presence only, genre priors times the record channel P(clay | topic).
- 12 Dec: Z207 word layer FAILS (lore rules with the other palace's accuracies at/below chance; joint = shuffled); Z208 rules ceiling FAILS (0.30/0.27 balanced with in-archive accuracies). Word-layer lore = label inventory only.
- 12 Dec: Z209 Linear B counted goods tables on Linear A's 10 known signs FAILS: Minoan lore best (log -3.09 vs counted size+sex -3.53, counted -3.68); possible leakage caveat; Linear A keeps the Minoan lore.
- 12 Dec: Z210 Z209 ranking robust (96% of perturbed lore files beat Linear B counted size+sex); descriptive: Linear A writes known goods at different scales good by good (VIR groups, small sheep counts, few sex marks).
- 12 Dec: Z211 Linear A lore ladder: measured/counted + sex marks carry all of the lore's lead (-3.00 vs full -3.09); size buckets dropped from the Linear A goods prior.
- 12 Dec: Z212 calibrated kind posteriors FAILS (Linear B: 'other' goods called people, ECE 0.3); Z179 labels stay.
- 12 Dec: X2 (scoped) list vote + unit list combination calibrated on Linear B (stated 0.935, persons 0.858, person or title 1.0); flag on unit-list-only 'name' 0.854 (titles in or out?).
- 12 Dec: X2b the unit-list 'name' rate counts titles (0.854 vs person-or-place 0.561); counted as defined, 80%+ words 315 -> 288 (27 names). Owner decides; store/site not rebuilt.
- 12 Dec: X2b CORRECTED: 'person' includes titles throughout the store (k5), so 0.854 is consistent; the fix is the site's wording of 'name', not the rate.
- 12 Dec: X2c list votes outside unit lists right 0.72 (stated 0.864); with outside rates 80%+ words 315 -> 239. Owner decides rebuild.
- 12 Dec: X2d entry slot without other clues right 0.49 on Linear B (stated 0.83); with LISTOUT+ENTRYOUT 80%+ words 315 -> 193 (names 175 -> 53). Owner decides rebuild.
- 12 Dec: X2e fine list votes outside unit lists 0.55 (stated 0.844), unit list alone 0.73 (0.854); all three corrections: 80%+ words 315 -> 157. Owner decides rebuild.
- 12 Dec: X2f 34 of the 157 corrected 80%+ words rest on an anchor alone (assumed 0.90); they stay at 80%+ for any rate >= 0.80, and S9's estimate (0.81-0.93) is above that. X2 audit complete.
- 12 Dec: X2g corrected store would lower artifact coverage 0.47 -> 0.29 (half-read artifacts 52 -> 25, dark 24 -> 28). For the owner's rebuild decision.
- 12 Dec: X2h corrected rates transfer between Knossos and Pylos at the 80% line (1.00 / 0.83) but stated values 0.97-0.99 are too high; show 'at least 80%'.
- 12 Dec: REBUILT store and site with corrected clue rates (owner's yes): 157 words at 80%+, coverage 0.47 -> 0.29, 'at least 80%' wording, 'name' includes titles. Browser check not possible (preview server stalled).
- 12 Dec: after the rebuild, findings 'totalentries' (18 not anchored, was 6) and 'wordspread' (p 0.043, fails FDR) updated; paper checker 38/38.
- 12 Dec: index.html 'How sure' note and '130 / 27' counts updated to the rebuilt store.
- 12 Dec: Z192 proto-cuneiform VOID by its validity gate (barley measured 14% < 30%; parsing artefacts). CDLI file in ~/Downloads/cdli-data.
- 12 Dec: Z213 archaeological clue catalogues (462 clues, blind) - Linear B gate FAILS; finds at a site or room do not predict its tablets' goods.
- 12 Dec: Z214 word-level lore gate PASSES: Linear B words exist for 39% of find-attested Mycenaean concepts vs 16% image-only; images predict nothing in either culture.
- 12 Dec: Z215 clue prior in the corpus model: text sets kinds (120/151), prior sets concepts within kinds; goods words all collapse onto one concept; concept-level evidence needed.
- 12 Dec: Z216 concept-level evidence (sign, document commodity, object) in the corpus model: goods words over 5 concepts instead of 1, flat marginals; no Minoan concepts reached.
- 12 Dec: Z217 whole vocabulary with known words clamped and sacred-site coverage; bug in the L12 switch (blocked Minoan religious concepts in Z215-Z217) found and fixed; religious words then collapse onto bull-leaping: the concept inventory is too small.
- 12 Dec: Z218 full Minoan inventory (307 concepts, hard cap 3): readings spread over 239 concepts, no collapse; word-kind check falls below the commonest-kind guess (36% vs 39%): the prior must say how many words each kind holds.
- 12 Dec: Z219 vocabulary prior: best word-kind check so far (58-61% vs 39% commonest), but the joint optimum turns almost every word into a name; per-concept candidate ranking proposed.
- 12 Dec: Z220 candidate words per concept: held-out known words rank at the 60th percentile (p 0.0001); only concepts with their own Linear A evidence (signed commodities, totals, liquid offerings) get distinct lists.
- 12 Dec: Z221 readings of the 10 long votive inscriptions: the corpus model only says 'religious word' (A-NE liquid offering, A-SE person); hypotheses come from the formula's fixed order and the place slot.
- 12 Dec: Z222 formula template as a factor: on the prior-only base the place slot predicts held-out places (p 0.004, 5 of 5); inside the full model the circular votive emissions overrule it.
- 13 Dec: Z223 refit without votive emissions (and, amended, without the double-counted register term): the template makes 5 of 5 held-out slot places places (p 0.008), shuffle control misses narrowly (93.8%); known persons 27/39 vs 13/39 before.
- 13 Dec: Z224 the Z148 dedication-slot template (slot 3 offerer, 4 offering, 5 deity) is not supported: positions do not keep one word per role, the 'offerer' word is at 6 sites (no name is at more than 2); off switch NO_SLOT35 added.
- 13 Dec: Z225 cleaned model (no votive emissions, register once, no assumed slots) is the best on held-out known words (ranking 0.63, balanced kinds 0.507 vs 0.376); transaction words fail (0.33, 1 of 12).
- 13 Dec: Z226 five-fold held-out known words: clean and Z220 setups score the same (balanced 0.405 vs 0.400); Z225's gain was an unanchored EM mode; KU-RO held out reads total in both.
- 13 Dec: Z227 accounts kind shares from Linear A anchors instead of Linear B: held-out balanced kind accuracy 0.405 -> 0.529, persons 29/39; transaction words still 2/12.
- 13 Dec: Z228 averaged word-use evidence fixes KU-RO but loses goods words (balanced 0.445 vs 0.529); not adopted.
- 13 Dec: Z229 a fixed sum weight cannot out-vote summed emissions (KU-RO still goods); by tier, the surest known words are read right 4/14 vs 58/85 for published proposals.
- 13 Dec: Z230 tempered evidence (n_uses^-0.5) fixes KU-RO and doubles tier-1 hits (7/14) but loses the goods words (balanced 0.476); not adopted by rule.
- 13 Dec: Z231 the place-slot template inside the fold fits: all 5 held-out slot places read as places; with tempering the surest known words are right 10/14 (accuracy 0.646), without it balanced accuracy is best (0.540).
- 13 Dec: Z232 tempering only the format features keeps KU-RO (total) and the goods words; balanced 0.520; adopted as the working configuration pending a fresh-split check.
- 13 Dec: Z233 fresh split: the place template and tempering replicate (KU-RO reads total only with tempering; surest words 5 -> 8 -> 9-10 of 14); TF and T05 tie overall.
- 13 Dec: Z234 two simple rules (register; word after the formula opener is a place) match the model's held-out accuracy (0.616 vs 0.621); the model adds only the small kinds (balanced 0.51 vs 0.41).
- 13 Dec: Z235 the libation formula keeps one fixed word order in all 20 testable texts (p < 1e-4); the gold pin KN Zf 31 and ink cup KN Zc 7 use account-like words; no detachable A-/JA- prefix, no boundary glide.
- 13 Dec: Z236 the formula's fixed order holds without the place slot (15 texts, 0 inversions); spelling does not follow site overall, but Palaikastro and Zakros (east) depart from the standard forms.
- 13 Dec: Z237 shortened formula copies are not clean truncations (p 0.058) nor end-anchored; the skipped word is always JA-SA-SA-RA-ME, often replaced by other words.
- 13 Dec: Z238 the gold pin and ink cups share no 3-sign run with any other Linear A word; other non-accounting texts echo the formula only through place names and formula families (p 0.28).
- 13 Dec: Z239 the gold pin and ink cups use words found nowhere else in Linear A (0 of 17 echo vs 5.1 expected, p 0.0005); next control: Knossos as a site.
- 13 Dec: Z240 the gold pin / ink cup isolation holds against other Knossos words (0 vs 3.9 of 17, p 0.005).
- 13 Dec: Z241 the gold pin and ink cups use ordinary Linear A signs (p 0.52); their isolation is in the words, not the sign stock.
- 13 Dec: Z242 the gold pin and ink cup words are formula-length (4.8 signs), not name-length (account types 2.9, p < 1e-4); no internal echoes beyond chance.
- 13 Dec: Z243 non-accounting texts write longer words in general (3.5 vs 2.9 signs); the pin and cups sit at the top of that range, so length alone does not single them out.
- 13 Dec: Z244 other non-accounting words are not isolated (0.18 vs 0.22 random echo rate); the isolation is special to the gold pin and the ink cups.
- 13 Dec: Z245 the gold pin and the two ink cups share no sign runs even with each other: three unrelated isolated texts.
- 13 Dec: Z246 structural reading of the formula (notes/formula-structure.md); post hoc: the tail after SI-RU-TE reuses I-NA-JA- and JA-PA-QA across Palaikastro and Apodoulou (p 0.0001).
- 13 Dec: Z247 only the formula's tail reuses its own pieces (other open slots at chance); I-NA-JA- / -JA-PA-QA closes the sentence at Palaikastro and Apodoulou.
- 13 Dec: Z248 I-NA- as a votive element: 5 of 6 I-NA- words are non-accounting but too few to test (p 0.11); the tail lead stays unconfirmed.
- 13 Dec: Z249 Dikte forms cluster at Palaikastro (4 of 5, p 0.01); Ida forms spread over 7 findspots (p 0.62).
- 13 Dec: Z250 Dikte clustering holds per text (p 0.007) and is the only one of 14 recurring families that clusters by site; the formula's fixed words spread across Crete.
- 13 Dec: Z251 the libation formula is a vessel inscription (opener 17/55 vessels vs 0/38 other objects); the axes carry only name-like parts (JA-SA-SA-RA-ME, I-DA-MA-TE).
- 13 Dec: Z252 the formula is not specific to libation tables (opener 12/38 tables vs 4/9 cups/ladle/pithos); correction: KN Zf 31 is a silver pin, and PL Zf 1 is a silver pin, not an axe.
- 13 Dec: Z253 the pin and ink cup isolation survives SigLA's readings and word division (0 vs 5.1 echoes, p 0.0003).
- 13 Dec: Z254 formula order holds with SigLA readings (only 3 texts covered); the tail lead weakens under a broader tail definition (p 0.015).
- 13 Dec: non-accounting thread status written to CLAUDE.md: fixed order, vessel text, local Dikte vs travelling Ida, isolated pin/cup vocabulary; tail and SA-SA-RA-ME slot remain leads; current data largely exhausted.
- 13 Dec: Z255 crib wildcard matching recovers hidden sign values at Knossos (7/43 exact vs 0.7, p < 0.0005) but undeciphered signs have only 1-2 matching words each: valid channel, too little coverage alone.
- 13 Dec: Z256 three-channel consonant posterior right 12/50 known signs (3.0 by chance) but no better than the crib channel alone and overconfident; undeciphered posteriors not usable yet.
- 13 Dec: Z257 weighting the channels does worse than the crib channel alone held out; only cribs carry sound values, and their coverage is the limit.
- 13 Dec: Z258 Greek spelling rules raise the crib gate to 19/49 hidden consonants (5.2 by chance); undeciphered signs still have only ~2 matching words each (about 1-in-4 reliable): *301 K?, *34 R/W?.
- 13 Dec: Z259 synthetic corpora with real sign transitions but no real words recover 7.3 hidden consonants vs 19 real: the crib gate rests on shared words.
- 13 Dec: Z260 cross-script sign company recovers 18/49 known consonants (4.6 by chance), as strong as cribs, but only for frequent signs.
- 13 Dec: Z261 crib and company channels agree on 13 known signs (8 right, 0.7 by chance) but never on an undeciphered sign; leads *301 ~ Z, *34 ~ R.
- 13 Dec: Z262 at 10 uses the company channel is right ~1 in 5 and pooling/smoothing do not help. Sound-value thread closed at the corpus-size floor (status in CLAUDE.md).
- 13 Dec: Z263 Linear A words match Knossos Linear B with the last sign replaced (68 vs 31 renamed), mostly by -o; but Pylos and first-sign counts also beat the renamed null, so the null is too weak (P2/P3 fail).
- 13 Dec: Z264 against a phonotactic null the Knossos last-sign matches are ordinary (68 vs 64.6): Z263 was shared sound patterns; namecribs needs the same check.
- 13 Dec: Z265 CORRECTION: namecribs against a phonotactic null: 25 Knossos matches vs 12 expected (was 28 vs 3.2); exact matches hold, the -o/-jo/A- rules do not individually. Finding amended.
- 13 Dec: Z266 the -o adaptation survives the phonotactic null only for Linear A words ending -RE/-RU (7 vs 0.94, p 0.005); other endings are look-alikes (7 vs 6.9). Minoan -RE/-RU names -> Knossos -ro.
- 13 Dec: Z267 Pylos shows no -RE/-RU -> -ro excess (1 vs 0.34, p 0.29): the adaptation is Knossian.
- 13 Dec: Z268 -RE/-RU words have final-sign siblings at the phonotactic rate (24% vs 24%): no Linear A-internal evidence that -RE/-RU is a detachable ending.
- 13 Dec: Z269 the Markov null detects Greek inflection via Kober pairs (27% vs 9%) but never via sibling counts, so Z268 is uninformative; Linear A Kober 13% vs 9% (p 0.09).
- 13 Dec: Z270 Linear A consonant-keeping final alternations sit at the phonotactic null once two-sign words are included (8.3% vs 8.5%); Linear B passes. Series leads R, J, P only.
- 13 Dec: AUDIT Z255-Z270: no verdict changes; 11 scripts not digit-reproducible (set order), now run with PYTHONHASHSEED=0; Z269 LA Kober p 0.080 with 2,000 corpora; leak check leaves Z265/Z266 standing.
- 13 Dec: Z271 -RE/-RU -> -ro replicates on SigLA readings (7 vs 0.93, p 0.005; Pylos 1 vs 0.27).
- 13 Dec: Z272 the -ro adaptation is specific to -RU (4/11 words vs 0.45) and -RE (3/22 vs 0.57); -RA/-RI at chance; T series a lead.
- 13 Dec: Z273 the seven Knossos -ro partners stand on personnel and sheep tablets (6 of 7), but so do 78% of Knossos -ro words: not distinctive.
- 13 Dec: Z274 -RU/-RE words are account entries no more than other words (58% vs 56%). Names thread status written to CLAUDE.md.
- 13 Dec: Z275 knossosnames/values against the phonotactic null: hold at 4-5x chance (not 20x); Pylos also above chance in the main transcription (p 0.02). Findings amended.
- 13 Dec: Z276 CORRECTION: lorenames at chance under the phonotactic null (14 vs 11.7); kober set to open; namecribs and greekadaptation titles narrowed.
- 13 Dec: Z277 lyktos unchanged under the phonotactic null (RI-KA-TA in 0.65% of synthetic corpora).
- 13 Dec: re-test series closed (status in CLAUDE.md): 3 findings hold at smaller size, 1 narrowed, 2 downgraded, 1 unchanged.
- 13 Dec: Z278 in the formula only I-PI-NA-MA + SI-RU-TE are bound (p 0.013); U-NA-KA-NA-SI does not depend on SA-SA-RA-ME.
- 13 Dec: Z279 corrects Z278: each fixed formula word is followed directly by the next at the same rate (17 of 22 transitions); one contiguous four-word chain, last pair not special.
- 13 Dec: formula-grammar thread closed (status in CLAUDE.md): a contiguous chain is neutral between the published role models.
- 13 Dec: paper audit 1, specialisation.py: Haghia Triada headline numbers reproduce; nulls vary 0.01-0.05 between runs; Khania/Zakros comparisons vary more.
- 13 Dec: paper audits 2-4: seal_control and desk_test reproduce exactly, office_test within noise (needs DRAWS=10000); no verdict changes.
- 13 Dec: paper audits 5-7: affix_matched (DRAWS=200) and grammar_matched reproduce exactly; sign_position one corpus correction behind (rho 0.676 -> 0.677); no verdict changes.
- 13 Dec: paper audits 8-9: channel_ablation exact; answerability 6 of 7 points identical (territory x2 0.35 vs 0.40). All nine paper scripts audited, no verdict changes.
- 13 Dec: paper audits 10-13 reproduce; paper text corrected: Khania/Zakros 2-10% of matched draws as low (was 2-6%).
- 13 Dec: Z280 site type does not explain HT: Mycenae houses 0.52 vs HT 0.02 at a common hand profile (0 of 2,000 draws); hand and house not separable at Mycenae.
- 13 Dec: Mycenae comparison (Z280) added to the paper with a checker entry (39/39); administrative-contrast thread status written.
- 13 Dec: referee read 1 (front matter): numbers confirmed; abstract scoped to Haghia Triada; title scope and seal-holder wording flagged.
- 13 Dec: referee read 2 (scribes): five text fixes; Z281 post hoc: Scribe 9 mostly lists people (kappa 0.50 on totalled tablets, p 0.004); upper bound a third, not a quarter.
- 13 Dec: referee read 3 (seals): seal-holder claim scoped to Haghia Triada in section, abstract and discussion; Khania's weaker tie (0.32 vs 0.85) added.
- 13 Dec: referee read 4 (grammar): enrichment corrected to 1.9x and 2.0x; e/o ratio wording fixed; numbers confirmed.
- 13 Dec: referee read 5 (discussion, methods): discussion scoped to Haghia Triada; draw range and duration corrected; rebuild script extended.
- 13 Dec: referee read 6 (captions, tables): Table S1 total row corrected to 0.50 / 0.02 (was 0.42 / 0.04, not reproduced); rows for Mycenae houses and Khania seals added. Referee read complete.
- 13 Dec: after the read: seal-vs-hand result (0.24 / 0.44 / 1.0) added to the seals section; political-units method sentence split; 'specialisation' title scoped. Next thread: audit of 'holds' findings outside the paper.
- 13 Dec: findings audit 1 (formula, accounts, rations): all reproduce; formula order row now cites the within-inscription shuffle (Z235); no status changes.
- 13 Dec: findings audit 2: roles3 and phonotactics stand (Z282 bootstrap); recipients and affixes9 set to open (classifier does not say 'recipients'; -TI/-TE/-JA fail the position-keeping null).
- 13 Dec: findings audit 3: quantities stands by tablet (Z283); wordspread set to open (all word groups below the null); morph, kiro unchanged; sara has no control, test next round.
- 13 Dec: Z284 / findings audit 4: SA-RA2 takes several goods at once (11 of 15 vs 41 of 151), but the goods order is general (other words 56 of 61 held-out); finding rewritten.
- 13 Dec: findings audit 5: sign34 set to open (four words, three scribes: p 0.11 / 0.26); tabletsize reproduces; siglahands not re-verified (needs PIL).
- 13 Dec: Z285 / findings audit 6: HT agreement 0.06 is at the edge of shuffled hands (p 0.052), 0.03 without Scribe 9; scribegoods set to open; clause added to the paper.
- 13 Dec: Z286 / findings audit 7: siteeconomy set to open (mix by tablet p 0.016; scale HT > Khania holds); onelanguage reproduces; sealmarks, sealpractice unchanged.
- 13 Dec: findings audit 8: roleslb, endingspread, votiveinitials, vowelagree reproduce; no changes.
- 13 Dec: findings audit 9: goodslexicon, docframe, signsites reproduce; roles2 set to open (validated on six words only).
- 13 Dec: findings audit 10: cypriotbed, grammarrobust, genrecheck reproduce exactly; knossosnames already amended; no changes.
- 13 Dec: findings audit 11 and close: factors figures corrected; audit closed (35 checked, 7 to open, 3 rewritten). Next thread: goods order.
- 13 Dec: Z287: goods are listed in one order (cyperus, grain, oil, figs, wine) across hands and sites: 89% held-out, 90% across scribes, 17 of 18 at other sites; not 'commoner first'. Finding goodsorder added.
- 13 Dec: Z288: Linear B orders goods as firmly (88%) but only partly as Linear A (62% of pairs; oil placed differently). Goods-order thread settled; next: the whole sequence, placing unidentified commodity signs.
- 13 Dec: Z289: Linear B gate fails (kinds adjacent 50 vs 49.7, p 0.52; Knossos yes, Pylos reversed); unidentified Linear A signs are not placed by neighbours.
- 13 Dec: Z290: oil-sign forms keep a preferred order across hands (77%, p 0.002); cyperus forms at Khania do not. Whole-sequence thread settled; next: roster order of words.
- 13 Dec: Z291: Linear B word pairs keep their order across documents (74-81% vs 50%), entries too; places no more than persons and terms. Linear A test may run; chains carry no class.
- 13 Dec: Z292: Linear A account words keep no order across tablets (48%, p 0.58; Linear B 74-81%; formula 27 of 27). Finding rosterorder (against). Thread settled; next: parallel tablets.
- 13 Dec: Z293: 11 tablet pairs share 3+ words (2.2 expected, p 0.0005); 8 are accounts (HT86/95, HT85 with HT10/122/13, HT122/9, HT117/87, ZA15 with ZA4/5), crossing hands and rooms.
- 13 Dec: Z294: Linear B gate on amounts passes at Pylos (62% at modal ratio vs 51%, identical 25% vs 10%, p 0.0001); En/Eo not visible to the definition; Knossos too few.
- 13 Dec: Z295: amounts on Linear A parallels not demonstrably related (62% vs 58%, p 0.05; power 0.6); HT86/95 flat 20 vs 10; finding parallels (open). Thread settled; next: literature check of today's findings.
- 13 Dec: literature check 1 (goodsorder): no reviewed prior found (Schoep 2002, Montecchi 2010 unread); an unreviewed web analysis reports the same order independently and also claims HT scribes specialise.
- 13 Dec: literature check 2 (rosterorder): fixed order as a toponym criterion is Facchetti's proposal (Uchitel, Minos 39, 2016); HT 86/95 rearrangement known since 1959; our tests measure it.
- 13 Dec: literature check 3 (parallels): HT 86/95 long known; publication field 'partly published'. Literature check done. Next: do HT hands specialise in transaction terms or people (a referee's alternative to the paper's headline).
- 13 Dec: Z296: HT hands do not specialise in transaction terms (-0.02, p 0.55; Knossos 0.29, Pylos 0.39 matched); rival claim not supported.
- 13 Dec: Z297: recurring words are by one hand 24% vs 5% shuffled at HT, but excess 0.19 vs 0.60 (KN) and 0.40 (PY) matched; one sentence added to the paper (checker 39/39). Rival-claims thread settled; next: what orders the entries.
- 13 Dec: Z298: Linear A lists put larger entries first (65% of pairs, p 0.0005; first entry largest 25/50), as Pylos does (65%); new finding amountorder.
- 13 Dec: Z299: size order holds without first entries (65%, p 0.0005); fractional entries later (65%, p 0.03); Pylos without first entries 58% (p 0.16).
- 13 Dec: Z300: HT hands differ in the scale of amounts (0.66, p 0.001; 0.50 without Scribe 10), not in list length or totals; finding handscale (open). Entry-order thread settled; two published claims added to priors. Next: scale by hand within one commodity.
- 13 Dec: Z301: scale by hand within a commodity undecidable at HT (p 0.23, power 0.30); Knossos and Pylos hands do differ; handscale stays open.
- 13 Dec: literature check 4 (amountorder, handscale): no reviewed prior found; Montecchi 2019 unread. Scale-by-hand thread settled as open. Next: use the layout rules on non-accounting and unclear words.
- 14 Dec: Z302: Linear B gate on rule-breaking first entries untestable (7 cases, 2 classed); step dropped.
- 14 Dec: Z303: non-vessel texts without numerals share no word pairs (untestable); layout-rules thread settled with nothing gained. Next: is the goods order just the size order?
- 14 Dec: Z304: goods sequence vs larger-first: LA sequence 97%, size 86%, sequence wins 9 of 11 disagreements (p 0.03); LB sequence 86%, size 53%, 23 of 24. Next: fixed ratios between goods.
- 14 Dec: fixed-ratios thread closed without a test: already covered by finding 'rations'. Next: what the words on sealed documents are.
- 14 Dec: Z305: Linear A words shared between sealed documents and tablets behave as entries (69% followed by a number vs 65%); Linear B sealing words as terms (13% vs 49%). Next: triage of open findings.
- 14 Dec: triage of 47 open findings (data/open_triage.json): 5 decidable now, 38 need material, 4 to merge.
- 14 Dec: triage 1-2: affixes9 restated (holds: I- firm, A- q 0.05, endings not established); scribefractions restated from Z300 (rests on Scribe 10; open).
- 14 Dec: Z306: SA-RA2/TE exclusion (0 shared vs 3.7, p 0.01) is explained by hands (within hand p 0.27); post hoc only 1 hand writes both vs 4.2 (p 0.016).
- 14 Dec: Z307: ligatures at 2+ sites 17 of 24 vs 6.8 frequency-matched (p 0.0001), but 15 involve HT; ligaturesites holds, restated. Triage class (a) exhausted. Next: Haghia Triada as the hub.
- 14 Dec: Z308: no pair of sites shares ligatures beyond size (HT/Khania 13 vs 28.6 expected); no hub. Next: audit of Z285-Z308.
- 14 Dec: audit of Z285-Z308: 20 of 24 reruns identical; z293 non-deterministic (set order; python -I ignores PYTHONHASHSEED), fixed, headline unchanged; three files had hand-added fields (noted). Next: hash-order audit of the paper's scripts.
- 14 Dec: hash audit 1: paper rebuild is deterministic (no -I, seed 0); under another hash seed 3 of 27 quick outputs change (Fig. 2C names share 0.053 vs 0.127; rho 0.676 vs 0.677; territory power 0.40 vs 0.35); scribe_seal_khania.py crashes (seal None).
- 14 Dec: hash audit 2 (corrects 1): the three changed paper outputs were stale files, not hash order; refreshed (no quoted number moves; Fig. 1A one point 0.40 -> 0.35); Khania seal step fixed and reproduces its stored block; check 39/39.
- 14 Dec: hash audit 3: all 11 slow rebuild steps reproduce; lexicon_cv.py was hash-order dependent, fixed (LA 22 of 100 splits, LB 89). Hash audit done. Next: files stale against the evidence store.
- 14 Dec: stale audit 1: list of stored results older than the evidence store / corpus fix they read (data/audit_stale.json); 'holds' findings first.
- 14 Dec: stale audit 2: ten files behind holding findings - 7 unchanged, 2 stale and refreshed (SigLA replications), affix_ti_ja.py hash-dependent and fixed; no conclusion changed. Note on ciphers.jic.io for the owner.
- 14 Dec: stale audit 3: eleven scripts behind open findings - 7 unchanged; nameendings_lists and prosopography stale against list_calibration.json and refreshed (name-ending check p 0.24 -> 0.02; 40 recurring names, 9 cross sites); site_economy.py broken (old path).
- 14 Dec: stale audit 4: meaning-search batch - 6 derived tables refreshed on the current evidence store; sign_variants and voi_anchors had hash-order tie-breaks (fixed; step 33 consonant match now at chance, 3 of 44).
- 14 Dec: stale audit paused at round 5 (13 files differ, not yet examined). Owner: rewrite the paper around the factor graph as paper/paper.tex, with a tool that shows how a new artifact changes the evidence.
- 14 Dec: paper/paper.tex drafted around the factor graph (11 pages; numbers generated by paper/make_numbers.py; check_paper.py 16 of 16); analysis/add_artifact.py replays the evidence store with a document added or left out; Z309: one tablet is usually worth little (median 0.9 bits, 27 of 40 bring no word to 80%+), labels at 80%+ stable (35 of 37).
- 14 Dec: Z310 (update step on Linear B, known answer): one more tablet raises the share right slightly but lowers the log probability of the true class (KN -0.69, PY -1.46): summed evidence is overconfident. In paper.tex section 5.4 and Table 2 as a failed gate. Finding updatelb (against).
- 14 Dec: Z311 (tempered update, Linear B): log score picks the plain mean at both sites; one more tablet then raises log p(true) (+0.12 KN, +0.11 PY) where the sum lowered it; 2-3 points fewer exact hits (P3 fails). Paper section 5.4, Table 2. Finding updatetempered.
- 14 Dec: Z312 (clue pairs calibrated on Linear B: usage + unit list 0.88 vs 0.92, all three 1.00 vs 0.98; usage + list undecided), Z313 (hand / findspot word votes pass on Linear B under one bit), Z314 (fail on Linear A's known words; rows kept out). Stale audit rounds 5 and 6: 16 files refreshed, 3 hash-order bugs fixed, no conclusion changes; 5 long disc scripts not yet compared, 2 cannot run here.
- 14 Dec: prior-work search for the method (notes/novelty-method.md); paper.tex section 1.1 credits Davis, Sproat, Born et al., Schoep, Hallager, Olivier, Palaima, data programming, wrapper selection, power likelihoods, influence; abstract claim narrowed. 14 pages, checker 20 of 20.
- 14 Dec: Davis credit in paper.tex checked against the local copy of the 2026 book and reworded; disc_rank rerun 1 differs from stored (LB top-100 share 0.42 vs 0.48), waiting for rerun 2.
- 14 Dec: second cold referee read of paper.tex; about 35 sentences fixed, nine open items in notes/referee-paper-2.md.
- 14 Dec: paper.tex states what runs on Linear A, anchors reconciled, new Fig. 3 (record and report listing); disc_rank found not reproducible run to run (LA top-100 share 0.31-0.39).
- 14 Dec: Z315 power of the Linear A hand / findspot vote negative: MIXED (Knossos-sized effect detected in 60-75% of samples, Pylos-sized in 10-32%); in the paper, checker 21 of 21.
- 14 Dec: paper.tex definitions and glossary, three baselines explained (referee items 2, 5); audit: vocab_bench reproduces, disc_readings does not.
- 14 Dec: paper.tex counts its tests (23 in Table 2; 165 registered) and states no multiplicity correction; three overclaims softened.
- 14 Dec: stale audit round 6 closed; disc_rank and disc_readings not reproducible run to run (fix owed), all else reproduces or was refreshed.
- 14 Dec: paper.tex 'no departments' backed with counts and matched-sample spread; rho same at both sites stated. 16 pages.
- 14 Dec: no fully published new find is absent from the corpus; paper.tex states this and names KN Zg 57-58 as the first real test of the add-an-artifact procedure.
- 14 Dec: paper.tex limits paragraph states the data's assumptions (editions' hands, LM IB, Linear B sign values for shared names); worked case of a new kind of clue referenced; hand-typed section numbers verified.
- 14 Dec: second referee read answered in full except the title; Table 2 now 24 tests.
- 14 Dec: disc_readings.py lexicon ties broken by name (cause of run-to-run variation); reruns in scratch pending.
- 14 Dec: paper tables narrowed to fit the page (two overfull boxes gone; the remaining one is the title block).
- 14 Dec: paper.tex 4.6 on the non-accounting texts (fixed formula order, no calibration source).
- 14 Dec: paper.tex 4.7 on the values of undeciphered signs (Z255, Z262); Table 2 now 25 tests.
- 14 Dec: disc scripts reproduce across hash seeds after two fixes; default-effort reruns not comparable with stored (100 vs 300 starts); full-effort reruns running.
- 14 Dec: own read of paper sections 4.5-4.8: three sentences fixed (undefined '713 rows', repeated 36%, 'shuffled hands' for findspot).
- 14 Dec: Discussion: lowercase sentence start fixed; 'all failed factors depend on layout' corrected (no longer true with 4.5-4.7).
- 14 Dec: paper.tex references reordered by first citation; 'used for nearly every clue'; 'we admit a clue'.
- 14 Dec: third cold referee read answered (notes/referee-paper-3.md); Table 2 now 28 tests counted from its rows.
- 15 Dec: Z316 rate transfer between Knossos and Pylos: list clue transfers (gaps 0.08), unit-list clue differs (0.57 vs 0.79); in paper 4.1 and Table 2 (30 tests).
- 15 Dec: Z317 entry-slot rate transfer: PARTLY (0.73 vs 0.87); in paper 4.1 and Table 2.
- 15 Dec: unit-list rate sensitivity: ledger's 157 words at 80% unchanged with either site's rate; in paper 4.1.
- 15 Dec: paper.tex: undefined terms from the third referee read defined or replaced.
- 15 Dec: Table 2: rows for the Linear A channel test and the model-against-rules comparison (33 tests).
- 15 Dec: disc files refreshed from the reproducible full-effort rerun; finding discreadings updated; audit round 6 closed.
- 15 Dec: unit-list sensitivity extended to the class-level rate: 157 (Knossos rates) / 158 (Pylos rates) at 80%; paper 4.1 updated.
- 15 Dec: finding 'ratetransfer' added (Z316, Z317, sensitivity); 114 findings.
- 15 Dec: prior-work reading owed before submission: nothing in the local library; listed for the owner (for_owner.md), incl. four books cited unread.
- 15 Dec: stale-file audit closed: 84 pairs, 42 same, 34 refreshed, 2 kept, 5 not checkable, 1 false entry.
- 15 Dec: site_economy.py path fixed; reruns equal the stored file; audit tally 43 same / 4 not checkable.
- 15 Dec: paper 4.1 split into two paragraphs; the conclusion sentence moved back to the argument it closes.
- 15 Dec: paper 4.5: p-values of the Linear B hand / findspot vote quoted (p <= 0.01 all words, <= 0.04 words no list reaches; 200 shuffles).
- 15 Dec: paper 4.7: thinned-sign test quoted from one method (19% vs 8%, p 0.03, rule p<0.01, fails); Table 2 row; 34 tests.
- 15 Dec: paper 2.3 states what the fit of rho gives per layer (0.2 goods, 1 word classes); 'averaging can discard'.
- 15 Dec: macro audit done (one mismatch, fixed earlier); Table 1 unit-list row says its rate is for person or title.
- 15 Dec: paper 3.3: 'person' in the ledger read as person named by name or by office.
- 15 Dec: fourth cold referee read answered (notes/referee-paper-4.md): ledger keeps a clue that fails transfer (now stated); 47 of 157 at 80% are inputs (stated).
- 15 Dec: fourth referee read, open points closed (per-vote rate, counts in 4.2, usage clue in 4.1, SigLA statement).
- 15 Dec: seal comparison given matched-sample ranges (scribe_seal.json); Mycenae dropped from the corpora statement.
- 15 Dec: 3.3 states the unit of the calibration pairs (word per sample; cases and words given).
- 15 Dec: remaining referee-4 points checked (4.4 closing sentence, baseline in 3.2, three-places claim, grammar question, rho for document kinds).
- 15 Dec: referee-4 points 24 and 37 (abstract replay wording; sums as rankings in 5.4).
- 15 Dec: Table 2 row for the whole-corpus model corrected to its registered outcome (11 pass / 16 fail / 7 other).
- 15 Dec: Table 2 verdicts audited against registered outcomes; post hoc comparison in the single-tablet row disclosed.
- 15 Dec: state entry in CLAUDE.md brought up to date (18 pages, 34 tests: 11 / 16 / 7, four referee rounds).
- 15 Dec: add_artifact.py --replay HT88 re-tested after the evidence.py switches: round trip exact, report identical.
- 15 Dec: Z318 usage-clue rate transfer PARTLY (gaps 0.16 both ways; top bin 0.91 / 0.85); in 4.1 and Table 2 (35 tests: 11 / 16 / 8).
- 15 Dec: ledger without unit list, entry slot and usage: 118 of 157 stay at 80% (data/layout_clue_sensitivity.json); mid-line comment marker that hid three sentences fixed.
- 15 Dec: checker gains a test for text hidden behind a mid-line marker (25 of 25).
- 15 Dec: Z319 usage-clue rate transfer with the same class mix: still PARTLY (gaps 0.12 / 0.14).
- 15 Dec: section 4.1 proofread: usage clue described correctly (nearest-centroid ensemble, 42 labelled words); correction to the entry above: 116 (not 118) of 157 stay at 80%, 118 is the new total; both usage bins reported.
- 15 Dec: Z320 / Z321 (both LOWER): list- and usage-clue rates had been measured without the classes the clue cannot name; ledger rebuilt with the lower rates, 157 -> 150 words at 80% (one of the seven was a double-counted clue). Z322: calibration of combined clues and usage transfer repeated with every class; both hold. Unit-list fine rate 0.54 for words without a list vote.
- 15 Dec: Z323 (hand and findspot votes with transaction words among the targets: still above shuffled, rates 0.16-0.20, no better than a flat prior; Section 4.5 and Table 2 updated). Replay sentence on the source of new labels corrected from the data (11 of 34 from lists, not most). Paper rebuilt, 25 of 25.
- 15 Dec: Z324 (seed of the usage ensemble: 149 words hold in all 20 seeds, one word sits on a boundary; ledger now on 100,000 refits, 149 at 80%) and Z325 (usage rates, pairs and transfer with 20,000 refits per case: all verdicts stay). Sensitivity script co/ledger_sensitivity.py. Replays, site files and paper rebuilt, 25 of 25.
- 15 Dec: Z326 (a usage rate smooth in the vote share fails its Linear B gate: strongest votes 0.63 stated, 0.79 right; the table stays). add_artifact.py now marks moves that only pass a boundary of the rate table (44 of the 107 moves elsewhere in the 40 replays). Paper rebuilt, Table 2 with 36 tests.
- 15 Dec: Z327 (sampling error of the measured rates carried through the ledger): 137 of 149 words hold in 95% of draws, count 141-201. In the paper (Section 3.6, Methods) and as finding ratesampling.
- 15 Dec: Z328 (flat prior against Linear B's class mix: undecided on Linear B; Linear A 142 instead of 149 words; assumed anchor rate 0.80-0.95 costs at most one word). Paper Section 3.6 and Table 2, finding flatprior.
- 15 Dec: referee read of the whole draft; Z329 (people count + list vote overstated on Linear B: 0.97 stated, 0.74 right; with entry slot calibrated). Ledger gives such words the stronger clue only; 149 at 80% stays, 131 firm. Replays and sensitivity runs repeated; paper 28 of 28.
- 15 Dec: Z330 (frequency clue does not pass and leaves the ledger; people count calibrated with usage; its rate alone cannot be measured on Linear B). Ledger 567 rows, 149 at 80%, 131 firm (20,000 draws). Replays, sensitivity, findings, site files and paper redone.
- 15 Dec: Z331, the whole ledger on Linear B at Linear A's size: labels at 80%+ right 0.77 (0.88 stated), 0.75 (0.92) with rates from other words: FAILS. In the abstract, Section 4.1 and Table 2; 'calibrated' out of the working title. Paper 21 pages, 30 of 30. Next: Z332, tempering of the product.
- 15 Dec: Z332, one exponent on the product of the clues: holds with stored rates (0.85 right), fails with rates from other words (0.77); not adopted. Sensitivity: 135 of 149 Linear A words would stay, the 14 lost are all 'name'.
- 15 Dec: Z333 (rates pulled towards chance: fails, last repair tried) and Z334 (one tablet added to the ledger on Linear B: words on it +0.06 with stored rates, words elsewhere -0.03). Referee read of Sections 4-5. Paper 33 of 33. Next: Z335, gate of the usage clue inside the whole ledger on fresh cuts.
- 15 Dec: Z335/Z336, the admission gate inside the whole ledger: usage and list pass singly; unit list, entry slot, people count fail singly and pass as one block, so the ledger stays at 149. Paper Section 3.3, 4.1, Table 2.
- 15 Dec: referee read of the whole paper; Z337, the ledger holds as an order of words (0.76 against 0.59 shuffled), not inside the 80% group; add_artifact report now says why each word moved. Paper 4.1, 5.1, Fig. 3, Table 2.
- 15 Dec: add_artifact now recounts the results on hands, seals and the formula (analysis/artifact/questions.py), tried on a nodule, a roundel, an offering vessel and HT 88, also from plain records. Paper: departments figure rests on 52 tablets by 19 hands (was misstated as 74 by 22). Section 5.1, 5.2, Fig. 3, abstract.
- 15 Dec: audit of what each count in the paper is said to count: seven descriptions corrected, one serious (ranking of persons on Linear A, Section 4.3: 74% from person anchors alone, 26% only with non-person examples added).
- 15 Dec: independent read of the paper, 15 points accepted; Z338 (document-kind rule without answer-key words: findspot gain at Pylos no longer clear of zero), Z339 (Haghia Triada hands against shuffles p 0.055); ledger stamp so that results left behind by a later ledger fail the build.
- 15 Dec: add_artifact.py --paper: a new document now shows every number of the paper that it moves; gate with HT 88 passes (69 of 684 move without it, 0 after it is added back). Hands and goods computed exactly (goods_by_hand.py); ledger stamp written.
- 15 Dec: new finds can be typed as plain text: parser fixed (383 documents lost signs, now none), four kinds of object added back from typed records restore the store exactly; abstract shortened; whole draft read again.
- 15 Dec: commands recovered for twelve hand-run source files of the paper, all reproduce (analysis/handrun.py); Z340: the hand-goods association over all sites is weak (p 0.012; up to 0.048 with one hand left out; a first verdict on 10,000 draws was sampling error); Z341: joint search over meanings gives no gain on 200 splits (+0.5 points).
- 15 Dec: Z342: intervals of the findspot and hand gains corrected (tablets had been predicted from their own copies in the bootstrap); verdicts unchanged; the Pylos findspot gain comes from two rooms, half of the Pylos hand gain from Hand 21.
- 15 Dec: Z343: the gain from the scribal hand on Linear B remains on scribes who wrote two or more kinds of document (13.5 points at Pylos, 15.5 at Knossos), so it is not just an effect of attributions made with the series in view.
- 15 Dec: Z344: the contrast between Haghia Triada's scribes (0.06) and Mycenaean scribes remains when only Mycenaean scribes who wrote several kinds of document are used (Pylos 0.50, Knossos 0.33), so it is not an effect of attributions made by subject.
- 15 Dec: Z345: the contrast 'several writers per seal at Haghia Triada, one at Thebes' is withdrawn: the Thebes value used only nodules grouped by the editors; with all 59 nodules it lies within the Haghia Triada range. science-v3.tex still states it (owner).
- 15 Dec: Z346: the hand-goods contrast between Haghia Triada and the Mycenaean archives remains on tablets with 10+ different signs (0.07 against 0.53 and 0.58); at 20+ signs only four Haghia Triada pairs are left, too few to compare.
- 15 Dec: Z347: the hand-goods contrast is no effect of Haghia Triada's longer lists of goods: it remains with equal lists scored as equal, on single-class tablets and on mixed tablets.
- 15 Dec: referee read of the whole draft; Section 3.7 restructured around a table of the hand-goods checks; the 0.73 of Section 3.6 named as the rate of the pooled class.
- 15 Dec: with any one Haghia Triada scribe left out the hand-goods agreement stays between 0.04 and 0.09; Sections 4.1 to 4.3 broken into labelled paragraphs.
- 15 Dec: Z348: wrong attributions of hands at Haghia Triada are not excluded as the reason for the low hand-goods agreement (best estimate 0.90 of full likeness, interval 0.31 to 2.16, 0.39 needed); the result on departments is stated as conditional. Next: a check without hands.
- 15 Dec: Z349: without hands, goods were not kept apart by findspot at Haghia Triada as they were at Knossos; the Pylos contrast comes from one oil store and its central archive looks like Haghia Triada. The condition on the attributions stays.
- 15 Dec: Z350: no single Mycenaean scribe and no single kind of goods carries the hand-goods contrast; the new-artifact tool now also reports whether findspots keep to their goods.
- 15 Dec: referee read of the whole paper draft, five points fixed; Section 5.5 now says that hands for about 35 more drawn Haghia Triada tablets would settle the attributions if the estimate holds.
- 15 Dec: Z351: about half of the looser spelling matches between Linear A and Knossos names are chance; the ledger's 0.90 for them is too high (149 -> 129 words at 80% in a scratch rebuild). Z352 list part run; ledger and paper change once, after the usage rates and the whole-ledger check.
- 15 Dec: ledger and paper changed to the measured name-match rates (Z351) and to list and usage rates with uncertain known words (Z352): 149 -> 128 words at 80%. Whole-ledger check unchanged (0.77 right at 0.87 stated); the gain from adding one tablet on Linear B is now undecided; the order of words holds, but weaker (0.70 against 0.65 by chance).
- 15 Dec: referee round on paper.tex (15 points) answered: usage rate is a smooth curve (Z353), new words are matched with Knossos names by rule, object-type clue no longer fed to its own labelled words; still 128 words at 80%. Adding a tablet on Linear B now passes with the ledger's rates (+0.024), undecided with others. The gate table was cut off in the PDF and is now printed whole.
- 15 Dec: Z355: on Linear A, words spelled like Knossos names do not meet the unit-entry clue more often than chance (5 of 17 against 4.8, p 0.56; power at most 0.55), undecided; now stated in the paper. Paper state entry in CLAUDE.md rewritten; stale-file audit confirmed closed.
- 15 Dec: fresh clone rebuilds the paper with identical numbers; all 59 registered tests behind it had their rule committed before the result (analysis/key_order.py); Methods corrected on the one rule whose order cannot be shown; README explains how to add a find.
- 16 Dec: referee read of Sections 3 to 6: one interval that rounding had put on zero corrected (Z334, words elsewhere: 0.0002 to 0.0026); HT 88 recount taken over (109 of 888 numbers move).
- 16 Dec: add_artifact.py now reads records as people type them (ids with a space, PA3, small letters, damaged words) and says what it changed; quick test analysis/artifact/test_records.py; Table 4 widened.
- 16 Dec: figures of paper.tex checked at print size: own Fig. 2 (paper/fig_power.py), captions of Figs. 1, 2 and 4 corrected, Figs. 3 and 4 back in Section 5.
- 16 Dec: reference list of paper.tex checked entry by entry against public records; four citing sentences reworded; wrong note on Davis in the priors list corrected.
- 16 Dec: whole draft read front to back; KU-RO sums (4 of 12, 4 of 150 elsewhere) now stated, KU-RO counted as a word of known meaning, statement on the author's checking left to the owner.
- 16 Dec: Z356, the 168 documents outside GORILA left out together and added back: 122 of 123 labels at 80% unchanged, 5 new, no result changes; passage in Section 5.3; count of documents with text corrected to 1,711.
- 16 Dec: Z357, control for Z356 with 30 random sets of GORILA documents: 23 bring more evidence (27 required), so the later finds are not shown to be poorer; claim removed from the paper, control reported in Section 5.3.
- 16 Dec: recount with HT 88 left out: 112 of 920 numbers move, 0 after the round trip; nested replay taken out of the recount; checker 61 of 61.
- 16 Dec: outsider test of add_artifact.py from a fresh clone: works; input errors, near-miss names and unknown fields now explained; README and Section 5.1 updated.
- 16 Dec: Z358, known words left out one at a time: no single one carries the ledger (96.1% or more kept), the group of 13 later name matches does (83.6%); paper corrected on which words the list clue learns from.
- 16 Dec: add_artifact.py takes new and withdrawn identifications (--known, --without-known), checked against Z358; paper and README updated.
- 16 Dec: whole paper read as a referee; circular rate of the object-type clue stated plainly in 4.6, 4.7, Table 1, abstract and Discussion; introduction corrected.
- 16 Dec: Z359, hand and findspot improve the document kind and not the word class on Linear B (both fail, predictions hold); Section 4.6, Table 4, abstract and Discussion.
- 16 Dec: Z360/Z361, the hand and findspot add nothing to the signs when no kind in the archive is known (new Section 4.4); Z359 rerun without key words (Z359b, same verdicts); abstract rewritten and shortened.
- 16 Dec: Z362, about 20 of 103 tablets of known kind are enough for the hand to help on Linear B (two of three predictions fail); Section 4.4, 5.5, Table 4, abstract.
- 16 Dec: add_artifact.py accepts a subject known from outside the text, counts it against the number needed (Z362), moves nothing; Section 5.1 and README; HT 88 recount finished (112 of 1,028).
- 16 Dec: independent referee, twelve points confirmed and fixed; main one: a gain of the product over the strongest clue is not established on pooled classes (Z331's second half had not been printed).
- 16 Dec: no independent Linear B test of product against strongest clue exists (2 new key words at other sites); bound, words needed and the Linear A ledger with the strongest clue only (73 at 80%, no person) in 4.1.
- 16 Dec: paper reordered: failed single gates to 4.2, hand and findspot together (4.5, 4.6), table of gates and second update model to appendices.
- 16 Dec: 22 lists and the site's generator refreshed to the present ledger; four findings and the site's 'how sure' text corrected (local; not pushed).
- 16 Dec: full read of the reordered paper; new in 4.1: which clue combinations the Linear A labels rest on (0.83 right expected for that mix, 0.73 to 0.91, post hoc); abstract shortened.
- 16 Dec: wording pass over paper.tex (abstract nouns that act), 26 sentences; no number changed; 70 of 70 checks.
- 16 Dec: the paper and the tool tested in a fresh clone; one missing folder (data/_scratch) fixed, README completed.
- 16 Dec: the add-artifact tool tested on 36 faulty records; crashes and misreadings fixed, sign numbers (AB81) accepted.
- 16 Dec: the paper's number check tested with planted errors; gaps closed (small numbers, number words, exchanged macros); 76 checks.
- 16 Dec: all number macros read in place; one rounding rule; the ledger rebuilt from its rows and the paper's words (rates used now in the rows, definitions of the layout clues printed, one wrong sentence in Section 5.2 corrected); HT 88 recount 124 of 1,096; 79 checks.
- 16 Dec: Z363, Linear A's own animal and vessel signs counted: no departments stands (0.07 against 0.71 and 0.54), a weak tie of hand and goods at Haghia Triada is now shown (p 0.017); ten results and all worked examples rerun; two scripts broken by an edit of evidence.py repaired; 80 checks.
- 16 Dec: HT 88 recount 121 of 1,100; a check that no glossed goods sign is left out of the list; 81 checks.
- 16 Dec: seal and hand recomputed from the records: values hold; a misspelt hand on five Khania roundels repaired at the source; agreement formula stated in the paper; 82 checks.
- 16 Dec: name matches at Knossos recomputed from the corpora: counts hold once the rules are stated; 12 of 33 matches come from a lexicon and were never measured, now stated with a sensitivity run; 84 checks.
- 16 Dec: Z364, hand and findspot hold against a stronger reader of the signs (hand at both sites, findspot at Knossos); kinds and rule defined in the paper; 86 checks; the HT 88 recount now records which numbers it covered.
- 16 Dec: Z365, list votes for 'person' overstated with Linear A's mix of known words (0.32 right, 0.51 stated; 0.42 at equal share of persons); 56 of 59 persons stay at 80%; ledger unchanged; HT 88 recount restarted as pe44.
- 16 Dec: Z366, the usage rate by the class voted: person understated, religious overstated, mostly through class shares; no word leaves 80%; ledger unchanged; next Z367, clues as P(vote | class) with an explicit prior. HT 88 recount restarted as pe45.
- 16 Dec: Z367 (clues as likelihoods with explicit prior: lower log loss, labels at 80% still right 0.70) and Z368 (all clues beat the strongest clue with person and place pooled, not on five classes); both in Section 4.3, abstract and discussion.
- 16 Dec: Z369, whether a word opens its entry: no help, not entered; no further repairs of the 80% labels to be tried on the same key words.
- 16 Dec: Z370, Section 3.2 recomputed from the records: rates exact, gain from document kinds holds at both sites, but without word length only at Pylos; stated in the paper.
- 16 Dec: three known persons and places per class recomputed over 2,000 draws (0.77 Pylos, 0.85 Knossos); its conditions (no word length, equal starting odds) now stated in the paper.
- 16 Dec: rest of Section 3.2 recomputed (unregistered, started by mistake): thinned gain holds (6.3 points); four channels beat the best single one on the wide key only, not on the hand-made key. Stated in the paper.
- 16 Dec: results resting on the wide key checked on the hand-made key: averaging a word's uses holds (Z371), word classes at Linear A's size told from chance in only 49% of cuts (Z372). Recount tool now works on true copies; HT 88 recount restarted as pe46.
- 16 Dec: Sections 4.9, 4.10, 5.5 recomputed: formula order without the role defined by place (Z373: 15 texts, 47 pairs, none inverted); hidden sign values with ties shared (6.9 and 2.2); new identifications at Haghia Triada reach few words (best 17 of 304), the earlier '5 anchors reach half' counted known words.
- 16 Dec: Sections 4.8 and 4.11 recomputed: kinds of signs on equal terms show no difference between statements and rule (Z374); Pylos's provinces come only through three district lists (Z375); 80 known words are needed for a language family with one to ten candidates (Z376).
- 16 Dec: Section 4.7 recomputed: with a longer search ties through shared words pass at neither palace (Z379; loss at Knossos), and help at Pylos only through 19 frequent words; joint search with 90% hidden gains 1.4 points but only to the commonest class (Z378).
- 16 Dec: no figure of the paper uses the ties by shared words and rooms any more (Z380): all outcomes stand; the one transfer of position tables that seemed to work (hand-made key, Pylos to Knossos) is not shown once an interval is given.
- 16 Dec: Section 5.4: the advice to trust words that gain a clue from a list or a count is withdrawn (Z381: gain clear of zero only with the ledger's own rates; newly at 80% 0.78 right against 0.87 stated); it holds for names against terms.
- 16 Dec: the Linear A ledger in the likelihood form with equal class odds (Z382): 122 of 128 words at 80% stay, none changes class; the number at 80% runs from 116 to 177 with the form; 111 words hold in every form.
- 16 Dec: referee read after Z382: wording of 3.7 and the discussion; 60 of the 65 words of the shorter list hold in every form of the ledger.
- 16 Dec: all reruns of stored reports compared; formula-order counts corrected (12 texts, three added); hands question needs 1.5 to 1.7 times the 70 drawn tablets with a hand.
- 19 Dec: referee read of the whole built paper (wording: abstract nouns acting, ~25 sentences); Section 3.6 explains 129 vs 128; HT 88 recount rerun (pe48). Checker 96/96.
- 19 Dec: HT 88 recount taken in (144 of 1,367 paper numbers move; round trip exact); abstract, Appendix B and table wording. Checker 96/96.
- 19 Dec: referee round 6 (cold read): 15 points checked; 13 led to fixes, among them the words that hold in all five forms (96, data/forms_all.json). Checker 97/97.
- 19 Dec: HT 88 recount after referee round 6: 146 of 1,374 numbers move; round trip exact. Checker 97/97.
- 19 Dec: referee round 7 (consistency): 8 points fixed; Table 5 21/34/20; check 97/97; HT 88 recount pe51 started.
- 19 Dec: HT 88 recount after referee round 7: 148 of 1,377 numbers move; round trip exact. Checker 97/97.
- 19 Dec: round-7 follow-up: product vs strongest clue stated per z331 key (both comparisons registered). Check 97/97.
- 19 Dec: Table 5 verdicts set to the outcomes their keys name (7 rows, statistics paragraph); 22 pass, 30 fail, 23 other. Check 97/97.
- 19 Dec: outside-sources research report; Z383 (Pre-Greek skeletons vs Linear A) NO SIGNAL, uninformative (known answer underpowered); Z384 (exact syllables) registered and running.
- 19 Dec: Z384 (exact syllables) NO SIGNAL, uninformative: known answer 66% (line 80%); Linear A 7 matches vs 3.2 (p 0.07), PA-I-TO among them.
- 20 Dec: Z385 (all candidate families at once, Bayes factors): known answer safe but powerless (Greek supported in 1% of Linear B draws); all families undecided at r 0.5; if every published meaning were right, Anatolian and Hurrian would be excluded as close relatives.
- 20 Dec: Z386 (Z385 with Urartian eCUT and ETP Etruscan from Larth): nothing changes at r 0.5 (all undecided); Hurro-Urartian no longer excluded at r 1.0 under the max rule (Urartian 0.17); pooled per family, Anatolian is excluded even at r 0.5 (secondary).
- 25 Dec: Z387-Z394 (six imagined decipherments from existing evidence, each tested at its weakest step): names, vessel words, word shapes and the combination work on known scripts and support no family for Linear A; dedication roles and the snowball fail on known scripts. Nearest misses: Akkadian vessel names (p 0.03, rests on SU-PU), Sumerian names (short words only). Report: reports/How Linear A could be read.md.
- 25 Dec: Z395-Z396 (HT 31 vessel words against the full Chicago Assyrian Dictionary and Ugaritic): the Semitic match holds against chance and against Linear B's vessel names (all Semitic p 0.001), survives four of five challenges, not replicated on other words beside vessel signs. Read as shared trade names, not descent. Report: reports/Vessel words and the Akkadian lead.md.
- 26 Dec: Z397-Z399 (words before goods signs against Semitic goods names): none passes; the near misses, spices and wine, are rejected (vague plant entries; no single Semitic language and Greek as good). Weak negative, since the method fails on Linear B when names are mixed in. Report: reports/Trade goods words and Semitic.md.

## 26 Dec 2026: Phaistos Disc with Davis's own 45 values (plan committed first, e2270259; `analysis/disc_davis49.py`, data/disc_davis49.json)
- Values from Table 49 of Davis (ABSA, online 2 Dec 2026, open access), derived by aligning his Table 51 with our Disc text: 241 of 241 signs, one value per sign, all 115 pairs equal to his Table 50.
- Check: 106 of his 115 pairs occur in our corpus (he reports 108; TI-I and QI-TU are not in ours). Recounted independently.
- T1 fit: relabelled Discs (15 shape values on random signs, up to 4 given up, as he did) reach 106 at the median (95%: 102-110, max 113); 2,893 of 5,000 do as well as his values. Our own fit of the real Disc averages 108.9, p 0.11. Not passed. With no shape value given up: 100.4 against a median of 97, p 0.16.
- T2 trios p 0.51 and T3 place in the word p 0.32: not passed, and uninformative (hidden Linear A texts pass only 23% and 30% of the time at p < 0.05).
- Power of T1: 70% of hidden Linear A texts and 13% of Knossos Greek texts pass at p < 0.05, with all 15 anchors right; fewer right anchors mean less power. So: no support for the shape matches beyond fitting, not a refutation.
- Corrects the 8 Dec remark that none of 2,000 fits reached 108: those kept all 14 shape values and used a weaker search.
- 26 Dec: Disc power (plan 51909e36; `analysis/disc_power.py`, data/disc_power.json): hidden Linear A texts of the Disc's size are recognised 89% of the time with 15 right shape matches kept fixed, 55% with 12, 27% with 9; Greek 19%; none right 2%. The Disc with Davis's 15 starting matches: p 0.17 at the same settings (data/disc_power_disc.json). Prior work: Belhassen (Zenodo 25138680, 13 Dec 2026) already has the random-match control (p 0.10) and free fits of 112-115; Šimerda (Zenodo 24910158) has the permuted matches. New here: the recognition rate by number of right matches. Preprint draft, local only: preprints/disc-power/.
