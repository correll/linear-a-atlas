# What changed tonight (9 Dec, 00:00-02:10 local) — for the owner
1. New core result: Minoan scribes kept no commodity departments (HT kappa 0.06 vs Knossos 0.71, Pylos 0.54, single
   Mycenaean offices 0.35/0.47); every HT hand a generalist; lists mix goods; same heading, different goods; 11 words
   written by 3+ hands (Knossos 0.8, Pylos 4.2); with one person-labeller for both scripts 5-6 of them are persons
   (Knossos 0.23, Pylos 1.55; 2-3 vs 0.13/0.61 at a stricter threshold). The earlier '7 persons' used Linear A
   labels that lean on published anchors and was withdrawn. Specialists were the seal-holders (seal vs mark family 0.77), and against the
   one Mycenaean sealing deposit that names its seals (Thebes) Minoan seals are tied to content more strongly (0.46
   matched vs 0.20). Khania, without its largest hand, looks like a Mycenaean office (0.52); Zakros too small: the
   scribal finding is Haghia Triada's (survives without its largest hand, 0.07 vs 0.54-0.56, and without hand
   attributions, word-linked tablets 0.14 vs 0.43-0.60). Withdrawn: 'the mark family follows the seal, not the scribe'.
2. Answerability map (re-run 11:10Z, 100 draws, own streams): grammar answerable at Linear A's size (100%), word classes nearly (79%); departments from 1/4 of it;
   polities 2x, provinces 4x+ more text needed. Combined channels beat single ones on blind Linear B (0.41-0.44 vs 0.33).
3. Grammar re-done with the matched design (Table S2, Fig. 3): prefix/suffix balance 0.94 vs 0.42; endings unlike
   Greek (0.15 vs 0.83), beginnings closer (0.65 vs 0.80).
   Stress-tested 09:20Z: ending gap 0.69 (95% lower bound 0.40) over signs, any sign set, any sign left out, in
   accounts and formulae alike; the prefix balance comes from the accounts (1.12 vs 0.39); formula words begin
   with different signs than account words (0.24 vs 0.66, not a size or repeated-word effect).
   Third script (12:20Z): the ending test separates Cypriot Greek from Eteocypriot from 75 word types once the
   dead -e spelling is aligned (fails as written); Linear A is not a dead-vowel spelling (ending entropy -0.24 vs
   -1.96). Table S3; Discussion cites it as the method's transfer.
4. Negative and corrected: site ties (artefact of mislabelled Zakros tablets), distance decay, dialects, archive
   composition, provinces without lists — all logged as 'against'.
5. Draft: paper/science-v3.tex/.pdf (11 pp), Tables S1/S2 and number checker generated from data; v2 untouched.
Decisions for you: the storyline; whether the grammar counts as literature-derived; whether to scope the title to
Haghia Triada (wording drafted under Open).

# Paper v3 outline (draft, 9 Dec 2026 night) — for the owner's decision

Criteria (owner): linguistic AND archaeological impact; new, generally applicable method; no literature-derived findings.

## Working title
Reading an undeciphered archive against a deciphered one: Minoan scribes, seal-holders and grammar

## One-paragraph pitch
Undeciphered record systems are usually studied one technique at a time. We treat an archive as a graph of documents,
words, signs, hands, seals, findspots and goods, and ask each question of it only after asking the same question of a
deciphered sister archive cut to exactly the same size and shape. Applied to Linear A against Linear B, this shows
(i) which questions the surviving Minoan text can and cannot answer, (ii) that Minoan administration was not organised
in commodity departments as Mycenaean palaces were — its specialists were the seal-holders — and (iii) that the
Minoan language built words with prefixes as well as suffixes, unlike Greek.

## Results (each with its matched known-answer control)
1. Answerability map (data/answerability.json, fig: power vs text size)
   - grammar type 95%, word classes 90% at Linear A's size; same-state vs different-state 30% (76% at 2x, 100% at 4x);
     provinces 20% (60% at 4x, only through district lists); language family needs ~40 terms of known meaning.
   - calibrated integration: combined channels beat every single channel on Linear B (balanced accuracy 0.41 vs 0.33,
     p 0.01); equal weighting can hurt (polity: words AUC 0.64, + signs/goods 0.57) -> weights from the known answer.
