# Linear A Atlas — working notes for Claude

## Goal
Build the deepest linked dataset on Linear A (and later the Phaistos Disc): every object, word, seal,
scribe, findspot and paper connected, with every claim tested against a control.
The site (GitHub Pages, repo `correll/linear-a-atlas`) is the public face; `data/*.json` is the product.

## Owner's working hypotheses (test, don't assume)
- H-a: Linear A and Linear B are unrelated beyond reused sign shapes. (Under pressure: Linear B sound
  values work on Linear A in our own tests; signs with the same LB consonant keep the same company in LA
  (p .004; SigLA p .0003; but leans on R/N/W and is unclear in site halves, so status open). The *languages* differ: endings, vowels, I- prefix, no copy-vowel spelling.)
- H-b: Words carry locally different meanings.
- H-c: Seal series are chains of provenance.

## Rules
- Every result gets a control (shuffled sign values, shuffled sites, Linear B run of the same test) and
  goes into `data/findings.json` with status holds / against / open / correction.
- Never publish copyrighted text: no abstracts, no passages, no images in the repo. Link instead.
  Profiles and summaries are generated from computed features or written fresh.
- Never bypass bot checks or CAPTCHAs; list those sources for the owner.
- PDFs and full texts stay local: `~/Downloads/linear-a-papers/` on the Mac, `/home/claude/lit/texts/` in the cloud.

## Five research directions (work through in order)
Status: [ ] not started · [~] in progress · [x] first pass done

1. [x] **Scattered-bilingual anchor lexicon.** Gather Minoan words preserved by others and test each
   source against Linear A with shuffled-value controls:
   Minoan personal and place names in Linear B at Knossos (DAMOS); Cretan place and god names
   (Dikte, Diktynna, Britomartis, Ida, -nth-/-ss- names; Pleiades); Hesychius' Cretan glosses;
   Egyptian Keftiu names and the Rekhmire Keftiu goods; Eteocretan (Praisos, Dreros);
   Mari "Kaptara" goods; Ugaritic Kothar-wa-Khasis of Kaphtor; Odyssey 19 on Crete's languages.
   Output: `data/anchors.json`, `data/anchor_tests.json`, findings, hypothesis-graph nodes.
2. [x] **Semantic geomapping.** Same map for Linear A words, later place names, cult sites, Linear B
   Knossos place names and the transaction network. Test distance, not just resemblance: is a look-alike
   closer to its namesake than chance? Output: `data/geo_tests.json`, map layer.
3. [x] **Multimodal word roles.** Predict where each word turns up from place, goods, seal, scribe, size,
   date and (later) sign shapes / clay. Place-driven → name; goods-driven → commodity/transaction term;
   seal/office-driven → title. Output: `data/word_roles2.json`.
4. [x] **Statistics the field asks for.** Replicate Davis-style syllabotactic tests with stricter nulls;
   test verb-first order beyond the libation formula; power analysis: how many new texts, from which kind
   of site, would make each test decisive ("where to dig"). Output: `data/power.json`.
5. [x] **Joint Linear A / Cretan Hieroglyphic / Phaistos Disc model.** Davis: same language. Test with a
   controlled sign-homomorph model; remember our result that Disc "fits" alone are not diagnostic.

6. [x] **Grow the corpus from the literature.** (8 Dec: the missing documents hold no sign groups except KN Zg 57/58, readings forthcoming, and PO Zg 1; see `data/missing_docs.json`.) Databases (GORILA-based: lineara.xyz, SigLA, pyaegean)
   miss documents published later or only cited in papers (e.g. PO Zg 1, THE Zb 14, SY Zb 9, PK Za 2,
   HT We 1019–1021, the 2024 Knossos ivory sceptre with ~119 signs). Scan every full text for cited IDs not in
   the corpus (`/home/claude/lit/missing_scan.py`), then take readings from the publishing papers
   (Kadmos, Ariadne, SMEA, BSA, AURA) and add them with source and status. Output: `data/missing_docs.json`,
   later `data/objects_added.json`.

