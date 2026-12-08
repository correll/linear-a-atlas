# Research directions 1-7 and the 8 Dec to-do list (moved from CLAUDE.md; all first passes done)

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