2. Archaeology: no commodity departments (finding 'specialisation', fig paper/fig_spec.pdf)
   - hand–commodity kappa HT 0.06 vs Knossos 0.71, Pylos 0.54, single offices (Pylos Room 8 0.35, Knossos I3 0.47);
     KH 0.03 / ZA -0.08 point the same way but cannot be told from one Mycenaean office (dominated by one hand);
     every HT hand a generalist; lists mix goods; same heading, different goods; 7 persons by 3+ hands (Knossos 0); single-commodity tablets same; rooms same (HT -0.01 vs
     Knossos 0.38, Pylos 0.23); ~75% attribution noise needed; HT at most ~1/4 of Knossos's departmentalisation.
   - specialisation sits in sealing: seal vs mark family kappa 0.76 (771 nodules, 49 seals).
   - negative results that the power analysis predicts: site ties, distance decay, borders (sitechannels, distancedecay).
3. Linguistics
   - grammar profile from exhaustive scans (sign position, affix inventory, ending entropy, vowel position) with Linear B
     and the Cypriot Greek / Eteocypriot pair as controls. [check owner's literature rule: the scans are ours, but
     prefixing has been proposed before]
   - usage-based word classes with literature-free anchors (data/litfree.json: LOO 63% vs 53%).

## Figures
1. Archive graph and the matched-control design (schematic).
2. Answerability map.
3. Scribes, rooms and seals (fig_spec).
4. Grammar profile (fig2 of v2).

## Open
- Owner decision (drafted 12:35Z, NOT applied): length against Science's Research Article limits (science.org
  information for authors: main text <= 3,000 words, abstract ideally <= 125 words, 3-5 display items with brief
  legends, about 50 references, Materials and Methods in the supplement; one-sentence summary <= 150 characters and
  title <= 135 characters per the revised-article instructions). v3 now: main text 2,415 words (Introduction 223,
  Results 1,630, Discussion 562) - fits; 3 figures, 8 references, title 102 characters - fit; abstract 181 words -
  cut ~56; one-sentence summary 370 characters - cut to 150; Methods 701 words - move to the supplement.
  Draft one-sentence summaries (<= 150 characters):
    a) "Agentic coding and Monte Carlo tests against Mycenaean archives show Minoan scribes kept no commodity departments." (114)
    b) "An AI agent built a knowledge graph of the Minoan archives and, testing it against Mycenaean ones, found no scribal departments." (128)
    c) "A knowledge graph built by agentic coding, tested against Mycenaean archives, shows how Minoan administration and language worked." (130)
  Draft 118-word abstract: "Undeciphered record systems are usually studied one technique at a time, without knowing
  what their small corpora can reveal. Using agentic coding, we assembled the Minoan archives in Linear A into a
  geospatial semantic knowledge graph of texts, scribes, seals, findspots and goods, and tested every hypothesis by
  Monte Carlo against the deciphered Mycenaean archives in Linear B, cut to the same size and shape. This
  answerability map shows that grammar and administrative organisation are within reach of the surviving text, but
  political geography is not. At Haghia Triada, the largest Minoan archive, scribes kept no commodity departments,
  unlike Mycenaean scribes, while seal-holders did specialise. Under the same control, the earlier proposal that Minoan
  built words with prefixes as well as suffixes holds."
- Owner decision (drafted 09:08Z, NOT applied): scope the scribal claim to Haghia Triada. The office test
  (data/office_test.json) shows Khania looks like a Mycenaean office with a chief scribe, and Zakros is too small, so
  the evidence for "no commodity departments" is Haghia Triada's alone. Proposed wording:
  - Title: "At Haghia Triada, Minoan scribes kept no commodity departments: reading an undeciphered archive against a
    deciphered one" (or keep the current title and add "at Haghia Triada" to the subtitle).
  - Section heading and Fig. 2 title: "Haghia Triada's scribes kept no commodity departments".
  - Abstract: "...that the scribes of Haghia Triada, the largest Minoan archive, unlike Mycenaean ones, kept no
    commodity departments, while a smaller Minoan archive (Khania) may have been organised like a Mycenaean office..."
  - Discussion: replace "The Minoan centres that preceded them ... did not. Their scribes recorded every kind of good"
    with "The largest Minoan archive that preceded them on the same island, at Haghia Triada, ... did not; Khania may
    have, with one generalist scribe and a second who wrote only of spices. At Haghia Triada the scribes recorded every
    kind of good".
- Owner: confirm the storyline. (Grammar: answered 07:46 local - prefixes are a known proposal, Duhoux 1978 and Davis 2014/2026; v3 now presents the result as a matched-control confirmation, credited.)
- Specialist co-author (Aegean administration / sealing) to check hand attributions and the nodule mark families.

## Status (06:15Z)
Draft paper/science-v3.tex (10 pp) with Fig. 1 (answerability + channels), Fig. 2 (fig_spec), Fig. 3 (grammar),
Table S1 (paper/table_spec.py), number checker paper/check_v3.py (20/20).