7. [~] **Linear B / Greek as a test bed for every method.** Run each Linear A method on Linear B (and the
   Cypriot syllabary) where answers are known, before trusting it on Linear A. Done: role rules, prefixes,
   suffixes, endings, sign company, vowel agreement, scribe sharing, slot shifts, ligature spread; 8 Dec: word
   kinds (roles3_lb), vocabulary bench, goods and role lexicons, Greek -o adaptation (Pylos), final-e endings,
   endings vs role (Greek case endings undetectable at Linear A's size), vowel positions (Knossos, Cypriot).
   Output: `data/structure_compare.json` (Statistics page table).

## To-do (owner, 8 Dec morning; keep updated, tick when done)
Owner's three standing tasks, worked on independently:
- [ ] **A. Import all published vocabulary proposals and run them through the test bench.**
  - [~] (8 Dec: 120 rows from Younger's lexicon and 13 other sources in `analysis/proposals.py`; Younger's misctexts/religioustexts pages blocked to the fetch tool (robots) — try the browser; still to add: Davis 2026 chapters, Duhoux, Best, Owens, Palmer, Georgiev, Nagy, fringe proposals as a negative control) Harvest word → meaning proposals from every paper in `~/Downloads/linear-a-papers` and the literature
        list (Younger's online lexicon, Davis 2014/2026, Salgarella 2025, Facchetti, Duhoux, Valério, Finkelberg,
        Gordon's Semitic list, Best, Owens, Uchitel, Schrijver, Thomas, Neumann, Palmer, Georgiev). Record word,
        gloss (paraphrased), kind implied, author, year, page; no quoted text.
  - [x] (8 Dec: `vocab_bench.py` + `proposals_verdicts.py`; 'heading' category added; transaction rule counts the whole heading) Map each gloss to a testable prediction (kind, slot, arithmetic, place, goods) and run `vocab_bench.py`
        per author and per proposal, with the meanings-shuffled and frequency-matched nulls (10,000 draws).
  - [x] (8 Dec: pyaegean tokenises single-sign words such as TE as logograms, so they are under signs, not words; KU-DO-NI is not attested in the Linear A corpus — it is the Linear B form ku-do-ni-ja; meaning_check facts now cover every bench entry.) Add missing well-known items.
  - [~] Re-examine the bench misses: KI-RO stands inside lists after an entry's quantity (a sub-amount the rules do not encode) — needs a rule fixed in advance and tested on Linear B (o-pe-ro); SU-KI-RI-TA has one use (Phaistos, within 30 km of Sybrita): too rare to judge; I-DA's 5 uses are all farther than 30 km from Mount Ida.
- [ ] **B. Turn the list of kinds into a network (relations after 'kind'; test each on Linear B first).**
  - [x] (8 Dec, finding `network`: 1,787 links; heading kind NOT predictable from entry kinds on Linear B) Belongs-to: heading → entries → total on each document (persons/goods under a place, office or person).
  - [x] (8 Dec: works on Linear B, 20 of 31 bases are places; Linear A has 1 pair) Derivation: X / X-JA (place → 'of that place') pairs, checked against geography; Linear B -i-jo/-i-ja control.
  - [~] Finer classes inside a kind: the recurring sibling sets are the fixed lists of finding `wordnet`; goods-based classes are not learnable (finding `goodslexicon`). Open: heading-defined groups of persons once more lists are read.
  - [~] Opposites and variants: KU-RO vs KI-RO is covered by finding `kiro`; spelling variants by `spellvariants`/`variants`. (8 Dec: a 'sub-amount' rule — after a quantity and followed by one — does not single out KI-RO, 0.44 vs 0.30 for similar words; Linear B o-pe-ro 0.16 vs 0.00.)
  - [x] (8 Dec, `frames.py`: frames do not identify meaning classes even inside Linear B, 36% vs 24%, p 0.27; descriptive frames kept) Argument frames for transaction words (what stands before and after A-DU, U-MI-NA-SI, KI-RO …).
  - [~] (8 Dec: `prosopography.py`; names stay at their site, 8 cross sites) Same person across documents (prosopography); seals link checked: HT–Zakros is the top pair for both names (4) and rings (3), but expected by archive size.
  - [~] Output `data/word_network.json` (done); site view and relation facts still to do — only derivation has a Linear B hit rate worth showing.
- [ ] **C. Housekeeping.** findings.json must be refreshed (`findings_add.py`) after every finding edit; word-kind
      models use the -RE/-RU ending, so ending tests must not reuse those kinds; graph lacks single-sign words.

## Data and pipeline
- Corpora: `pyaegean` (`aegean.load('lineara'|'damos'|'sigla')`), lineara.xyz repo clone
  (`/home/claude/dl/lineara/repo`), DBAS Haghia Triada seals (`/home/claude/dl/dbas`).
- Analysis outputs: `/home/claude/work`, `/home/claude/work/enrich`; site build: `analysis/*.py`.
- Literature: `analysis/literature_build.py` (OpenAlex harvest in `/home/claude/lit/openalex.json`).
- The cloud container has no general network. The Mac's built-in browser does: fetch same-origin and
  trigger a download (lands in `~/Downloads`), then `device_stage_files` into the container.
  The owner's browser has institutional access to Cambridge Core and De Gruyter (throttle: ≤1 request
  per few seconds; HTTP 202 means slow down).
- Working copy (owner, 8 Dec): work directly in `~/Downloads/linear-a-atlas` on the Mac through `device_bash`
  (`~/mnt/Downloads/linear-a-atlas` in that shell); no bundles, no file cards. Python env: `~/venv` (uv; pyaegean
  0.80.0, numpy 2.5.3, scipy, networkx, pandas) — recreate with `uv venv -p 3.12 ~/venv` + `uv pip install` if the
  session is new. Scripts read the repository root from `ATLAS_ROOT` (default `/home/claude/linear-a-atlas`), so run
  `export ATLAS_ROOT=$PWD` first. device_bash calls stop after 45 s and background jobs die when the call ends: vectorise, or split long jobs into chunks that save partial results. Commit
  there; the owner runs `git push`.
- Site check: local server on port 8765 + Playwright (d3 from `/tmp/d3pkg`).

## Progress log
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
