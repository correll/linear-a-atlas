# Linear A Atlas — working notes for Claude

## Goal
Understand Linear A as far as the evidence allows, and show exactly how far that is.
The method (owner, 8 Dec 2026): treat the vocabulary as a **constraint optimisation problem**. Every word gets a
meaning (or "unknown"); statistical, graph, geographical, cultural and related-language evidence are constraints;
the best assignments are searched for, and every artifact is scored on whether its reading makes sense.
The site (GitHub Pages, repo `correll/linear-a-atlas`) is the public face; `data/*.json` is the product.

## Main result must combine language and archaeology (owner, 9 Dec 2026, 07:35 local)
The owner agreed that v3's two parallel results (scribes/seals; prefixes/endings) should become ONE combined result.
Working claim to test, not yet established: in Minoan Crete the written language was organised by seals and by the
kind of document, not by scribes and commodities as in Mycenaean Greece. Test it as one analysis on the knowledge
graph: for pairs of documents, linguistic similarity (shared content words, shared word-initial / word-final signs)
explained by archaeological links (same scribe, same findspot, same goods; within Linear A also same site, same object
type, same seal), by regression on pairs with node-label permutations, run identically on Linear A and on Linear B
matched to Linear A's hand profile (Thebes nodules for the seal layer). Reframe the paper around it only if it holds;
if it does not, say so and keep the parallel results.
Outcome (9 Dec): the claim as phrased fails (language follows the scribe in both scripts; languagebylayer, against).
What holds is narrower: no commodity departments; seals carry several writers at HT but not at Thebes; drawings back
the HT hands; weaker word-form sharing by HT scribes rests on goods and common signs (word_form_scribe).

## Paper criteria (owner, 8 Dec 2026, 23:56)
Science only if (1) the impact is linguistic AND archaeological, and (2) the method is new and generally applicable.
Working frame: **calibrated evidence integration over an archive graph** — every channel (text statistics, network,
geography of findspots, cultural/object context, transfer from a known-answer script) yields likelihoods learned on a
deciphered archive (Linear B; second test bed Cypriot Greek/Eteocypriot), combined with shrinkage and a calibrated
stacker, gated by blind calibration, scrambled corpora and permutations. Must show: the combination beats every
single channel on known answers (data/channel_ablation.json; first run: balanced accuracy all 0.41 vs best single
0.33 on Linear B, 0.75 vs 0.50 on Linear A's 19 literature-free anchors). Outputs needed for impact:
- linguistic: a calibrated Minoan lexicon of word classes + grammar (affix functions) from the integrated model;
- archaeological: what Neopalatial archives administered (persons vs goods vs places; territorial reach of HT;
  shared administrative terms vs local personnel across centres), each with known-answer checks on Linear B states.
No literature-derived findings in the paper.

## P7 results, night of 8-9 Dec (what the integrated tests gave)
- Site-to-site text ties (N2): none beyond chance; Linear B archives the same -> polity mapping from shared
  vocabulary is not possible even on a deciphered corpus (sitechannels, against).
- Dialect geography (dialect_geo): Linear A east-Crete spelling split p 0.01, but Linear B archives vary as much ->
  cannot separate dialect from scribal habit.
- Name-language map of Knossos D series (name_lang AUC 0.89; minoan_names_map): no regional difference; 'collectors
  have Greek names' p 0.08 after merging inflections -> not robust. Cross-script name geography p 0.99.
- Pylos provinces from the archive graph (territory_py): recovered (94%) only through the canonical district lists;
  without them no channel or combination recovers them.
- Channel ablation (channel_ablation): combined beats every single channel on Linear B in balanced accuracy
  (0.41 vs 0.33, paired bootstrap p 0.01); on Linear A 0.75 vs 0.50 (19 anchors, p 0.37).
- Archive composition (archive_composition): leave-one-archive-out on Linear B fails (error 0.37; label-shift EM
  worse) -> what an archive administered cannot yet be read off the classifier.
- **Specialisation (finding 'specialisation', holds)**: Minoan hands (HT, KH, ZA) and HT rooms show no commodity
  departments (kappa 0.06 / 0.03 / -0.11 vs Knossos 0.5-0.75, Pylos 0.55-0.59, Thebes 0.94-0.99, all matched to the
  Minoan hand profile; single-commodity tablets same; ~75% attribution noise needed); HT hands share people like
  Knossos hands (+0.05 vs +0.03) but not terms (+0.06 vs +0.47) -> person-centred vs commodity-centred administration.
  Caveat (05:45Z): KH and ZA (2-6 hands) are NOT distinguishable from a single Mycenaean office led by a generalist
  chief scribe (PY Room 8 matched to KH 0.02); HT (15 hands) is the decisive case. Single-office controls at HT's
  profile (PY Room 8 0.35, KN I3 0.47) hold; seal vs mark family at HT kappa 0.76 (specialists = seal-holders).
  More controls (05:50Z): every HT hand a generalist (no chief scribe); Minoan lists mix goods (1.8 vs 1.2 classes,
  matched by entries); same heading, different goods (0.01 vs 0.60); RCT also departmentalised (0.37).
  Figure: paper/fig_spec.py. Polity power: only shared words carry state signal (AUC 0.64); signs and goods are
  script/economy-wide and dilute it -> integration must be weighted by known-answer calibration, not equal.
- Paper v3 draft (paper/science-v3.tex/.pdf, 8 pp; v2 kept): answerability map (paper/fig_answer.pdf, incl.
  'departments' detectable from 1/4 of Linear A's text), specialisation + seal-holders (fig_spec), grammar (fig2).
  Table S1 (paper/table_spec.py) and number checker (paper/check_v3.py, 16/16) generated from data; refs
  Palaima 1987/1990 and Tomas 2001 verified and credited.
  Grammar now matched too (06:45Z): data/affix_matched.json + data/grammar_matched.json, Table S2 (paper/table_affix.py):
  prefix/suffix balance LA 0.94 (accounts 1.14) vs LB 0.42 (0.28-0.58); ending entropy -0.01 vs -1.05; e/o last:first
  3.1 vs 1.8; positional propensity rho with Knossos: endings 0.15 vs Pylos 0.83, beginnings 0.65 vs 0.80.
  07:55Z: answerability per archive (grammar 0.85-1.0, classes 0.6-1.0); Linear A word classes softened in v3 (19
  literature-free anchors); scribe result also holds on page-like tablets and HT's seven commodity classes; seals vs
  shuffled seals p 0.002; language question needs ~40 meaning-known words. Checker 24/24.
  08:20Z: attribution checked on both sides (HT 76/146 attributed, same goods mix unattributed; Linear B plain numeric
  hands KN 0.76 / PY 0.54); all folded into specialisation.py; Table S1 22 rows.
  09:40Z: new controls. Thebes Wu seals (the one Linear B deposit naming seal, scribe and goods): seal->goods 0.20,
  equal to scribes on the same nodules; HT seals at Thebes's seal profile 0.46, Thebes below 93-98% (sealcontrol).
  'Mark family follows the seal, not the scribe' WITHDRAWN (HT nodule hands write one mark each). Office test:
  without its largest hand Khania keeps goods by hand (0.52, p 0.02) like a Mycenaean office; HT 0.07 vs offices
  0.54-0.56 (officetest) -> the scribal finding is Haghia Triada's; scoped title drafted, owner decides. Desk test
  without hands: word-linked HT tablets 0.14 vs 0.43-0.60 (desktest). Grammar: endings gap 0.69 (CI low 0.40),
  holds in accounts and formulae; prefix balance from the accounts (1.12 vs 0.39); formula words begin differently
  (genrecheck); genre x region open (genregeo). Checker 32/32; 89 findings.
  Awaiting the owner's go on the storyline (notes/paper-v3-outline.md) and on whether the grammar counts as
  literature-derived. Names-in-Greek-dress and Hattic discussion dropped from v3 (literature-derived).
Candidate frame: an **answerability map** — for each question about the Minoans (language family, word classes,
grammar type, polities, territory, dialects, archive composition), the known-answer pipeline on Linear B subsampled
to 1x, 2x, 4x ... Linear A's size gives the text needed for 80% power; compare with what exists. General (any
undeciphered corpus) and archaeologically actionable (how much new text, from where, would settle which question).

## North star for the paper (owner, 8 Dec 2026, 23:36): an integrated finding
A single-technique result (a statistic of characters) is a specialist-journal finding. The target is a finding that
only the **combination** of statistics, geography, cultural priors and graph networks can produce, and that beats
every single-technique baseline on a known-answer test. Working question:
**How was Neopalatial Crete organised — one Knossos-centred administration or several regional polities — and where
were the places its texts name?** This is a live debate in Aegean archaeology (Knossian hegemony vs independent
palatial centres; Schoep, Hallager's Knossian replica rings, Bennet's Knossos Linear B geography), so a result
matters outside script studies.
Evidence channels (each alone is what the field does now):
- **S statistics of the texts**: shared words, names, terms; accounting conventions (totals rules, fractions,
  local signs, tablet formats); word kinds from the calibrated store.
- **G geography**: findspot coordinates, distances, routes, distance decay; place-name anchors (PA-I-TO, SU-KI-RI-TA,
  I-DA, A-DI-KI-TE, RI-KA-TA ...); later Cretan toponyms (Pleiades).
- **C cultural priors**: site archaeology (data/site_context.json: palaces, villas, sanctuaries, production,
  destruction horizons), goods per site, seal practice, Knossian 'replica' sealing rings, Egyptian and Near Eastern
  mentions of Cretan places (Kom el-Hetan list), Linear B Crete as the later state.
- **N networks**: a heterogeneous graph (documents, words, persons, places, sites, seals, commodities) with edges
  for co-occurrence, heading/entry/total roles, shared seals and rings, shared people.
Plan P7 (gates as before; every step logged as a finding with controls):
- [~] N1 Graph: build `data/network_graph.json` (nodes and typed edges above) from existing data. (9 Dec: the pair
      regressions in language_by_layer, desk_test, scribe_seal use the graph layers; 9 Dec evening: single file built,
      `net/network_graph.py` → `data/network_graph.json`: 3,163 nodes (1,735 documents, 989 words with kinds at 80%+, 53 sites,
      10 findspots, 110 seals incl. Khania from SigLA, 101 hands, 165 commodities) and 7,687 typed edges.)
- [x] N2 Single channels (9 Dec: analysis/net/site_channels.py, finding 'sitechannels', against): with Zakros tablets typed right (analysis/support.py!), no site pair shares more words/names/signs/goods than chance; HT–Zakros lead was an artefact of the mislabelled ZA tablets. Linear B archives the same. Lesson: site-level text networks are too thin; use them only as one channel.
- [x] N3 Known answer (9 Dec, territory_py, archive_composition, answerability; against): on Linear B the joint model
      recovers Pylos's provinces only through the canonical district lists, and what an archive administered cannot be
      read off the classifier. Political structure is not recoverable from text at Linear A's size.
- [-] (parked 9 Dec: N2 and N3 say the text channel cannot carry it) N4 Joint model: multilayer network / stochastic block model over sites with all channels, plus a gravity model
      (affinity ~ size × size / distance^b) whose residuals show political boundaries; compare 'one state' vs
      'k regional polities' by likelihood, with permutation nulls; report which channels carry the decision.
- [ ] (9 Dec: seals tried as the geographic channel — only 5 sealed objects carry a place-type word (PA-SE-JA on two HT roundels of seal CMS II.6 142; KA-KU-PA on two of seals 11 and 21; KN Zf 13 ring); SigLA shows no seal on inscribed documents at two sites. Too thin: N5 parked) N5 Places: locate the place-name candidates (words of kind place, ledger) by joint inference from where their
      documents were found, which persons and goods go with them, and distance decay; validate leave-one-out on the
      anchored places; produce a map of Minoan toponyms with uncertainty.
- [ ] N6 Paper: the integrated finding as the headline. As of 9 Dec the grammar profile, e/o pattern, 'not Greek' and
      'one language' are published (Duhoux 1978, Packard 1974, Davis 2026) and cannot be headlines; the candidate
      headline is the administrative contrast with matched Mycenaean controls (no commodity departments; at HT one seal
      carries several writers, at Thebes the sealer writes; SigLA drawings back the HT hands). 9 Dec evening: the sealer-is-not-writer
      pattern also holds at Khania (kappa 0.44 vs Thebes 1.0), but HT's seal-to-commodity tie does not (Khania 0.32 vs 0.85 matched):
      headline the separation of sealing and writing, not seal-holders as commodity specialists.
      Linguistic partner (9 Dec night, finding 'namecribs', P8 Q1): Linear A names pass into Knossos Linear B under Greek
      spelling rules (-o, -a stems, ethnic -jo; prefix A- detachable), 28 matches vs ~3 by chance, 27 names, only at Knossos,
      robust to SigLA readings and to leaving out published pairs; name pools overlap 1.6% vs 12.4% Knossos-Pylos. Together with
      the administrative contrast it gives the paper a language + archaeology pair: Minoan names in a Mycenaean archive, Minoan
      sealing practice against Mycenaean. (Most -o pairs are published; the tests and the -a/-jo forms are ours.)
Linguistic payoff (owner, 8 Dec, 23:42): the integrated method must also give a **linguistic** result beyond the prefix
statistic. Targets, each needing geography or archaeology or network evidence that text statistics alone cannot give:
- L1 place-name grammar: which words are toponyms (located on the map), and how Minoan derives words from them
  (A-DI-KI-TE → A-DI-KI-TE-TE, SU-KI-RI-TA → SU-KI-RI-TE-I-JA, I-DA → I-DA-MA-TE): a derived form should travel
  away from its place (ethnic/adjective "of X") while the bare name stays near it; calibrate on Linear B ethnics
  (ko-no-si-jo, ku-do-ni-jo, pa-i-ti-jo) and toponyms with known locations (Bennet).
- L2 meanings fixed by place: terms whose use tracks what a site produced (site archaeology × goods × network),
  and personal names that move between archives with the rings (HT–Zakros: A-RI-NI-TA, PA-JA-RE, SA-MA, U-*49).
- L3 toponymic suffixes against pre-Greek place names (-s(s)os, -nthos, -mnos, -ra) located on the map.
Success = a claim about Minoan political geography or toponymy that (i) beats each single channel on known answers,
(ii) survives the permutation and robustness controls, (iii) is new against the archaeological literature.

## Literature rule for the paper (owner, 8 Dec 2026, 23:54)
Do not use in the paper any finding that rests on or restates published claims (published readings as anchors,
literature-suggested tests). The paper rests on what the combined methods find from the corpora themselves, with
Linear B / Cypriot known answers as controls. (Literature-free dictionary re-run: data/litfree.json.)

## Standing rules (owner's instructions; they override habit)
- Every result gets a control: shuffles (10,000 draws wherever feasible), and the same test on Linear B at Linear
  A's size. Results go into a finding file (`analysis/findings/*.json` → `findings_add.py` → `data/findings.json`)
  with status holds / against / open / correction. Check the power of a negative before calling it "against".
- Check the literature before claiming anything is new; credit prior work in the finding.
- Never publish copyrighted text, abstracts or images; paraphrase and link. PDFs and word lists stay local
  (`~/Downloads/linear-a-papers/`, `/home/claude/dl/`). Never bypass bot checks.
- Work directly in `~/Downloads/linear-a-atlas` on the Mac (see Pipeline). No bundles, no file cards. Commit there
  with the attribution trailers; the owner pushes.
- Keep going unprompted: set a `send_later` reminder every 5 minutes whose text says **dig deeper** (push the current
  thread one level further: missing control, strongest alternative, finer analysis). Never ask the owner to click.
- Review the big picture (`notes/big-picture.md`) after every phase; keep the plan below ticked and dated.
- Owner's hypotheses are tested, not assumed: H-a (A and B share only sign shapes: against, 0 : 7), H-b (local
  meanings: against, 1 : 6), H-c (seal series are provenance chains: some support).

## Where we stand (9 Dec 2026, 16:40 local; details in `notes/big-picture.md`, history in `notes/progress-log.md`)
Corpus: 995 word types, 1,381 tokens; 835 types (84%) occur once; 114 artifacts have 4+ words, 67 have 6+.
Priors first (owner, 9 Dec 08:26): `notes/priors.md` / `data/priors.json` (built by `analysis/make_priors.py`) list
92 published claims with sources, status and our tests; unreviewed 2025-26 preprints are a separate tier and are never
cited. `notes/novelty-vs-priors.md` sorts our 100 findings: 24 repeat a published claim, ~32 test one, ~44 have no
prior found yet. Library: ~300 texts in `~/Downloads/linear-a-papers` (Davis 2026 complete; Thebes Wu edition;
SigLA drawings in `sigla/`); still missing: Schoep 2002 book / 1996 thesis, Hallager 1996, list in incoming/for_owner.md.
Language:
- Sound values: Linear B values mostly hold (12 : 1). Not Greek (7 : 0). Prefix+suffix grammar, e/o placement, one
  language across Crete: all hold, all already published (Duhoux 1978, Packard 1974, Davis 2026) - not headlines.
- No candidate language identifiable: lexicon matching null (Greek, Hebrew, Akkadian, Hittite, Luwian); word-shape
  screen of 17 respelled languages (candidatelanguage) excludes Greek and the suffixing agglutinative languages but
  admits several (Hebrew nearest); root-and-pattern test fails its control; Eteocretan too small, Hattic has no corpus.
- Dictionary: 359 types with an entry; ~160 with a fine kind at 80%+, ~155 more 'name' at 80%+; arithmetic anchors
  nearly spent (totalentries: 6 new). Artifacts: 47% of words read, 25 of 104 dark.
Administration and archaeology (the candidate headline):
- No commodity departments among Minoan scribes, unlike Mycenaean (specialisation, desktest); Khania looks like a
  Mycenaean office with a chief scribe, Haghia Triada does not (officetest).
- Seals: HT seals tie to their nodule marks more than Thebes seals do (sealcontrol); at HT one seal carries several
  writing hands, at Thebes the sealer normally wrote the nodule (scribeseal, Thebes edition 1990); SigLA drawings
  back the published HT hands (siglahands, p 0.0001).
- Negative structure results: no site-to-site text ties, no distance decay, production does not predict recorded
  goods, polities not recoverable even on Linear B (sitechannels, distancedecay, sitegoods, N3).
- Tests of published claims: *34 early at Knossos holds (sign34), otherwise no fading of Minoan habits (knossostime);
  SA-RA2/TE exclusion beyond chance but scribe-confounded (sarate); Pope's 'scribes sealed' fails at HT (scribeseal).
Method: combination beats every single channel on Linear B (0.41 vs 0.33, p 0.01); on Linear A not significant
(0.75 vs 0.50, 19 anchors). Test beds: Knossos/Pylos for language, Thebes Wu for seals, Cypriot for spelling.
Open owner decisions: paper headline and edits (after priors review), length cuts, Schoep via ILL, git push.
Lessons that shape the design (each cost us a wrong turn):
1. **A score can be gamed.** On Linear B, kinds found by search beat the true kinds on usage-based scores, even on
   held-out documents (step 10). No factor enters the objective until the true Linear B reading is its optimum.
2. **Confidence must be calibrated** on Linear B at Linear A's size before it is shown (steps 14–15).
3. **Most evidence is per class, not per word.** Published meanings pass as groups; single hapaxes cannot be judged.
4. **Structure differs between the scripts** (Linear A accounts are bare lists; Linear B writes totals before the
   goods sign), so Linear B calibrates *rates and weights*, not document templates.
5. **Passing Linear B's gate is not enough.** The joint kind solver passed on Linear B and scored 30% on Linear
   A's labelled words (commonest kind 52%): quantity patterns per kind differ between the scripts (step 17).
6. Faces of one tablet are one document; shuffle tablets, not entries; never subsample a vocabulary; never pipe a
   data-writing script into `head`; the kind models use -RE/-RU, so ending tests must not reuse their output.

## Plan P8: decipherment tricks (owner, 9 Dec 2026, 19:48 local: "take a note of all of these, then do them one after the other")
Ideas from past decipherments and cryptography, ranked; do them in this order, each with a Linear B known-answer gate,
logged as a finding (holds / against / open). Keep 5-minute wake-ups while working through them.
- [x] Q1 (9 Dec, finding 'namecribs', holds: 28 Knossos matches vs 3.2 by chance, 27 of 28 names; new -a (not feminine: qa-ti-ja and ku-ni-ta are men in Linear B) and -jo adaptations; Pylos only Greek look-alikes; name pools overlap 1.6% vs 12.4% KN-PY) (H-a, names as cribs; Ventris, Champollion, Linear Elamite): Linear A list names vs the Minoan-looking names in
      Linear B (Knossos above all): match the two name inventories sign by sign with spelling rules (extends finding
      'greekadaptation': 13 pairs with Greek -o). Known answer: Knossos vs Pylos names. Output: certain matches, the
      adaptation rules, any sound-value or word-building evidence.
- [x] Q2 (9 Dec, `net/formula_depth.py`, inconclusive: 70 formula words in 41 inscriptions; 32 variants, most at the word's end (14 final + 4 both ends; 10 initial, 4 internal); variants do not cluster in inscriptions beyond chance (3 with 2+, p 0.996; final changes p 0.87) - most inscriptions hold only one or two formula words; PK Za 11 alone changes three endings at once (-E, -TI, -MI-NA). No Linear B lemma key to calibrate 'final = inflection'.) (H-b, depth; cryptography): align all copies of the libation formula and other repeated sequences; classify each
      variant as spelling or ending (sign alternations at word end vs inside), calibrated on Linear B variant spellings
      of the same word. Output: candidate grammatical endings.
- [x] Q3 (9 Dec, `net/bundle_order_lb.py`, open/confounded: Linear B (74 documents) lists grain first, figs before wine and oil; SA-RA₂ bundles follow that order in 28 of 37 pairs (76%, p 0.005; all Linear A documents 67%, p 0.0009), but 'the commoner good first' fits 29 of 43 pairs (67%) as well, so the agreement may be general 'staples first', not shared Mycenaean practice) (H-c, structure without reading; Proskouriakoff): do the SA-RA₂ bundle orders (grain, oil, figs, wine;
      cyperus, figs, wine, oil) match the order of commodities in Mycenaean ration and offering lists (PY Un, Fn, Fr,
      KN F, Fs)? Permutation test on order agreement.
- [x] Q4 (9 Dec, `net/before_logogram.py`, FAILS its gate: on Linear B, how concentrated a word before logograms is on one commodity separates goods words from parties only at 69% leave-one-out against 72% for the majority (137 keyed words; mean concentration 0.81 vs 0.68). Not applied.) (Hrozný, logograms as anchors): words immediately before a commodity sign (PA-SE GRA/VIN, KA-KU-PA CYP,
      KU-MI-NA-QE CAP ...): qualifier of the goods or recipient? Calibrate on Linear B words before logograms.
- [-] Q5 (9 Dec: not testable as designed - only 4 Linear A words stand directly before a vessel sign (SA-RA₂, KU-RO, DU-KA, PU₂-RE); the HT 31 vessel words are written as ligatures with the vessel sign, and their published etymologies (Gordon; prior 'ht31-semitic', contested) cannot be checked against chance with so few. Linear B has 36 such words. Parked.) (Meroitic, loanwords): vessel names and vessel-sign ligatures (HT 31, *4xx-VS) against Linear B vessel names
      and pre-Greek vessel words; known answer: does the method find Linear B vessel names from their vessel signs?
- [~] Q6 (9 Dec: partly done earlier - Linear B offering lists (Fp) recur 23% of recipients, Linear A lists 2-11% ('Linear A lists are not offering lists'); the formula has fixed opener, variable slot, fixed chain ('formula'). Greek, Punic and Egyptian dedication corpora are not in the library; the only known-language template we hold is Linear B, whose religious texts are lists, not dedications. Blocked on corpora.) (Grotefend, templates): dedication formulas in known languages (Linear B Fp/Fr/Tn, archaic Greek dedications,
      Punic votive) as slot templates for the libation formula; which template fits each slot best.
- [-] Q7 (9 Dec, scoped and not built: the fixed facts constrain different unknowns that hardly touch - totals and fractions constrain fraction values and which words are totals (`totals_solve.py`: the totals alone leave most fraction values open); name matches assume Linear B sound values and cannot move them (finding 'values'); formula alignments constrain spelling, not kinds. For word kinds the evidence store already is the joint combination (with its G5 gate); the earlier message-passing solver failed G5 (`co/solve.py`). A joint solver would add bookkeeping, not information. Revisit if a new constraint shares unknowns, e.g. a fraction-bearing tablet that also names a known recipient.) (cribs, joint constraints): one joint solver over all fixed facts (sums, fraction values, name matches, formula
      alignments) instead of one constraint at a time.
- [x] Q8 (9 Dec: statement for the paper - cognate-based decipherment models need a known related language; our word-shape screen finds none within the same-language distance (finding 'candidatelanguage'), so they cannot be applied; this is also why recent machine attempts on Linear A do not reach a language) (statistical decipherment; Snyder, Barzilay and Knight 2010 Ugaritic; Luo et al. on Linear B): only if a
      candidate language passes the screen; otherwise state in the paper why these models cannot apply to Linear A.

## Plan P9: new hypotheses (owner, 9 Dec 2026, 20:01 local: "create more hypotheses"), done in order like P8
Each with a known-answer control; logged as findings.
- [x] R1 (9 Dec, `net/shared_names_sites.py`, against: the Linear A words that recur at Knossos come from sites in the same mix as Linear A names in general - Haghia Triada 54% vs 54%, central Crete 62% vs 70%, east 31% vs 23%, Khania 8% vs 7%; all p > 0.2 over 10,000 draws. Shared names are Crete-wide, not a central-Crete continuity.) Geography of shared names: Linear A names that recur at Knossos (namecribs) come more from central Crete (Haghia
      Triada, Phaistos, Knossos) than Linear A names in general - continuity of central Cretan naming. Test: site mix
      of matched vs unmatched name-class words, permutation.
- [-] R2 (9 Dec, `net/minoan_shepherds.py`: not testable - only 2 of 169 Knossos D-tablet shepherds with a keyed place carry a Linear A name (a-ka-to at ra-to, ta-na-to at e-ko-so)) Minoan shepherds at Minoan places: in the Knossos sheep tablets (SHEPHERD / PLACE), shepherds with Linear A
      names are tied to particular places (south-central Crete: pa-i-to, su-ki-ri-ta, da-*22-to ...) more than other
      shepherds. Test: place distribution of matched vs other shepherds, permutation; geography where places are located.
- [-] R3 (9 Dec: one case only - TA-NA-TI and TA-NA-TE both give ta-na-to; final-sign alternations are already covered by findings 'affixes9' and 'te-ti') Stems through Greek eyes: Greek scribes kept the Minoan stem and replaced the ending, so Linear A words that
      differ only in their last sign (TA-NA-TI / TA-NA-TE -> ta-na-to) are one stem with different endings. Test: pairs of
      Linear A words mapping to the same Linear B form vs chance; which final signs alternate (candidate case endings).
- [-] R4 (9 Dec: the anchored places give A-DI-KI-TE-TE, RI-RU-MA-TI, SU-KI-RI-TE-I-JA, I-DA-MA-TE - the -TE/-TI and vowel-change ethnic patterns already in 'derivation_pairs' and the 'te-ti' prior; nothing new to test) A Minoan ethnic suffix: if SU-KI-RI-TA -> su-ki-ri-ta-jo is Greek, the Minoan equivalent should exist on
      Linear A place anchors (A-DI-KI-TE -> A-DI-KI-TE-TE, TU-RI-SI-TI?). Test: suffixes added to anchored places vs to
      names; the suffixed form found away from the place (plan L1).
- [x] R5 (9 Dec, `net/sealing_words.py`, against: of 31 word types on Haghia Triada sealing devices only 5 recur on its tablets (KA-KU-PA, PA-SE-JA, KU-MI-NA-QE, PA-TA-NE, *188-DU), against 14 for random Linear A words of the same length (the null leans on Haghia Triada's own vocabulary, so it overstates); Khania 0 of 9. Thebes control: 2 of 30 nodule words on Thebes tablets, at chance. Sealing devices carry a vocabulary of their own, not the tablet persons.) Roundel words are tablet people: single words on roundels and nodules (PA-SE-JA, *805-MI ...) recur on the same
      site's tablets as entries more than chance. Control: Thebes Wu nodule words against the Thebes tablets.
- [-] R6 (9 Dec: not testable - the 22 Haghia Triada roundels with a seal carry words, not the nodule mark families, so seal->mark cannot be compared on one scale) The document-type confound: is the seal->commodity tie weaker on Haghia Triada roundels than on its nodules, as
      at Khania (roundels)? Decides whether Khania contradicts or matches HT.
- [-] R7 (9 Dec, inconclusive: 107 of 405 Linear A names contain a sign with no plain Linear B value (RA₂, PA₃, PU₂, *-signs) and fall outside the name matching by construction; allowing ra2/pu2/ta2 and their Linear B spellings, 1 of 32 such names matches (QA-RA₂-WA / qa-ra2-wo) against ~3 expected at the 9% rate of the others - too few to tell) Non-Greek sounds: Linear A names with signs Linear B rarely uses (*34, *56, *79, pu2, ra3 ...) are borrowed into
      Linear B less often, or re-spelled. Test: share of such signs in matched vs unmatched names.
- [x] R8 (9 Dec, against, and in line with published work: of the 13 slot-2 words, 5 are anchored places or built on them (A-DI-KI-TE, A-DI-KI-TE-TE, JA-DI-KI-TU 'Dikte', TU-RU-SA, I-DA-MI 'Ida') against 10 place anchors among ~990 Linear A words (Fisher p ~ 1e-7): slot 2 names places, as Valerio, Davis and Younger read it, not dedicants) The formula's variable slot holds personal names: its words end like list names (-RE, -RU, -JA ...) rather than like
      places or terms. Test: ending profile of slot words vs list names vs place anchors, permutation.

## Always generate new hypotheses (owner, 9 Dec 2026, 20:07 local)
Standing rule: keep proposing new, testable hypotheses (with a known-answer control) whenever a round of tests ends or
stalls; write them into this file as a numbered plan and work through them in order. A round that ends without a new
hypothesis list is not finished.
Owner's priority: a simulated-annealing approach that shakes out the meanings that make the most sense, applied only to
the few words that are still unknown AND occur in several versions or contexts (variant forms, different documents and
slots) - not to the hapax names. Plan P10 below.

## Plan P10: meaning annealing over the unknown multi-context words (owner, 20:07 local)
- [ ] M1 Target set: Linear A words with no settled meaning that occur 2+ times in different documents or slots, grouped
      with their variant forms (affix variants, spelling variants) - about 35-70 words (notes/untyped-recurring.md plus the
      terms without a gloss). Names at 80%+ excluded.
- [ ] M2 Meaning inventory (finer than kinds): person, title/occupation, place, total, owed/deficit, delivery/receipt,
      land/payment, goods word, qualifier, religious; extendable.
- [ ] M3 Score: per occurrence, P(context | meaning) for slot (heading, entry, before a logogram, after a total, last word),
      the commodity sign that follows, the size of its number, and the meanings of its neighbours (a pairwise term, which
      is what makes it joint); variant forms tied (same stem meaning). Likelihood tables learned on Linear B, shrunk
      toward Linear A anchors (as in co/factors.py).
- [x] M4 (9 Dec night, `co/meaning_anneal.py` → data/meaning_anneal_lb.json, FAILS for now: 341 Linear B words, 11 meaning classes, 30% hidden, 20 splits: unary 40.5%, local (visible neighbours) 48.5%, annealed 48.6% (no gain over local, Wilcoxon p 0.85), commonest class 39.8%. With 80% hidden (Linear A-like sparsity, 3 splits) all methods fall to the commonest class (~37%). The joint term adds nothing because the context features and pairwise table are too weak at this granularity; next: stronger constraints (M6).) Gate on Linear B first: hide the meanings of a random share of Linear B words with 2+ contexts, anneal, and compare
      with (a) the same model without the pairwise term (independent argmax), (b) the commonest meaning, (c) shuffled
      labels; 20+ splits. Annealing is used on Linear A only if it beats (a) and (b).
- [~] M6 (9 Dec night: (d)+(c) coarse classes with the whole document's commonest commodity sign, 19 splits: unary 70.5%,
      local 73.2%, annealed 72.8%, commonest 66.0% (local vs commonest p 0.0005; annealed vs local -0.5 pp, p 0.24): the
      document commodity feature helps, annealing still adds nothing. (b) variant ties: only 41 variant pairs in the Linear B
      key, 63% same class - too few and too weak to matter. Why annealing cannot help on Linear A as targeted: the 60 unknown
      multi-context words (35 untyped + terms) share a document in only 38 pairs and 2+ documents in 3 pairs, mostly through
      KU-RO; their constraint graph is nearly disconnected, so each word's meaning is set by its own contexts and a joint search
      has nothing to propagate. A joint method needs links between unknowns: include the names that connect them through lists,
      or variant families, or cross-site parallels.) Stronger constraints before M5 (new hypotheses): (a) arithmetic ties - a word whose number equals the sum of the
      entries is a total, its entries are not; (b) variant ties - affix variants of one stem share a base meaning
      (KU-RO / PO-TO-KU-RO; KI-RO / KI-RA?); (c) whole-tablet commodity profile instead of the next sign only; (d) coarser
      target classes first (party / term / goods / religious), then split terms only; re-run the M4 gate after each.
- [ ] M5 Run on Linear A with restarts; report each word's meaning distribution over restarts (stability) and which
      constraints drive it; check against published proposals (data/proposals_verdicts.json) only after the run.

## Plan P11: next hypotheses (standing rule; drafted 9 Dec night, awaiting the owner's pick for P10)
- [x] S1 (9 Dec night, owner said go; FAILS at Linear A-like sparsity: Linear B with 90% of meanings hidden, names left in as linking variables, scored only on non-party words (Linear A's targets), coarse classes + document commodity sign, 2 splits: unary 38%, local 38%, annealed 12-45% (unstable), while 'goods' for every non-party word scores 73-75%. Linking through names does not rescue the joint search when almost nothing is known.) Linked annealing (P10 continued): add names as linking variables so terms on different tablets are tied through
      shared persons; Linear B gate as M4 (must beat local neighbours). Owner to confirm.
- [ ] S2 Term profiles by commodity: each accounting term's commodity mix over the whole tablet (the feature that helped in
      M6) against Linear B term groups with the same features; leave-one-out on Linear B terms first.
- [ ] S3 Roundel vocabulary as its own register: the 26 words on Haghia Triada sealing devices that do not recur on tablets
      (R5) - are they single-sign-group labels of goods or offices? Test their shapes and endings against tablet names.
- [ ] S4 Knossos reuse of Minoan names over time: within the Knossos Linear B archive, do the namecribs forms sit with
      particular scribes (hands 101, 103, 117 ...) - one office keeping Minoan names? Hands as in the Linear B metadata.
- [ ] S5 Cross-site parallels: lists with the same structure at different sites (same heading term, same commodity order)
      as aligned pairs, giving word-to-word correspondences between sites; known answer Knossos vs Pylos parallel series.
- [ ] S6 Ethnic -ja women: sa-ma-ti-ja is a woman (MUL) - do Linear B Knossos women's names more often carry place
      ethnics than men's, and do Linear A lists with women (if any) show -JA endings at the same rate (prior 'a-feminine')?

## Plan P12: story-based world building (owner, 9 Dec 2026, 20:15 local)
Owner's idea: use his novel "A Hair's Breadth" (set at Knossos at the end of the Linear A period; manuscript uploaded
9 Dec, kept outside the repository; no text from it goes into the repo or the paper) for world building: what else,
besides stores, would an administration like the one in the story write down (participants of bull-leaping, offerings,
saffron collection, seal-cutters' work ...)? Each such occasion becomes a candidate document genre with a predicted
signature in the record; the Linear A artifacts are placed in the genres; then meanings are annealed with document genre
as a shared variable (documents tie all their words together, which supplies the links the word-only graph lacked).
Guard rails: the story is a hypothesis generator, never evidence. Every genre needs a signature measurable in the record
(object type, findspot, commodity signs, numbers, list shape) and the genre assignment is gated on Linear B, where the
series give the true genres (D sheep, A personnel, F rations/oil, G spices, L textiles, S chariots and armour, T and K
vessels and furniture, U/V varia). Findings come only from what passes the gate.
- [x] W1 (9 Dec, notes/story-genres.md) Read the manuscript for record-keeping occasions: offices, roles, goods, events, places, rituals, seals.
- [x] W2 (9 Dec, `co/story_genres.py`: 12 genres; Linear A counts in notes/story-genres.md) Genre inventory: each occasion -> what would be written (heading, entries, numbers, commodity signs, object, findspot).
- [x] W3 (9 Dec, `co/story_genres_lb.py`: 4,202 Knossos and Pylos documents, signature genre right 68% vs 42% for the commonest; commodity genres recovered (metal 87%, vessels 83%, livestock 71%, grain 71%, cloth 62%) but the social genres poorly (people 39%, offerings 28%, mostly filed under their commodity). People lists are rarely mistaken for offerings (5 of 240), but offering tablets mostly look like ration tablets. Signatures cannot carry the story's social genres; they need extra clues.) Linear B gate: assign Linear B documents to genres from the same signature features with series labels hidden;
      accuracy vs commonest genre and shuffled.
- [x] W4 (10 Dec, `co/story_genres_la.py`, data/story_genres_la.json) 516 Linear A administrative documents (sealing devices and votive objects left out) get one signature genre each, then P(true genre | signature) from the Linear B confusion matrix. Signatures: other 270, oil/figs/rations 80, aromatics 65, grain 29, people 24 (20 of them HT), livestock 19, vessels 17, cloth 9, metal 3, offerings 0 (the formula is on votive objects, not tablets). Calibrated expectation: about 74 people lists (most hidden in 'other'), 58 oil/rations, 47 livestock, 19 offerings. Trust per signature on Linear B: livestock 0.95, grain 0.82, people 0.81, 'other' 0.66, oil 0.51, metal 0.58, cloth 0.38, vessels 0.24, aromatics 0.22, offerings 0.21. Assumes Linear A scribes mixed genres on a document as Linear B scribes did; the weak signatures (aromatics, vessels) use different signs in the two scripts, so their transfer is the shakiest part.
- [ ] W5 Joint annealing of document genres and word meanings (bipartite: documents - words), gated on Linear B as in M4.

## Plan P13: telling kinds of people list apart (standing rule; drafted 10 Dec 01:25Z after W4)
The record separates people lists from goods well (Linear B trust 0.81) but not one kind of people list from another
(team, work gang, ration recipients, festival participants). Each test below uses a clue outside the commodity signs and
is gated on Linear B personnel series first (PY An rowers and workers, PY Aa/Ab women and children, KN As/Ak, PY Fn
festival-ration lists as the participants control). Story details from the owner, when he gives them, become extra
predictions here; the story never counts as evidence.
- [x] T1 FAILS GATE (10 Dec, `co/people_size.py`, data/people_size.json, 10,000 draws): the rower and worker lists PY An do NOT recur in size (modal share 0.24 vs 0.41 drawn from all Linear B people lists, p 1.0), while the women's groups PY Aa/Ab do (0.71, p 0.0001) only because each tablet has the fixed format women / girls / boys. Size recurrence tracks tablet format, not standing bodies. Linear A people lists: no recurring size (6 entries on 5 of 19, null 0.43, p 0.998). List size: teams have a fixed small size that recurs across lists; ration and work lists vary. Test: size distribution of one-each lists (Linear A 24 + calibrated hidden ones) against Linear B series; a recurring mode beyond the series' spread marks a fixed body.
- [x] T2 FAILS GATE (10 Dec, `co/people_overlap.py`, data/people_overlap.json; 10,000 draws): PY An lists share FEWER words than random Pylos documents matched on length (36 vs 92, ratio 0.39, p 0.9997 for the predicted excess), and less than festival recipients PY Fn (0.76); the prediction An > Fn is reversed. Random documents repeat place names and terms, people lists hold names that rarely recur, so word overlap measures 'names vs terms', not standing membership. Linear A people lists behave the same (13 vs 21, ratio 0.62; DA-RE, KU-PA3-NU, DA-RI-DA on three lists each). Not usable without a name-only background. Stable membership: the same names on several lists means a standing group (team, crew); recipients change. Test: name overlap between people lists vs permuted lists; Linear B gate: overlap within An vs within Fn.
- [x] T3 FAILS GATE as posed (10 Dec, `co/people_headings.py`, data/people_headings.json): on Linear B no word heads two or more people lists while staying off goods tablets (0 candidates), because group nouns also head ration tablets (goods are issued TO the groups: ko-wa, ko-wo). Relaxed (any recurring heading of people lists): pu-ro 12, re-u-ko-to-ro 5, ro-u-so 3 (places), ko-wa 5, ko-wo 2 (group nouns), to-so 3, ke-re-za 2 - a recurring heading is a place or a group noun, never a personal name. Linear A: 14 of the 24 people lists have a heading and none recurs, so the relaxed rule has nothing to work on (headings: *21F-JA-DU, *21F-TU-NE, DA-NA-SI, KI-KI-RA-JA, MA-KA-RI-TE, PA3-NI-NA, QE-TI, RA-RI, RA2-DU; also on goods: A-DU, DI-NA-U, JE-DI, KA-PA, KI-RO). Heading word: a word that heads people lists but never goods lists is a candidate collective noun (team, crew, workers). Gate: Linear B headings recovered this way (e-re-ta, ko-wa, ko-wo, do-e-ro).
- [~] T4 folded into P14 (findspots exist only at Haghia Triada in our data; see I4/I5). Festival link: people lists found in the same deposit as livestock (BOS, bulls) or libation-formula objects more often than chance, by permutation of findspots. Gate: Pylos Fn and Un with their deposits.
- [x] T5 FAILS GATE (10 Dec, `co/equal_shares.py`, data/equal_shares.json): Linear B festival/offering lists (PY Fn, Fr, Tn; only 6 documents with 3+ entries) are not clearly more equal than personnel lists (equal-share index 0.59 vs 0.50, p 0.19). The Linear A contrast (people lists 0.64 vs 0.42, p 0.001) is circular - signature people lists are defined by runs of '1' entries. Paired goods: participants receive rations in matching small amounts (equal shares), workers in amounts scaled to role. Test: spread of numbers next to names on people lists that also carry a commodity; Linear B gate Fn vs Ab.
- [ ] T6 Genre as a latent variable in annealing (W5): does fixing each document's genre to its calibrated probability improve word-class recovery on Linear B beyond the local baseline of M4? Only if yes, run on Linear A.

## Plan P14: images and findspots as priors (owner, 9 Dec 2026, 20:29 local)
Owner: "integrate all mosaics and drawings that have been found in crete from minoan times and describe them with text ...
additional cues on what people at the time cared about"; "you can use locations where things have been found as
priors"; the story suggests priests performing rituals and other palace tasks. Catalogue: data/iconography.json (23 figural
works: Knossos frescoes and ivory leaper, the Haghia Triada relief vessels and sarcophagus, the Zakros rhyta, the Khania
Master Impression, Tylissos boxers, Malia pommel and pendant, Akrotiri Xeste 3 and West House; our own short
descriptions, theme tags, date flag for "made while Linear A was in use", source links; no images kept). Note for the
owner: the bull-leaping scene is a fresco (painted relief plaster), with three figures, not a mosaic.
- [x] I1 FAILS (10 Dec, `co/iconography_priors.py`, data/iconography_priors.json): site priors built from the images do not fit the genres of the same site's documents better than image sets given to the wrong sites (exact test over 720 permutations of 6 sites, p 0.70). The images show people and rites (processions, sports, sacrifice); the tablets at every site are dominated by staples. Images are not a site-level prior for document genre.
- [x] I2 CONFIRMS PRIOR WORK on our data (Rehak and Younger 1998, Aegaeum 18; Hallager; Weingarten): at Khania the gold rings with bulls, bull-leaping and cult scenes (CMS V Suppl. 1A 152, 154, 171, 172, 175, 179, 183) sealed only uninscribed parcel and document sealings; none of the 24 seals on inscribed Khania objects in our SigLA table is among them. Bull-leaping imagery travelled on sealings of perishable documents (and the same ring impressions reached Haghia Triada, Sklavokambos, Gournia, Zakros), not on the clay accounts. If participant lists for bull sports existed, they belong to the lost perishable archive (links to the owner's papyrus point).
- [x] I4 TENTATIVE (10 Dec, `co/findspot_genres.py`, data/findspot_genres.json, 10,000 shuffles): at Haghia Triada the genre mix differs between the Villa magazines (96 documents: more oil/figs/rations) and the Casa (89: more aromatics, people lists and grain), chi-square 15.9, p 0.026. Findspot is a usable within-site prior; Linear B gate (does room-level findspot predict series genre at Pylos/Knossos?) still needed before it is used.
- [~] I3 DESCRIPTIVE ONLY (10 Dec 05:59Z; the library has motif descriptions only for the 8 roundel seals in data/ht_roundels.json, none for the nodule seals of sigla_ht_seals.json, and Arachne stays off-limits): Seal motif vs document genre at Haghia Triada: motifs of the seals on HT nodules and roundels (CMS II.6 descriptions; Arachne refuses automated access, so from the library: Weingarten, Hallager) against the genre of the tablets in the same deposit. Prediction: bull and cult motifs with the uninscribed/document channel, animal motifs not tied to livestock accounts. Result: the one geometric seal (CMS II.6 142) sealed 13 roundels and none of its 12 legible ones carries a commodity sign (names only: PA-SE-JA, TA-NI-KA, WA-DI-NI, ZU-DI-RA...); the 7 figural seals (human, woman, bird, animals) sealed 11 roundels, 9 of 10 legible ones with a commodity sign (cyperus, cloth, goat, VIR). Within one hand (Scribe 11) the split holds (seal 142: no commodity on 2; other seals: commodity on 2), so the seal, not the hand, goes with the kind of receipt. Counted by seal it is 1 vs 7 (Fisher p >= 0.125): an observation for the notes, not a finding.
- [x] I5 PASSES (10 Dec, `co/findspot_gate_lb.py`, data/findspot_gate_lb.json; leave-one-out, 1,000 bootstrap resamples of findspots): adding the findspot to the signature raises recovery of the true series genre at Pylos from 80.0% to 84.6% (gain 4.6 points, 95% interval 0.3 to 10.3; 897 tablets, 104 findspots) and at Knossos from 70.5% to 80.0% (gain 9.5, interval 4.5 to 14.6; 1,606 tablets, 80 findspots). Findspot is a valid prior on Linear B, so the HT room prior (I4) may be used in W5. Linear B gate for findspot priors (I4): needs room-level findspots for Pylos (Archives Complex vs NE Workshop vs Wine Magazine) - known series-by-room patterns make this a clean known-answer test.
- [x] I7 GATE PASSES, LINEAR A SAME DIRECTION, NOT SIGNIFICANT (10 Dec, `co/local_personnel.py`, data/local_personnel.json; 10,000 findspot shuffles): Linear B persons on 2+ documents have all their documents in one findspot far more often than chance - Pylos 25.0% vs 11.4% (p 0.023), Knossos 27.4% vs 8.3% (p 0.0001). Haghia Triada tablets (55 evidence-store names, Villa magazines / Casa / Portico): 38.2% vs 30.6% (p 0.16). With sealings included the HT result reverses (names on Portico nodules and on tablets elsewhere), so tablets only. People are listed where they are managed in Linear B; Linear A too few documents to show it. Local personnel: if the HT Casa keeps more people lists (I4), names on Casa lists should recur within the Casa more than across Casa and Villa (people lists kept where the people were managed). Gate: Pylos An/Aa names within vs across findspots.
- [x] I8 (10 Dec, owner 20:46 local: "add all artifacts from the heraklion museum that coexisted with linear A to the map") data/artifacts.json: 40 Heraklion-museum objects made while Linear A was in use (MM II-LM IB), site coordinates, findspot, museum room, own descriptions, theme tags, source links; shown on the map as purple stars (layer "Museum artifacts"). A selection of the best-known figural and prestige objects, not the whole collection.
- [x] I9 NOT SIGNIFICANT (10 Dec, `co/ingots_talent.py`, data/ingots_talent.json): the talent sign *118 is on 6.4% of documents at the ingot sites (HT 12/203, Zakros 3/40) vs 2.7% elsewhere, in the predicted direction, but 4 of 36 possible site pairs do as well (exact p 0.11; 9 sites with 10+ documents, smallest possible p 0.03). Ingot finds and tablets both cluster at the big centres, so this test cannot separate them. Materials on display vs signs on tablets: sites where raw copper ingots were found (Haghia Triada, Zakros) should carry the talent sign *118 and metal words more than other sites; permutation of site labels, Linear B gate with Pylos bronze (Jn) vs findspots of metal.
- [~] I10 INFEASIBLE for now: needs a shape typology for each vessel logogram A400-A418 matched to excavated vessel types per site; no such table in the library or the corpus data. Vessel shapes: stone and metal vessel types in the stores (rhyta, chalices, cauldrons) vs vessel logograms (*4xx) on tablets of the same site; prediction: the commonest vessel logograms at Zakros and Haghia Triada match the commonest shapes found there.
- [ ] I6 Image-implied roles as word classes: the images give a closed list of roles people cared about (leaders with staff, robed officiants, cup-bearers, musicians, athletes, harvesters, women gatherers). Prediction for the annealing (W5): role-like words (recurring, not names, heading or ending people lists) should be few and recur across sites, like Linear B titles; test the count and spread against Linear B title words.

## Plan P15: one probabilistic model for all clues (owner, 9 Dec 2026, 20:37 local)
Owner: "if adding a findspot increases something on average, we need many such clues working together. what is the
appropriate representation ... a probabilistic graphical model? ... find as many priors then combine them".
Representation: a factor graph (Markov random field) over hidden variables, solved by Gibbs sampling / annealing (the
owner's simulated annealing is MAP search in this model).
- Hidden: genre of each document; class of each word (name, title/role, place, commodity, transaction, religious,
  qualifier); role of each entry (heading, entry, total).
- Observed: signs, logograms, numbers, list shape, object type, site, findspot, scribe, seal, deposit.
- Factors (each one a clue already measured or measurable): genre signature (W3/W4), findspot (I5), site, object type,
  scribe; word class given genre and slot; same word = same class everywhere (ties documents through shared words);
  arithmetic (totals, KU-RO); name cribs (namecribs); stem/variant families; heading position; seal motif (I3).
- Weights: learned on Linear B where every variable is known (pseudo-likelihood or held-out tuning per factor), so
  correlated clues are not double-counted; the Linear A run uses the same weights. Gate: leave-one-series-out on
  Linear B (genre accuracy and word-class accuracy must beat the best single clue and the local baseline of M4).
- Output for Linear A: posterior probabilities per document genre and per word class, plus which clue moved each.
- [x] G1 (10 Dec, `co/factor_graph_lb.py`, data/factor_graph_lb.json; quick setting 1 restart, 6 sweeps; background runs on the Mac die when the call ends, so long runs must be chunked under 3 minutes) Knossos-tuned weights (shared-word tie 2, room tie 0.5; 2 is the grid edge, extend) tested on Pylos: genre accuracy 54.7% (signature) -> 62.8% (full), people recall 0.65 -> 0.81; Pylos-tuned on Knossos: no gain (65.0%). Single ties alone add nothing; the gain comes from both together and from one direction only. (Extended grid, 10 Dec 07:50, shared-word tie 0-8, room tie 0-2: Knossos tuning still picks 2 / 0.5, so the earlier choice was not a grid-edge artefact; Pylos -> Knossos stays at 65.0% with any weights.) Build the factor graph on Linear B with the clues already measured (signature, findspot, slot, number bucket, same-word tie); learn weights; gate.
- [x] G2 first ablation (10 Dec, data/fg_ablation_lb.json): the document-genre factor is the only addition that helps (+5 to 6 points on classes in every setting); type features (cross-site, document count, one-each runs) add 0 to +2 points to slot evidence and nothing to the joint model; scaling evidence by log(1+n) lowers the joint gain. Keep: summed slot evidence + genre factor. Add clues one at a time and keep only those that raise the held-out Linear B score (ablation table).
- [x] G6 REVISED (10 Dec): with a representative Linear B key (GOLDSET=wide: hand key + 295 series-format persons + 31 places + 40 rare descriptive words, 556 types, 56% persons) the pre-registered model FAILS: slot evidence 54.1% -> joint 46.6% (-42 words; persons 0.72 -> 0.48). The hand key under-represents names, which flattered G6. Learning P(genre | class) on INFERRED genres (as at test time; chosen after seeing the failure, so post hoc) restores a gain: 54.1% -> 57.6% with the genre factor (+19 words, p 0.018), joint rounds 56.1% (p 0.13); hand key 30.7 -> 35.9% (p 0.05). Keep: slot + inferred genre, P(genre|class) learned on inferred genres, no joint rounds (data/factor_graph_words_lb_wide.json).
- [x] G3 FAILS (10 Dec, `co/factor_graph_la.py`, data/factor_graph_la.json; wide key, genre tables on inferred genres): on Linear A only one word reaches a calibrated 0.8 (KU-RO, classed 'title' - wrong: it is the total, a transaction word); the class mix is implausible (titles 44% of 797 types, persons 25%); the Linear B calibration itself is non-monotone (low-confidence bins hit 64%), so stated probabilities cannot be trusted. Not reported as evidence. G9 untestable for now. Run on Linear A with the kept clues; report words whose class is >= 0.8 and which clues carried them.
- [ ] G4 Prediction: the gain of combined clues over the best single clue is largest for the social genres (people, offerings), where single clues failed (W3, T1-T3).
- [x] G6 PARTLY SUPPORTED (10 Dec, `co/factor_graph_words_lb.py`, data/factor_graph_words_lb.json; 5 folds over 231 gold word types): class accuracy slot evidence alone 30.7% (commonest class 23.8%), + inferred document genre 35.9%, joint genre<->class 36.4% (+13 words, sign-flip p 0.037 with 10,000 flips; inferred-genre model p 0.055), true genres (upper bound) 37.7%. Gains where predicted: places 0.40 -> 0.56, titles 0.06 -> 0.21, religious 0.08 -> 0.42; persons drop 0.55 -> 0.38. (owner 20:54 local: "word type should also be part of it"; my hypothesis) Joint word-class + genre layer: on held-out Linear B gold words, class accuracy with slot evidence + document-genre factor (genres inferred, not given) beats slot evidence alone; the gain is largest for titles (they sit on people lists) and places (livestock and land tablets).
- [~] G7 SMALL (same run, fold 1): genre accuracy Knossos 65.0 -> 65.9%, Pylos 63.0 -> 64.5%, offering recall Pylos 0.17 -> 0.19, Knossos unchanged. Word classes feed back into genres: inferring classes jointly raises recovery of offering documents (religious-class words mark them), the genre the signature misses most (recall 0.15-0.33 now).
- [x] G8 GAIN SURVIVES THINNING (10 Dec, data/fg_density_lb.json): at Linear A density (10% of Linear B documents: 1.34 documents per word type, 87% of types on one document; Linear A 1.32 and 85%) the joint model beats slot evidence in all six random thinnings, pooled +45 of 746 held-out words (+6.0 points, 29.7% -> 35.7%); single thinnings are underpowered (p 0.009 to 0.35). The predicted shrinkage did not happen: the document-genre factor works per document, not through repeated words. Forecast for Linear A: about +6 points on word classes over slot evidence. Density limit: thinning Linear B to Linear A's density (documents per word, words per document) shrinks the joint gain; the gain at Linear A density is the forecast for Linear A, and if it is near zero the Linear A run is not reported as evidence.
- [ ] G9 On Linear A, words reaching class probability >= 0.8 are mostly words on 3+ documents; words on one document stay near their prior (as G5).
- [x] G10 NOT SUPPORTED on Linear B (only two sites there, a weak test): the cross-site type feature does not change the joint class accuracy. A cross-site factor (words found at several sites are rarely personal names, crosssite.json) separates titles from names better than slot evidence, on Linear B first.
- [x] G11 CONFIRMED: TRANSFER FAILS, WITHIN-ARCHIVE WORKS (10 Dec, `co/fg_transfer_lb.py`, data/fg_transfer_lb.json; wide key, test words found only at the test site): tables learned at Knossos classify Pylos-only words at 16.7% (23.0% with genres) against 47.5% for the commonest class; Pylos -> Knossos 9.9% (18.3%) against 72.6%. Learned inside the test archive (5-fold, same words): Pylos 49.0% -> 61.3% with the genre factor, Knossos 75.8% -> 83.3%. Slot conventions are archive-specific, which explains G3; the genre factor adds 7 to 12 points inside an archive. The class layer must be learned inside Linear A (G12). Archive transfer: the slot tables do not carry from Linear B to Linear A; test the same failure inside Linear B: tables learned on Knossos words, tested on Pylos words (and reverse). If transfer fails there too, the slot layer is archive-specific and must be learned inside Linear A from anchors (G12).
- [x] G12 GATE PASSES WITHOUT EM (10 Dec, `co/fg_anchor_em_lb.py`, data/fg_anchor_em_lb.json; 5 anchor draws per archive, anchors 20 persons / 10 places / 3 transaction / 6 religious, as Linear A has): learned from the anchors alone inside one archive, the class layer reaches balanced accuracy 0.53 (Pylos) and 0.74 (Knossos) on the hidden key words (chance and commonest-class rule 0.25; plain accuracy 0.77 / 0.85 against 0.76 / 0.83 for the commonest class). The genre factor carries much of it: without it (EM run) 0.41 / 0.57. EM over unlabelled words adds nothing (0.51 / 0.68). Next: the same on Linear A with its real anchors. Semi-supervised slot tables inside Linear A: learn slot evidence from Linear A anchors (name cribs, accepted place names, KU-RO/KI-RO, formula words) by EM over the unlabelled words, gated by the same anchor-hiding test on Linear B (hide all gold but a Linear A-sized anchor set).
- [x] G14 RETRACTED 10 Dec 07:10 (G28 runs): the name/non-name split is a WORD-LENGTH artifact. All 13 'non-names' have two signs; the transaction anchors KU-RO and KI-RO have two signs, the name anchors average 3.1, so the model learned 'two signs = non-name'. Without the length feature (NOLEN) it calls 755 of 766 words names, leave-one-out transaction 0/3, and the crosssite difference is not significant (p 0.53); stratified by document count AND length the crosssite test has nothing left to compare (p 1.0). Two-sign words travel between sites more, whatever they mean. The 13-word list (G13, G19, G22) is a list of frequent two-sign words, not evidence of terms. Original entry, kept for the record: PARTLY PASSES (10 Dec, `co/fg_anchor_la.py`, data/fg_anchor_la.json; Linear B gate with this anchor shape, data/fg_anchor_lb_lashape.json: balanced accuracy 0.59 Pylos / 0.74 Knossos, chance 0.33). Linear A anchors on administrative documents: 27 persons, 1 place (SU-KI-RI-TA), 3 transaction words, so the place class cannot be learned and 'transaction' acts as 'not a name'. Independent check the model never sees: among words on 2+ documents, those it calls non-names are found at 2+ sites far more often than those it calls names (47.5% of 61 vs 14.0% of 43; difference 0.336 within document-count strata, p 0.0005, 10,000 shuffles). The Linear A-internal name / non-name split is real. Linear A anchor run: anchors = name-crib words (persons), accepted place names (anchors_map, status accepted), KU-RO / PO-TO-KU-RO / KI-RO (transaction); classes person / place / transaction; report each unlabelled Linear A word's class with the Linear B balanced-accuracy caveat, and test the prediction that words the model calls places recur across sites more than words it calls persons (crosssite rule, independent of the model's inputs).
- [x] G15 (same run) leave-one-anchor-out: persons 26/27, transaction 2/3, the single place 0/1 (balanced 0.54). Leave-one-anchor-out on Linear A: each anchor hidden in turn and predicted from the others; hit rate per class is the Linear A-internal check the Linear B gate cannot give.
- [~] G16 BLOCKED BY DATA: on Linear A administrative documents only PA-I-TO is an accepted place; candidates RI-KA-TA (1 document) and U-MI-NA-SI (weak) add almost nothing; the place class stays unlearnable until new place identifications exist. More place anchors: add candidate place names (anchors_map 'candidate', toponym-suffix words found at one site in headings) as a soft place prior, gated on Linear B by adding noisy place anchors (half wrong) and checking that balanced accuracy does not fall.
- [~] G17 DEFERRED: Linear A has no goods or title anchors and G11 shows Linear B tables do not transfer, so the split cannot be learned inside Linear A yet. Non-name split: within the words the model calls non-names, separate commodity/qualifier words from titles by whether they stand before logograms (goods) or head people lists (titles); Linear B check first.
- [x] G18 MIXED (10 Dec, `co/fg_vs_proposals.py`, data/fg_vs_proposals.json): against all published categories (70 words, anchors excluded; heading/recipient/untestable counted as non-names as pre-registered) name/non-name agreement 47.1% vs 41.6% for shuffled labels within document-count strata, p 0.17 - fails. Exploratory, chosen after: unambiguous categories only (41 words) 65.9% vs 52.1%, p 0.027. The model calls many published terms names (11 of 20 unambiguous non-names). Confident non-names (p >= 0.9, 3+ documents): 18 words, led by SA-RA2 (20 documents), A-DU, DA-RE, MA-DI, KA-PA, SA-RU. Publishable list: the Linear A words classed non-name with p >= 0.9 and on 3+ documents, each with the evidence that moved it (slot pattern, document genre), compared with the published proposals (proposals_verdicts.json) - agreement rate is the external check.
- [x] G13 (10 Dec, `co/fg_calibrate_la.py`, data/fg_calibrated_la.json; isotonic map per class from the Linear B gate with Linear A-shaped anchors, applied unchanged): 278 of 766 Linear A word types reach calibrated 0.8 - 265 as names, 13 as non-names (SA-RA2, A-DU, DA-RE, MA-DI, KA-PA, SA-RU, SA-MA, *306-TU, KU-PA, RE-ZA, TE-RI, *21F-*118, A-RI). G9: 72% of words on 3+ documents reach 0.8 against 35% of one-document words (the latter mostly names by prior). Assumes the Linear B calibration holds for Linear A. Calibration: replace the temperature by isotonic calibration on Linear B held-out predictions; report Linear A words only from bins whose Linear B hit rate is >= 0.8.
- [x] G19 ROBUST (10 Dec, `co/fg_stability_la.py`, data/fg_stability_la.json): all 13 calibrated non-names stay non-names in all 41 reruns (each of the 31 anchors left out; 10 runs with 10% of anchors relabelled at random). With KU-RO itself left out, the model still classes KU-RO as a non-name at p 1.0 (a held-out check on the best-known Linear A term). Stability: rerun the Linear A model with each anchor dropped in turn and with 10% of anchors relabelled at random; report which of the 13 confident non-names keep their class in every run (robust list).
- [ ] G20 Non-name context: the 13 confident non-names should stand more often in heading or total position (doc_frame roles) than names, and more often next to logograms; a check on features the model used only partly - report as consistency, not independent evidence.
- [x] G21 THE GENRE FACTOR DOES NOT CARRY THE LINEAR A RESULT (10 Dec, NO_GENRE / GENRE_SHUFFLE runs of `co/fg_anchor_la.py`): with the genre factor removed or document genres shuffled (2 seeds) the name/non-name split and the crosssite check are unchanged (difference 0.33-0.34, p 0.0001-0.0007; leave-one-anchor-out persons 26-27/27). In Linear A the split comes from slot patterns learned from Linear A's own anchors; the genre layer (mostly 'other', 276 of 371 documents) adds nothing measurable there, unlike inside Linear B archives (G11/G12). Genre swap test: assign Linear A documents random genres (keeping counts) and rerun; if the name/non-name split and the crosssite check survive unchanged, the genre factor is not what carries the Linear A result.
- [x] G22 LIBRARY CHECK (10 Dec, data/fg_nonnames_literature.json; preprints not used): of the 13 robust non-names, 5 agree with published non-name readings (SA-RA2, A-DU, KA-PA, KU-PA, SA-MA), 3 disagree (MA-DI a personal name in Kadmos 2008 and CUP 2026; DA-RE a presumed place and *306-TU an entry in a name list, Younger 2024), 3 unclear (SA-RU, RE-ZA, *21F-*118: non-name readings only in preprints), 2 without any reading (TE-RI, A-RI). So the list is not clean: at least 3 of 13 are likely names. Earlier notes: checks in progress (data/fg_nonnames_context.json): literature in our proposal set - SA-RA2 'recipient' (Schrijver 2014), A-DU 'recipient' (Pope 1958) and 'transaction' (Younger 2024; Salgarella 2025), KA-PA 'total' (Gordon 1957; Pope 1958); the other 10 have no published category in proposals_verdicts.json (check the wider library and lexicons before calling them new). One recorded scribe only: *306-TU, TE-RI, *21F-*118 (TE-RI and *21F-*118 are nonetheless at 2-3 sites). Paper-ready statement: 'Learned only from Linear A's own anchors, a slot model separates names from non-names; its non-names travel between sites 3.4x as often as its names (p 0.0005, frequency-stratified), and 13 words are robust non-names (SA-RA2, A-DU, DA-RE, MA-DI, KA-PA, SA-RU, SA-MA, *306-TU, KU-PA, RE-ZA, TE-RI, *21F-*118, A-RI).' Before using it: check each of the 13 against the literature (credit where already proposed as terms) and against site/scribe concentration (a non-name used by one scribe only may be a local name).
- [x] G23 HALF RIGHT (10 Dec, `co/fg_nonnames_context.py`, data/fg_nonnames_context.json; 10,000 draws of names matched on document count): the 13 non-names stand on signature people lists far less often than names (13.8% of their documents vs 33.1%, p 0.0001) - as predicted; but they stand on accounts with KU-RO / PO-TO-KU-RO LESS often (27.7% vs 40.8%, p 0.019) - the opposite of the prediction: totalled accounts in Linear A are mostly lists of names with amounts. SA-RA2 sits on aromatics/dye documents (9 of 20); most non-names stand directly before a number or logogram (0.6-1.0 of uses), like commodity or entry words. Archaeological partner: where are the 13 non-names found (rooms, object types, genres)? Prediction: concentrated on HT Villa magazine accounts and on balanced accounts with KU-RO, not on people lists - a test of what kind of terms they are.
- [ ] G24 What kind of non-names: the 13 split by context into commodity-like (before logograms on goods documents: SA-RA2 with aromatics) and heading/entry terms (before plain numbers); test whether the commodity-like ones co-occur with specific logograms more than frequency-matched words (each word x logogram pair, permutation over documents).
- [x] G25 (10 Dec, `co/totals_genre_lb.py`, data/totals_genre_lb.json): Linear B tablets with to-so / to-sa are mostly land tablets (E series, 46% vs 8% of numbered tablets) and bronze allotments (Jn, 15% vs 1%) - lists of named holders with amounts, like the Linear A totalled documents (people lists 23% vs 5% of documents, aromatics 23% vs 13%). In both scripts totals go with lists of named holders and their allocations. Names on totals: Linear A totalled accounts are mostly name lists (G23); Linear B check - are Linear B totalled tablets (to-so) also mostly personnel lists? If yes, totals mark personnel accounting in both scripts.
- [x] G26 FAILS (10 Dec, LISTF runs): a list-length feature (entries per document) changes nothing - Linear B gate balanced accuracy 0.57 / 0.74 (without: 0.59 / 0.74); on Linear A all 13 non-names keep their class, MA-DI, DA-RE and *306-TU included. The model cannot tell names standing before numbers in contribution lists from terms in that slot. Why the misses: MA-DI, DA-RE and *306-TU stand directly before numbers in contributions lists - the slot pattern of terms. Test whether adding a 'list-run' feature (entry inside a run of name-like entries) learned inside Linear A moves them back to names without losing the 5 agreed terms; Linear B check first (persons inside contribution lists vs commodity words).
- [x] G27 (10 Dec, `co/names_vs_terms_lb.py`, data/names_vs_terms.json; wide key, words before numbers/logograms in half their uses, places left out): the only feature that separates persons from terms at BOTH Linear B sites is the number of documents (persons on fewer: AUC 0.385 Pylos, 0.283 Knossos; p 0.0035, 0.001). Logogram concentration (Pylos only, 0.681) and first position (opposite directions at the two sites) do not carry. In Linear A the 13 non-names average 6.0 documents against 1.5 for the name anchors, so the model's non-name side partly tracks frequency; the crosssite check was stratified by documents and still holds, but frequent names like MA-DI and DA-RE (6-7 documents) are the expected errors of this cue. Names vs terms before numbers: in Linear B, persons and commodity/term words that both stand before numbers differ in (a) recurrence across documents of the same series, (b) co-occurrence with a single logogram type, (c) word length; find which of these separates them inside Pylos, then test it as a Linear A feature learned from anchors (the G26 failure).
- [x] G28 (10 Dec, MEANEV / NOLEN / STRATLEN runs of `co/fg_anchor_la.py`; Linear B gate with mean evidence per use: balanced 0.51 / 0.70): removing frequency changes nothing, removing length removes everything - see G14 retraction. Frequency-matched rerun: retrain the Linear A model with anchors and test words matched on document count (drop the document-count signal by stratified sampling) and see whether any non-name survives at 0.8; the survivors are the words whose slot pattern, not their frequency, marks them.
- [~] G29 BLOCKED: Linear A has no non-name anchors on administrative documents beyond KU-RO, KI-RO (two signs) and PO-TO-KU-RO; with the length feature removed the anchor model has no signal (G28, NOLEN). The formula words sit on votive objects, outside the administrative documents, so they cannot break the shortcut there. The anchor model is parked until new non-name identifications exist. Length-safe Linear A anchors: the model needs non-name anchors of several lengths; without them it cannot be run on Linear A. Candidates that are not two-sign words and not literature-derived findings: libation-formula words on votive objects (A-TA-I-*301-WA-JA, JA-SA-SA-RA-ME, I-PI-NA-MA, SI-RU-TE) as a 'religious' class; test whether adding them breaks the length shortcut (Linear B check: shortcut test with anchors whose lengths are drawn from the Linear A anchor lengths).
- [x] G30 (10 Dec): earlier Linear A word-class results mostly survive the length check. roles3 (outside labels, nearest centroid) uses length as one of nine features; without it leave-one-out accuracy is 0.690 vs 0.714 (shuffled 0.26, p 0.0001 both), though its two-sign predictions shift (transaction 22 -> 15 of 32). The evidence store's length factor is calibrated on Linear B and shows no two-sign shortcut (two-sign words at 0.8: 91 names vs 20 non-names). combined_kinds has no length input. Only the P15 anchor model (G14) was carried by length. Length check on every earlier Linear A word-class result (roles3, combined_kinds, kind_ensemble, evidence store): rerun each with length features removed and with length-stratified tests; report which survive.
- [x] G32 (10 Dec, `co/fg_degree_lb.py`, data/fg_degree_lb.json): the shared-word gain lives in well-connected documents. Pylos documents sharing words with 21+ others (368 of 935): 60.1% -> 79.6% (+19.6 points); degree 6-20: +3.6; degree 0-5: none. Knossos: 2,150 of 3,267 documents share no word at all and even its well-connected documents gain only +1 point. Linear A: 342 of 516 documents share no word, 40 have degree 21+, so the forecast gain for Linear A genres is small (at most about 8 documents). Why one direction: Knossos tablets are already well classified by signature (65%) and its people lists are short, scattered tablets with few shared words; test whether the shared-word tie helps only where documents share many words (gain by documents' shared-word degree, both sites).
- [x] G31 (10 Dec, `co/la_genres_fg.py`, data/la_genres_fg.json): the Linear B-validated genre model changes 27 of 516 Linear A genres, 15 of them among the 40 well-connected documents; almost all changes go TO 'other' (32 of the 40 well-connected documents end as 'other'), pulled by hub words shared with many documents (KU-RO, KI-RO and frequent names). Not trustworthy as it stands.
- [x] G33 THE GAIN IS THE HUBS (10 Dec, `co/fg_hub_lb.py`, data/fg_hub_lb.json): with Knossos-tuned weights fixed, Pylos genre accuracy is 62.8% with all words in the tie, 55.1% without words on 50+ documents, 54.7% (= signature only) without words on 20+. The gain comes from frequent genre-specific terms: ko-wo / ko-wa (boys, girls: people lists), o-na-to, ko-to-na, pe-mo, e-ke, e-ke-qe (land tenure: E series), to-so-de. Linear A's frequent words (KU-RO, KI-RO, frequent names) cross genres, which is why the tie pulls Linear A documents to 'other' (G31). Prediction for Linear A: only genre-specific frequent words help; candidate test G34. Hub words: drop words found on more than H documents (H = 10, 20) from the shared-word tie; Linear B check (does the Pylos gain survive or grow without hubs such as to-so?), then rerun G31 on Linear A.
- [x] G34 (10 Dec, data/fg_hub_lb.json, data/la_genres_fg_conc.json): restricting the tie to words whose documents concentrate in one SIGNATURE genre (>= 0.5; measured without truth) keeps two thirds of the Pylos gain (60.1% vs 62.8% all words, 54.7% signature; >= 0.7 keeps nothing). On Linear A the same restriction leaves 104 tie words and changes only 8 of 516 genres (mostly room ties at Haghia Triada), so Linear A genres stay essentially at their signature values. The factor graph cannot currently add to Linear A document genres. Genre-specific Linear A hubs: keep in the tie only frequent words whose documents concentrate in one signature genre (e.g. SA-RA2 on aromatics documents, 9 of 20); Linear B check: does a tie restricted to words with genre concentration >= 0.5 (measured on signatures, not truth) keep the Pylos gain? If yes, rerun G31 with it.
- [ ] G5 Prediction: words tied across many documents (shared-word factor) move most; words on one document stay at their prior (the sparsity limit found in P10).

## Plan P16: length-free cues from what held overnight (standing rule; drafted 10 Dec 04:05Z)
What held on Linear B: findspot carries genre (I5); names cluster in one findspot (I7); frequent words specific to one
kind of document tie documents together (G33/G34). Each gives a cue that does not depend on word length (the G14 trap).
- [x] H1 FAILS GATE (10 Dec, `co/room_spread.py`, data/room_spread.json; 10,000 shuffles within document-count strata): room spread does not separate persons from terms in Linear B - Pylos 0.37 vs 0.40 (AUC 0.47, p 0.52), Knossos the opposite way (persons 0.36, terms 0.25). Names cluster by room (I7), but so do terms, because whole series are stored by room. Haghia Triada: KU-RO and KI-RO are spread over 4-5 rooms (0.63, 0.58), name anchors 0-0.67 - not usable without a gate. Room spread: personal names stay in one findspot, terms (totals, commodities, titles) spread across rooms. Linear B gate: among word types on 3+ documents of one site, the share of documents in the word's commonest findspot separates persons from terms (AUC, permutation), controlling for document count. Then Linear A (Haghia Triada tablets): KU-RO, KI-RO and the name anchors as a check; the words it marks as spread.
- [x] H2 FAILS GATE (10 Dec, `co/genre_concentrated_words.py`, data/genre_concentrated_words.json): among Linear B words on 5+ documents, those concentrated in one signature genre hold MORE persons (21% of 76) than spread words (11% of 53; p 0.96 for the predicted direction) - shepherds and smiths recur on their own kind of tablet. The top concentrated words are terms (ko-wo, o-na-to, pe-mo), which is why the tie worked (G33), but concentration alone does not mark terms. Linear A has only two such words outside 'other' (SA-RU, KU-NI-SU, both names in the evidence store). Genre-concentrated frequent words are terms: in Linear B, word types on 5+ documents whose documents concentrate in one signature genre (>= 0.5) are mostly terms (ko-wo, o-na-to, pe-mo) rather than names; gate by gold class. Then the Linear A list of such words as candidate document-specific terms (SA-RA2 on aromatics documents is one).
- [~] H3 NOT RUN: H1 and H2 both fail their Linear B gates, so there is nothing to combine. Combined cue: room spread + genre concentration + document count in one logistic model learned on Linear B persons vs terms, tested across archives (Knossos -> Pylos) - only if each cue carries across archives (the G11 lesson).

## Plan P17: the scribe as a prior (standing rule; drafted 10 Dec 04:15Z)
Findspot passed as a genre prior (I5). Scribes specialise in Linear B (one hand writes one series), so the hand should be
a second document-level prior, independent of word length and of the answer key.
- [x] K1 PASSES, STRONGER THAN FINDSPOT (10 Dec, `co/scribe_prior_lb.py`, data/scribe_prior_lb.json; leave-one-out, 1,000 bootstrap resamples of scribes): genre recovery Pylos 76.5% (signature) -> 88.0% with the scribe (+11.5, 95% interval 3.0 to 17.0), Knossos 65.7% -> 85.7% (+20.0, 16.2 to 28.6); findspot alone 83.8% / 74.1%; scribe + findspot 86.1% / 83.3% (backing off through findspot first loses a little). Permutation test (10 Dec, `co/prior_perm_lb.py`, data/prior_perm_lb.json; labels shuffled among a site's documents, 10,000 each): scribe gain Pylos +0.115, Knossos +0.200, findspot gain Pylos +0.072, Knossos +0.084 (this rule's backoff differs slightly from I5's), none of 10,000 shuffles reaches any of them (p < 0.0001). Caveat: Linear B hands were partly grouped with series in mind, so some of this is built in. Linear B: leave-one-out genre recovery with signature + scribe, signature + findspot, and all three (as in I5); bootstrap over scribes.
- [x] K2 BORDERLINE (10 Dec, `co/scribe_genre_la.py`, data/scribe_genre_la.json): 102 Haghia Triada documents with a scribe (23 hands); scribe x signature genre beyond findspot, chi-square 233.5, p 0.069 (10,000 within-findspot shuffles). Suggestive specialisation: Scribe 9 mostly people lists (8 of 17), Scribe 2 aromatics (5 of 10), Scribe 8 oil/figs/rations (5 of 8). Linear A: does the Haghia Triada scribe predict the signature genre beyond findspot (association test, permutation over documents within findspot)? If yes, the scribe enters the document layer of the factor graph.
- [x] K4 (10 Dec, TIEKEY=scribe runs of `co/factor_graph_lb.py`; quick setting): an UNSUPERVISED scribe tie (documents by one hand pull together, no answer key) helps where the room tie barely did: Knossos-tuned weights on Pylos, scribe tie alone 54.7% -> 59.1% (room tie alone 55.2%), with shared words 64.2% (room version 62.8%), people recall 0.82. Pylos-tuned on Knossos: no gain (64.9%), as before. The hand is the better tie for the document layer.
- [x] K5 (10 Dec, data/la_genres_fg_scribe.json): the scribe tie on Linear A (with the concentrated-word tie) changes 10 of 516 genres, 5 of them to people lists (HT9b, HT10b, HT98a, HT135a, ZA8); untestable inside Linear A, listed as output only.
- [x] K6 NO EFFECT ON WORD CLASSES (10 Dec, TIEKEY=scribe run of `co/fg_transfer_lb.py`): using the scribe tie for the genres that feed the word-class layer leaves within-archive class accuracy unchanged (Pylos 60.8% vs 61.3% with the room tie; Knossos 83.3% both). Better genres at Pylos (K4) do not reach the word classes.
- [x] K3 NOT SUPPORTED (10 Dec, `co/scribe_kuro_la.py`, data/scribe_kuro_la.json): only one Haghia Triada hand writes 2+ people lists (Scribe 9); its other documents carry KU-RO less often (1 of 9) than other hands' (17 of 81), p 0.91. Prediction: hands that write people lists at Haghia Triada also write the documents with KU-RO more than other hands (personnel accounting is one office), testable once K2 holds.

## Plan P18: hand spread (standing rule; drafted 10 Dec 04:40Z)
Room spread failed (H1) because series are stored by room; but a term is used by every office, a name mostly by the
office that manages the person. Scribes stand for offices better than rooms (K1, K4).
- [x] L1 PREDICTION REVERSED, CONSISTENTLY (10 Dec, `co/hand_spread.py`, data/hand_spread.json; within document-count strata): persons are written by MORE distinct hands per document than terms, at both Linear B sites - Pylos 0.65 vs 0.38 (AUC 0.755), Knossos 0.65 vs 0.41 (AUC 0.73). The predicted direction fails (p 0.998 / 0.96), but the reverse effect is the same at both archives: a scribe repeats his series' terms across his own tablets, while a person turns up on a few tablets by different hands. Haghia Triada agrees in the same reversed direction on the few words testable: QA-QA-RU (name anchor) 3 hands on 3 documents, KU-RO 12 hands on 24 (0.5), KI-RO 6 on 8 (0.75). Hand spread: among word types on 3+ documents, terms are written by more distinct hands than persons on the same number of documents. Linear B gate (Pylos, Knossos; AUC within document-count strata, 10,000 shuffles), then Haghia Triada (23 hands): KU-RO, KI-RO and the name anchors as a check.
- [x] L3 SAME DIRECTION, TOO FEW WORDS (10 Dec, `co/hand_spread_check_la.py`, data/hand_spread_check_la.json): at Haghia Triada evidence-store names are written by more hands per document than non-names, as in Linear B, but only 17-21 words qualify (3+ documents with a scribe): 0.77 vs 0.69 at label_p >= 0.8 (p 0.75), 0.76 vs 0.55 for any label (p 0.37).
- [x] L2 NO CONSISTENT GAIN (10 Dec, HANDF runs of `co/fg_anchor_em_lb.py`, Linear A-shaped anchors, 5 draws): with the hand-spread type feature (weight 2) balanced accuracy is 0.585 at Pylos (0.591 without) and 0.751 at Knossos (0.736 without). Most anchors and test words are on fewer than three documents with a known hand, so the feature is usually missing; it can only help frequent words. (revised: direction now fixed by L1, so the next test is confirmatory) hand spread with persons-more-spread as a factor in the word-class layer; gate: learn its weight at Knossos, test at Pylos (and reverse) with Linear A-shaped anchors as in G12; it must raise balanced accuracy and must not depend on length (NOLEN check). If L1 passes on both Linear B sites: hand spread as a factor in the word-class layer (length-free, answer-key-free), gated as in G12 with Linear A-shaped anchors.

## Plan P19: rescuing 'other' documents (standing rule; drafted 10 Dec 05:00Z)
- [x] M1 (10 Dec, `co/rescue_other.py`, data/rescue_other.json): an answer-key-free rule gives a signature-'other' document the commonest non-'other' signature genre of the same scribe's other documents. On Linear B the scribe rule is informative but not net-positive: rescued genres are right 15.6% (Pylos, 173 documents) and 49.1% (Knossos, 960) against 3.2% / 8.3% by chance, but most signature-'other' documents really are 'other' (73% / 68%), so rescuing all of them costs more than it gains. The room rule is no better than chance at Pylos (4.9% vs 5.8%). Linear A: the scribe rule would give 44 Haghia Triada 'other' documents a genre (aromatics 18, oil/rations 12, people 7) - a candidate list with the Linear B hit rate attached, not a finding.
- [x] M2 DOES NOT CARRY (10 Dec, `co/rescue_trust.py`, data/rescue_trust.json): at Knossos rescues are trustworthy when the scribe's other documents are dominated by one genre (dominance 0.75-1: 0.88 / 0.63; dominance 1.0: 0.75 / 0.74; below 0.5: under 0.06), but at Pylos the same cells fail (dominance 1.0: 0 of 13 and 1 of 13; the chosen rule 'dominance 0.75-1, no numerals' 3 of 5). No rule carries across archives; at Haghia Triada no document falls in the chosen cell. Not pursued further (more tuning would be post hoc). Which 'other' documents to rescue: on Linear B, does a rescued document's size (entries, numbers present) predict whether the rescue is right? If a rule picks out the rescues that are right at >= 0.6, apply it to Linear A.

## Plan P20: shared vocabulary between scribes (standing rule; drafted 10 Dec 05:10Z)
- [x] N1 HALF PASSES (10 Dec, `co/scribe_vocab.py`, data/scribe_vocab.json; Jaccard overlap, 10,000 genre shuffles over scribes): same-genre scribes share more vocabulary at Knossos (difference 0.006, p 0.0003, 79 scribes) but not at Pylos (0.001, p 0.24, 25 scribes). Haghia Triada (15 scribes with 3+ documents): 0.003, p 0.36; same-room pairs do not overlap more (-0.004). The effect is tiny even where significant; not usable as a tie. Scribes who write the same kind of document share more vocabulary than scribes of different kinds, beyond what document counts explain (Linear B gate with true series genres; Jaccard overlap of word sets, permutation of genre labels over scribes). If it holds, Haghia Triada scribe pairs with high overlap are candidates for one office, and word overlap becomes a scribe-level tie.
- [x] N2 (same run): no same-room vocabulary signal at Haghia Triada. Linear A: Haghia Triada scribe pairs by vocabulary overlap vs their signature genres and rooms (archaeological partner: same room = same office?).

## Plan P21: comparing the two administrations (standing rule; drafted 10 Dec 05:35Z)
- [x] O1 (10 Dec, `co/scribe_specialisation.py`, data/scribe_specialisation.json): scribal specialisation, measured the same way in both scripts (leave-one-out: a document's signature genre predicted from the same hand's other documents, minus the site's commonest genre): Haghia Triada 0.13 (21 hands, 100 documents); Linear B subsamples matched in hands and documents per hand: Pylos 0.139 (95% 0.04 below zero to 0.33), Knossos 0.127 (-0.04 to 0.30); Haghia Triada sits at the middle of both (47% / 52% of draws below it). Minoan scribes at Haghia Triada were about as specialised as Mycenaean scribes, within wide limits.
- [x] O2 INCONCLUSIVE (10 Dec, `co/hand_mobility.py`, data/hand_mobility.json): share of hands with tablets in 2+ findspots - Haghia Triada 0.52 (21 hands, tablets only), between matched Pylos 0.75 (0.62-0.91) and Knossos 0.34 (0.19-0.52). With the Portico nodules included it falls to 0.18 (nodule-writing hands stay in Portico 11/Room 13). Findspot granularity differs too much between the three sites for a firm comparison. Office size: number of hands per findspot and documents per hand at Haghia Triada vs matched Linear B rooms; were Minoan offices smaller (fewer hands per room) or did hands move between rooms more (hands found in 2+ rooms)?

## Plan P22: replication at the other Linear A archives (standing rule; drafted 10 Dec 05:50Z)
- [x] Q1 Scribal specialisation (O1 method; LASITE runs of `co/scribe_specialisation.py`, data/scribe_specialisation_Khania.json and _Zakros.json; the key 'haghia_triada' in those files holds the named site): Khania -0.05 (4 hands, 42 documents), Zakros -0.13 (5 hands, 24 documents); matched Linear B intervals span about -0.3 to +0.45, so both are uninformative. Phaistos has no recorded scribes. The Haghia Triada result (O1) cannot be replicated with the hands recorded elsewhere.
- [~] Q2 COVERED BY EARLIER WORK: Khania roundels carry seals but no recorded scribes, and the seal -> mark association was already measured (kappa 0.32 at Khania vs 0.85 at Haghia Triada, P7/N6); no new test possible on the same documents. Sealing-side replication: Khania roundels carry seals (khania_seals.json); is one seal as tied to one kind of commodity mark as one hand is to one genre at Haghia Triada (seal->mark kappa was 0.32 at Khania vs 0.85 at HT)? Compare with the scribe->genre association on the same documents where both exist.

## Plan P23: word type in the factor graph without length (owner 9 Dec: "word type should also be part of it"; drafted 10 Dec 05:58Z after the G14 length retraction)
- [x] R1 Quantity after the word (1 / 2-9 / 10+ / none) carries class beyond length: `co/lengthfree_cues_lb.py`, data/lengthfree_cues_lb.json; conditional MI given length stratum against classes shuffled within strata, 10,000: Pylos p 0.0001 (LOO 0.546 -> 0.609), Knossos p 0.20 (0.611 -> 0.622). Passes at Pylos only.
- [x] R2 Next token (logogram / number / word / end): p 0.0001 at both (LOO KN 0.611 -> 0.682, PY 0.546 -> 0.671), BUT opposite directions: Knossos persons are followed by a word (176 of 215), Pylos persons by a logogram (94 of 129).
- [x] R3 First word of the document: p 0.0001 at both, again opposite: Knossos persons are headings (192 of 215, one-person tablets), Pylos persons are not (119 of 129, lists).
- [x] R3b (added after the first run) Transfer: naive Bayes fitted on one archive, scored on the other. KN -> PY: length alone 0.424, + quantity 0.487, + next 0.263, + head 0.375 (commonest on PY 0.49). PY -> KN: 0.429, 0.605, 0.244, 0.247 (commonest 0.611). The strong within-archive cues REVERSE across archives (tablet format, not language); only the quantity cue moves in the right direction and it still does not beat the commonest class. Same lesson as G11: word-type cues must be learned inside an archive.
- [x] R4 PASSES (06:01Z; NOLEN in `co/fg_anchor_em_lb.py`, data/fg_anchor_em_lb_nolen.json, 20 draws, anchors 20/10/3/6): balanced accuracy WITHOUT length is higher than with it: Pylos 0.511 -> 0.564, Knossos 0.726 -> 0.884 (anchors only; chance 0.25). Length was hurting on Linear B too. Original text: G12 gate without length: the anchor-EM of `co/fg_anchor_em_lb.py` with the length feature removed (env NOLEN) at Linear A anchor size; prediction: balanced accuracy stays above chance at both sites (it no longer can lean on KU-RO-type short anchors).
- [x] R5 (06:02Z, NOLEN run of `co/fg_anchor_la.py`, summarised in data/fg_anchor_curve_lb.json): Linear A has 27 person anchors, 1 place anchor (PA-I-TO; SU-KI-RI-TA is not on an administrative document used here) and 3 transaction words; leave-one-anchor-out balanced 0.31 (chance 0.33), classes 755 person / 7 place / 4 transaction. The layer cannot work, and R6 shows why: it is the missing place anchors, not the method. Original text: Linear A: if R4 passes, how many of the 766 words reach a leave-one-out-calibrated 0.8 for any class without length, with KU-RO and KI-RO dropped from the anchors; prediction from G28: very few (4 non-names), i.e. Linear A anchors are too few for a word-type layer; then the honest output is the anchor-size curve (how many anchors would be needed), measured on Linear B by thinning.
- [x] R6 (06:02Z, data/fg_anchor_curve_lb.json; person vs place only, because transaction and religious words run out at 10+ anchors): without length, 3 anchors per class already give balanced 0.78 at Pylos and 0.85 at Knossos (with length 0.72 / 0.76); 15 per class 0.85 / 0.89. EM on top hurts at Pylos (0.54-0.67). So Linear B needs about 3 known places and 3 known persons per archive; Linear A has 1 accepted place. Original text: Anchor-size curve on Linear B (no length): balanced accuracy vs number of anchors per class (3, 5, 10, 20, 40), 5 draws each, per archive: the number of known Linear A words that a word-type layer would need.

- [x] R7 FAILS (06:03Z; CANDPLACES in `co/fg_anchor_la.py`, data/fg_anchor_la_r7.json): only RI-KA-TA joins PA-I-TO (the Dikte forms are not on administrative documents), leave-one-anchor-out place 0 of 2, balanced 0.31, 2 predicted places, crosssite p 0.57. The place layer stays empty. Original text: Candidate place anchors (pre-registered 06:02Z): add the 'candidate' places of data/anchors_map.json that occur on Linear A administrative documents (RI-KA-TA and any others) as place anchors, NOLEN, anchors only. Prediction: leave-one-anchor-out place hit rate above 0 and balanced above 0.5 over person/place; independent check: predicted places are found at 2+ sites more often than predicted persons, within document-count strata (the crosssite test, p < 0.05). If it fails, the place layer stays empty and the paper says so.
- [x] R8 NEITHER (06:03Z; `co/ht_format_profile.py`, data/ht_format_profile.json): HT person anchors (15 types on HT documents) are followed by a bare number inside a list in 67% of uses; Knossos persons head their tablet before a word (53%), Pylos persons sit inside a list before a logogram (53%). Jensen-Shannon distance HT-KN 0.71, HT-PY 0.69, KN-PY 0.67: Haghia Triada is a third format, as far from either archive as they are from each other (closer to Pylos in 68% of 2,000 bootstrap draws, not decisive). Class-blind, all HT words look more like Knossos (99.9%). So no Linear B archive gives a usable prior for cue directions. Original text: Which Linear B archive does Haghia Triada resemble? Slot-feature profile (next token, heading) of HT persons vs KN and PY persons (Jensen-Shannon distance); prediction: HT lists look like Pylos lists (persons followed by logograms/numbers), so Pylos-trained cue directions are the less bad prior.
- [~] R9 MOOT (06:04Z): the Linear A layer classes 759 of 765 words as persons (R7), so a person hit rate at other sites is the base rate by construction; nothing to test until a non-person class exists. Original text: Leave-one-site-out inside Linear A: train the NOLEN person layer on HT anchors, score the name-crib persons from Khania/Zakros/Phaistos (persons only, so hit rate vs the person base rate); prediction: no better than base rate, the Linear A version of R3b.

- [x] R10 FAILS (06:11Z; `co/people_lists_lb.py`, data/people_lists_lb.json): entries on VIR/MUL documents are not more often persons. Knossos +0.11 (p 0.07), Pylos +0.02 (p 0.37); at Pylos only 4.6% of such entries are persons (21% elsewhere). Lists that count people name GROUPS (places, trades: the women of a place, the rowers of a town), and individuals are written without a people sign. Original text: Heading-commodity cue (Linear B gate, pre-registered 06:04Z): entry words (followed by a number) on documents whose logograms include VIR or MUL (people) are persons more often than entries on other documents, within length strata; 10,000 permutations of the document's people-flag within sites; must hold at BOTH sites in the same direction (the R3b lesson). Unlike R2-R3 this cue is about what is counted, not where the word stands, so it should survive the change of tablet format.
- [~] R11 MOOT (R10 failed). Original text: If R10 passes: Linear A person anchors from entries of lists with VIR (and no other commodity), independent of the name cribs; check: overlap with name-crib persons above chance (hypergeometric), and the R6 curve says 3+ such anchors per class suffice.
- [x] R12 FAILS (06:11Z, descriptive): of the 11 words on seal-142 roundels only PA-SE-JA recurs on a Haghia Triada tablet (HT 93a, followed by 20 and a VIR-type sign). One word, not two; and by R10 a word counted in men is more likely a group or place than a person. Original text: The seal-142 roundel words (PA-SE-JA, TA-NI-KA, WA-DI-NI, ZU-DI-RA, KA-RE-RO, *333-DI-SU-KA): do any occur as entries of VIR lists on HT tablets? Prediction: yes for at least two, which would make the names-only roundels receipts for persons (I3).

- [x] R13 PASSES BOTH GATES, narrowly (06:12Z; added to `co/lengthfree_cues_lb.py`): within strata p 0.0001 at both sites, SAME direction: words whose number varies between uses are rarely persons (Knossos 4 of 50, Pylos 6 of 42; non-persons 92% / 86% against base 39% / 58%). Transfer beats both length alone and the commonest class, by little: KN->PY 0.493 (length 0.424, commonest 0.49), PY->KN 0.619 (0.429, 0.611). The first word-type cue that survives the change of archive. Most of its content is 'recurs with a number at all': among words with 2+ numbered uses, persons still vary less (0.67 / 0.55 vs 0.69-1.0). Original text: Quantity spread (pre-registered 06:11Z): a word type whose numbers vary across its uses (2+ distinct values) is more often a place or group than a person, within length strata; Linear B gate at both sites (10,000 permutations within strata) AND the R3b transfer test (fitted on one archive, scored on the other, must beat length alone and the commonest class). Quantities are about what is counted, not tablet layout, so this is the best remaining candidate to transfer.
- [x] R14 HALF (06:12Z): within strata p 0.0001 at both sites (recurring partners: never persons at Knossos), but transfer does not beat the commonest class (KN->PY 0.461 vs 0.49; PY->KN 0.605 vs 0.611). Original text: Stable partners (pre-registered 06:11Z): places recur with the same neighbouring entries (district lists repeat their order), persons do not. Feature: share of a word's co-entries (other entries on the same document) that recur with it on 2+ documents. Same two gates as R13.

- [x] R15 (ADDED AFTER R13, not pre-registered; 06:12Z) R13 applied to Linear A: 7 of the 27 name-crib persons recur with numbers (all with varying values: TA-NA-TI, PA-JA-RE, DI-DE-RU and others); Linear B persons do so at 4.9% (17 of 344), binomial P(>= 7 of 27) = 0.0003. Either Haghia Triada lists the same persons repeatedly (allotments, as its format suggests, R8) or some name-crib 'persons' are not persons. R13 cannot be applied to Linear A until this is settled.
- [ ] R16 (pre-registered 06:12Z) Deciding R15: if the 7 recurring crib persons are real persons listed repeatedly, their documents share a genre and a findspot more than other pairs of documents with the same words (repeat allotments in one office); if they are mis-cribbed terms or places, they spread across sites like the non-name words (crosssite share at 2+ sites above the person rate 0.32 of R7). Measure both; whichever pattern holds decides, and if neither, R15 stays open.

## The plan: vocabulary as constraint optimisation

### 1. Formulation
**Variables.** For each word type w: kind k(w); class within the kind s(w); concept c(w) from a concept inventory
W, or NAME, or UNKNOWN; a split into stem and affix. Global variables: values of the few signs Linear B does not
fix (*301, *118, the P/J/Z series); a language hypothesis L (isolate, Anatolian, Semitic, Hurrian, Greek).
**Hard constraints** (an assignment that breaks one is thrown out):
- H1 arithmetic: a "total" must equal the sum above it where the text is whole; a "deficit" must not exceed it.
- H2 typing: a concept implies its kind; a kind implies the slots it may stand in.
- H3 one word, one meaning across sites (H-b is against); spelling variants share a meaning.
- H4 exclusivity: a concept such as "total" is carried by at most a few words; two words in one list are not
  the same concept.
- H5 abstention is always allowed: UNKNOWN and NAME have a fixed, calibrated prior cost, so the optimiser
  is never forced to invent a meaning.
**Soft constraints** (factors). Each is a log-likelihood ratio *measured on Linear B*, never a hand-set weight:
`score(assignment) = Σ_factors log LR`. Families, with what we already know about each:
| Family | Factors | State |
|---|---|---|
| S statistical | slot/usage kind model; list homogeneity; quantity size (1 = person, large = goods, fractions = measures); role stability; affix families (I-/A-/JA-, final e, -JA); rank–frequency match to the concept prior | usage, lists and quantity size calibrated (unit lists → person or title 72%, a lone 1 means nothing; '100+ → place' withdrawn: no transfer); the rest to build |
| G graph | siblings in a list share a class; same stem → related meaning; variants → same meaning; same hand, seal or tablet series → same domain; derivation X / X-JA → place | lists 79% vs 27% on Linear B; derivation works; heading→entry and frames carry nothing (dropped) |
| P place | named place within 30 km of the findspot; site-bound unit entries are persons; words crossing sites are terms, not names; the formula's slot 2 is sanctuary-specific | place rule and "names stay home" measured; cross-site factor calibrated 8 Dec (`co/crosssite.py`): Linear B words at both Knossos and Pylos are places 3 of 76 against 52 of 155 at one site; persons no different in the hand key (13% vs 12%). But Knossos and Pylos are 300 km apart, Linear A sites share an island, so use only as a weak factor against 'place' |
| C cultural | concept inventory per genre with prior frequencies; goods known at the site from archaeology and logograms; later Cretan cult names; Egyptian and Near Eastern mentions of Keftiu/Kaptara goods | to build (phase 2) |
| L language | Linear B sound values; Minoan names kept at Knossos; Greek -o adaptations; loanword candidates; a weak cognate prior per language hypothesis, weight = its measured LR (about 1.3–2 at this size) | name matches hold; cognate LR measured in steps 11–13 |
**Objective for search:** the summed log LR. **Objective for reporting** (owner, 8 Dec): every artifact of 4+
words gets its own sense score in 0–1; the global score is the power mean with exponent −2, so one gibberish
artifact pulls it down hard. Both are reported, with the list of artifacts that stay gibberish.
**Output is a distribution, not one answer:** per word, the share of solutions (annealing runs, bootstrap of the
evidence) giving each kind/class/concept, calibrated on Linear B, plus an **evidence ledger in bits**: which
factors contributed how much. A kind needs ~2 bits, a class ~4, a concept among 200 ~8; a hapax in a list has
about 1. The ledger shows which words can be settled at all and what evidence would settle the next ones.

### 2. Gates (nothing reaches Linear A without them)
- G1 admission: on Linear B gold, the true assignment scores at least as high as anything the search finds with
  that factor added (the step-10 test, `analysis/truth_test.py`). A factor that fails is dropped or re-specified.
- G2 (first pass 8 Dec, `co/gate_blind_lb.py`: store's combination blind on Linear B — 90%+ right 92%, 80–90% right 73%,
  70–80% right 85%; quote the 90%+ count; 9 Dec Knossos-only variant: 90%+ right 92%, 70–80% 89%) blind Linear B: the whole pipeline run on Linear B with the words made opaque, at Linear A's size and with
  a Knossos-only (name-heavy) variant; report accuracy per level (kind, class, concept) and calibration.
- G3 (8 Dec, `co/gate_cross_archive.py`: rates agree between Knossos and Pylos taken apart — unit lists 71/77%, list
  neighbours 81/81%, frequent persons 7/10%; no corpus outside them is usable yet: needs a key for Thebes; 9 Dec `co/cypriot_bed.py`: the Cypriot corpus gives a Greek (Marion, Kurion) vs non-Greek (Eteocypriot, Amathus) pair in one syllabary — form matching barely separates them, 1.23x vs 1.17x, so it stays excluded; next: sound profiles on the pair) second test bed, so factors are not tuned to Greek: the Cypriot syllabary (in pyaegean) and one non-Greek
  account archive (Ugaritic or Akkadian administrative texts with glosses, from open data).
- G4 scrambled-corpus and shuffled-lexicon controls for every Linear A run.
- (9 Dec: list factor on Linear A anchors undecidable — 15 of 16 anchors in lists are persons; `co/list_vote_g5.py`.)
- G5 transfer (added 8 Dec after step 17): a factor or solver that passes on Linear B must also beat the commonest
  kind on Linear A's own outside-labelled words, leave-one-out, before its output is used.

### 3. Phases (tick with date; a phase ends with a finding, a notes entry and a big-picture review)
- [ ] **P0 Foundations.**
  - [x] (8 Dec, `analysis/co/evidence.py`: 268 rows for 191 words; 61 words at 80%+ with a flat prior; hit rates are posteriors, so do not multiply them by a prior — P2 must measure likelihood ratios) Evidence store: one table `data/evidence.json` — (word, factor, value, log LR, source finding) — built
        from the existing outputs (roles3, kind_ensemble, list_calibration, total_words, proposals_verdicts,
        word_network, derivation_pairs, prosopography, knowledge facts, geo tests).
  - [ ] (9 Dec, lexicon review: 280 of the 328 words at 80%+ occur once or twice. On Linear B, list votes put rare words in the
        class 'name' right 100% of the time (`co/coarse_by_uses.py`) — but every rare word in our key comes from the shepherd/place
        tablet formats, so the key has no rare goods or term words and the rare-word rate is untested against non-names (hand key
        alone: no word with 1-2 uses). Needed: rare non-name Linear B words (vessel and furniture names of the Ta series, spice and
        ingredient words of Ga/Un, textile qualifiers) in the key, then re-measure. Same evening: 40 descriptive words of the inventory
        series (PY Ta, KN Sd/Sf/So, PY Sa/Sh, KN Ra; `lb_gold_series.RARE_OTHER`, 5 of 5 overlaps non-names in the hand key) added;
        30 occur 1-2 times. In 846 vote events none of them was voted into 'name': list votes do not turn rare descriptive words into
        names. Still untested: a goods or term word standing inside a list of names (as KI-KI-NA after NI on HT 88).
        Tested the same night (`co/single_list_votes.py`): pretending each Linear B key word was seen in one list only, non-names
        are voted 'name' 25% of the time (44% when 3+ unanimous votes), names 93%. One-list P(name | vote) = 0.70 for 3+ unanimous
        (against 0.94 pooled), 0.875 for 1 unanimous, 0.95 for 2 unanimous. evidence.py now uses the one-list rates for words seen
        1-2 times: KI-KI-NA 0.94 → 0.70 and MA-RU drop below 80%; 326 words stay at 80%+, held by other factors.)
  - [~] (8 Dec: hand key 191 → 231, now complete for words with 6+ uses bar ~25 doubtful ones; `lb_gold_series.py` adds 216 rare words (185 shepherds, 31 places) from the Knossos sheep-tablet format, 26 of 30 agree with the hand key. Caveat: format-derived labels are circular for slot-based factors — use them for sound, affix, list and site factors. 9 Dec: Pylos Jn and Knossos As formats added, series key 326 words, 32 of 36 overlaps agree; gates re-run and hold. Next: Pylos An/Cn, Knossos V) Larger Linear B gold: from 191 to 800+ words with kind, class and concept (standard Mycenaean readings;
        pyaegean's Greek lexicon and the Linear B–Greek cognate list help), split Knossos/Pylos.
  - [x] (9 Dec, `co/factors.py` → `data/factors.json`: six usage factors measured identically on Linear B and Linear A; Linear B likelihoods shrunk toward Linear A anchors, m = 10 fixed in advance; **G5 passed**: leave-one-out 78% vs 56% commonest kind (Linear B tables alone 56%; 76% vs 62% without religious anchors; shuffled anchor kinds 47%); 80%+ bin right 79%. Fed to the evidence store only for words with no usage/list/anchor row: ledger 360 → 617 words, names at 80%+ 154 → 166. Naive Bayes is over-confident: use its LOO bin rate, not its probability.) Factor interface: `analysis/co/factors.py` (each factor: applies(word), log LR table, Linear B fit),
        `analysis/co/solve.py` (annealing with restarts, exact for small sub-problems), `analysis/co/gates.py`.
        (8 Dec: `co/solve.py` = message passing along lists; passes G1 at weak coupling, fails G5 → not used.
        Next: learn per-kind likelihoods from Linear A's own anchors with shrinkage toward Linear B; more anchors.)
- [ ] **P1 Kinds and classes as a joint problem.**
      (9 Dec, `co/classes.py` → `data/classes.json`: 164 words with a class from measured results — 82 individuals (unit lists), 21 groups (people counts), formula verb/object/fixed/variable (slot 2), total/owed/balance/assessment/heading; shown in the annotations. Classes rest on single sources. G1 for the cascade (`co/class_check_lb.py`): 'individual' right 38-54% vs chance 13-24% (p < 0.0001); 'group' 89-92% but chance 75-87%; 'total' not testable in Linear B. Rates attached to the classes. Place-derived forms (`co/derived_place_lb.py`): exact-suffix pairs: only the allative -de marks its base as a place (73% vs 15%); plain -ja/-jo/-te pairs do not; the ethnic pattern with vowel change (`derivation_pairs.py`, 20 of 31) does, and is the only derivation evidence the store uses.) Re-derive kinds with all S, G, P factors at once (target: from
      (9 Dec: 159 types with a fine kind at 80%+, 154 more with class 'name' at 80%+ (target 150+ met for kind, uncalibrated for classes). Classes still open. Published readings now a separate layer (`co/literature_readings.py`, 50 words, secure/perhaps/pair/proposed) with conflicts flagged, e.g. KI-KI-NA, qi-tu-ne, MA-KA-RI-TE as headings.)
      65 to 150+ types at 80%+, calibrated). Add classes: person / recipient group / title; place / ethnic;
      total / deficit / heading term; formula verb / deity / dedicant; goods qualifier. Each class needs G1.
      (`co/transaction_fields.py`: accounting terms by position — KU-RO total; KI-RO and five rarer in-list amount words;
      heading terms U-MI-NA-SI, MA-KA-RI-TE; the usage model's ~70% 'transaction' words on sealings are wrong.)
      (8 Dec, `co/name_vs_group.py`: name vs designation is NOT separable by goods-sign-after, quantity size, tablet
      count or position — Linear B 50–62% leave-one-out; Linear A 'goods sign follows' 5 of 9 designations, 26 of 31
      names. Needs another kind of evidence: morphology, or headings that name a group.
      `co/ending_classes.py`: endings separate titles from names in Linear B (73% vs 49%), but Linear A list persons end
      like the anchored names (p 0.66): no designation class visible.)
- [~] **P2 Concept inventory and cultural priors.** (8 Dec, `co/concept_prior.py` → `data/concept_prior.json`: 15 fields
      (9 Dec: `site_goods_test.py`: excavated production does not predict the goods a site's tablets record, p 0.83 over 5,040 permutations of 7 sites — the tablets track what passed through an office, so archaeology is no per-site prior.) (9 Dec: archaeology per site started — `site_context_data.py` → `data/site_context.json` (16 findspots: buildings, uninscribed finds, production, cult) and `site_life.py` → goods recorded vs production evidence; leads: wine at Zakros/Phaistos presses and pips, cyperus at Khania, metal absent from the clay records. Affix test `affix_ti_ja.py`: -TI/-TE and A-/I- are real affixes; JA- only in the formula. State of the art from Salgarella's 2025 talk in `notes/state-of-the-art.md`.)
      from the Linear B hand key with token shares, overall and in farm-goods documents; 23 of the 25 commonest
      words there are terms, not names; frequency prior gated and admitted for words on 6+ tablets (`co/frequency_prior.py`:
      Linear B persons 8–14%, Linear A anchors 1 of 8); offering texts sorted by spread (`co/offering_classes.py`: 5 core words, 144 of 154 types on one object only);
      still to do: Near Eastern accounts (9 Dec: Oracc's administrative corpora are refused by the shell proxy and did not load in the
      browser pane; the ANEE Neo-Assyrian word file has no genre labels, too noisy for an accounts prior — needs Oracc access), archaeology of goods per site, concept-level glosses.) Build W per genre (accounts, offering texts, inscribed
      vessels and jewellery) from Linear B, Ugaritic/Akkadian accounts and votive texts, and Aegean archaeology:
      concept, kind, expected rank and share of tokens, typical slot, typical quantity. Test the prior on Linear
      B with half the gold held out (9 Dec, `co/concept_prior_heldout.py` → `data/concept_prior_heldout.json`: fit P(field | frequency band) on half of 583
      Linear B farm-goods documents, score the other half, 1,000 splits: +0.054 bits per key word (5–95%: −0.04 to +0.14), most-likely-field
      accuracy 23.8% vs 22.4% for the base rate; gain in 83% of splits. Frequency alone barely tells the field: the concept prior stays a
      share-of-tokens description, not a per-word factor in the evidence store). Emotions and abstractions enter only with their measured (near-zero) rate.
- [~] **P3 Language priors as hypotheses.** (8 Dec, `co/language_test.py`: meaning-constrained matching finds Greek in
      Linear B, 24 fitting matches vs 10.6 shuffled, p 0.0001, with a New Testament lexicon; power 36% / 74% / 97% at
      20 / 40 / 80 terms. Linear A vs Greek: 1 vs 1.3. Step 23, `co/language_hyp.py`: lexicons in `~/Downloads/linear-a-lexicons/` (fetch through the
      built-in browser from cdn.jsdelivr.net/gh/<owner>/<repo>@<commit>/…, raw.githubusercontent blocks fetch);
      control ok (Linear B: Greek 24 vs 10.6, Hebrew 11 vs 7.9 n.s.); Linear A: Greek 4 vs 4.6, Hebrew 2 vs 2.8.
      Blockers: (a) candidate lists of 139–503 glossed words are useless — large lists so far: Greek (Dodson), Hebrew (Strong), Akkadian (Oracc via ANEE, Zenodo 4646662: Linear A 2 vs 1.3,
      n.s.); Luwian now in (eDiAna 9 Dec; Melchert's CLL 1993 parsed 9 Dec, 766 lemmata, null: LA 1/6, wide 2/28 vs 1.7), Hittite glossaries in; still thin: Hurrian; (b) only ~15 Linear A terms have a
      field; 40+ needed.) Run the solver once per language hypothesis, with that language's
      lexicon as a prior on concept choices, and compare total evidence against the same lexicon shuffled.
      Power first: how big a Bayes factor does blind Linear B give for Greek at Linear A's size?
- [~] **P4 Linear A runs.** (8 Dec baseline, `co/artifact_coverage.py`: 104 artifacts of 4+ words, mean share of words
      (9 Dec: every object annotated (`co/annotate.py` → `annotations.html`, colour green→red): 1,582 of 1,710 checked against Younger's edition (`co/edition_check.py`, `co/edition_notes.py`: 208 documents' commentary summarised), SigLA (`co/sigla_check.py`) or by hand (`co/hand_checks.py`, 30 faces); 128 marked not cross-checked. Corpus fixes in `co/corpus_corrections.py` (*304/*308 shown as 'olive oil' on 29 objects, aligned sign by sign; 4 totals) and `co/tokens.py` (MA+RU wool monogram). SigLA-only documents added (`co/sigla_additions.py`: THE 7-12 etc.) and annotated (1,722 objects). artifact_coverage: mean read 0.47, 25 of 104 dark, power mean 0.049; after the usage factors (9 Dec night) 0.48, 55 half read or more, still 25 dark (19 accounts, mostly Zakros, Khania, Arkhalkhori; 5 votive). ZA 15 'lead' is published (Schoep 2002).)
      with a kind at 80%+ = 25%, 33 artifacts with none, harsh global mean 0.036.
      Dark artifacts are mostly outside Haghia Triada (25 of 48 there, 8 of 56 at HT): no anchors at those sites.
      (9 Dec: why they stay dark — 87% of the word tokens on the 25 dark artifacts occur on that artifact only, against 52% on the 55
      half-read ones; any evidence that needs a word to recur cannot reach them. Only slot and quantity evidence within the document,
      or new finds at Zakros, Khania and Arkhalkhori, can move them: a ceiling, not a backlog.)
      Token hygiene in `co/tokens.py` (goods/vessel signs tokenised as words). Raise these numbers.
      `co/readings.py` → `data/readings.json`: a kind-and-position reading of each artifact with its KU-RO check, on lexicon.html. `co/totals_solve.py` → `data/totals_solve.json` (step 35): one rule (since previous KU-RO or KI-RO) gives 9 of 32 exact, 13 near, chance 0.7; per-tablet rule choice adds 2; totals decide only the 1/2 sign. Possible lead: ZA 15 a+b entries 95.5 vs the two totals 78 + 17 = 95. Step 36 `co/goods_fields.py` (negative): a word tied to one goods sign is no likelier to be a goods word (LB 24% vs 22%); not a factor.) Full solve; lexicon with marginals and bit ledger; per-artifact scores and the
      gibberish list; comparison with every published proposal (which the optimiser prefers, and why). (9 Dec `co/proposals_vs_store.py`: 74% of 97 testable proposals agree with the store vs 34% shuffled; persons/places agree, goods etymologies and Younger's minor transaction terms are the open conflicts.)
- [~] **P5 What would help most.**
      (9 Dec: KN Zg 58's row of six fraction signs is the only direct evidence for fraction order — our totals leave every value tried at 8-9 exact totals; 160 documents carry 485 fraction signs. Value: high for fractions, low for words. Ring: few parallels with known sign groups.) (8 Dec, `co/voi_anchors.py`: per site, what one new anchor reaches — Zakros 21 words,
      (9 Dec: recent finds surveyed, `notes/recent-finds.md`: KN Zg 57/58 ivory (about 119 signs; six fractions in a row on the handle; no full transliteration yet, edition in Anetaki II), RILA-S1 (2024; 1,534 documents) not yet compared, Myrtos-Pyrgos 2024 catalogue.)
      Palaikastro 12 of 13, Tylissos 8 of 17; Khania needs five. `co/voi_signs.py`: *301 22 word types, *118 17, *21F 13, *306 11; 52 signs
      touch 182 types; `co/sign_variants.py`: variants cannot fix a value (calibration 6 of 44). `co/voi.py` → `data/voi.json` (step 37): on LB at LA size ten anchors ≈ fifty tablets ≈ +1.3–1.5 settled key words; tablets more reliable (93% vs 71%); new anchors can split votes. Step 38 `co/list_rules.py`: checked — the current rule still beats independent votes and adjacent-only neighbours (KN↔PY); kept. KN Zg 58 done 9 Dec. Bilingual (9 Dec): +1.3 settled kinds per ten words (small), but ten glossed words lift the language test's power from about 49% to 68% (large) and fix sign values. Scribe-seal (9 Dec, `net/power_seal_deposit.py` → `data/power.json` scribe_seal_deposit): a new Linear A deposit with about 9–12 nodules carrying a legible seal
      and an attributed hand (3–4 seals, 3 nodules each) decides Haghia Triada's practice against Thebes's (false alarm under 3%); Thebes Wu has 29.
      Language side (9 Dec, `net/candidate_power.py` → `data/power.json` language_screen_size): a small corpus of the same language is
      recognised by the word-shape screen (nearest corpus is Greek, Knossos or respelled Homer) in 80% of draws at 20 word types, 88% at 30,
      99% at 60 (Linear B Pylos as the known answer, 23 candidate corpora). So an Eteocretan word list of 30–60 types would be enough to
      test whether Eteocretan continues Minoan. But the surviving corpus is five certain inscriptions (Dreros, Praisos; Duhoux 1982),
      two of them partly without word division: well under 20 reliably divided word types (Dreros gives about eight). Below the
      screen's size, so Eteocretan cannot be tested this way unless new texts are found.
      Done for Khania (9 Dec, `net/scribe_seal_khania.py`; seals from SigLA document pages, `data/khania_seals.json`): 34 objects, kappa 0.44
      (roundels only 0.60), inside HT at Khania's profile (0.26-0.79), far from Thebes 1.0 — a second Linear A deposit agrees. Still to do: the future-finds list.) Value of information: for each kind of new evidence (a reading of KN Zg 57/58,
      a personnel list outside Haghia Triada, a bilingual, an undeciphered sign's value), the expected gain in
      settled words. Feeds "where to dig" (`data/power.json`) and the hypothesis graph's future finds.
- [~] **P6 Site.** (8 Dec: evidence-store kinds shown on each word page as 'is probably a …' with probability, factors and bits, via
      (9 Dec: annotations page with filters and per-token evidence; site panel shows the archaeological context. Findings page: each finding lists the published
      claims it repeats or tests (data/priors.json, preprints excluded), with filters 'Repeats published work' 24 / 'Tests a published claim' 39 / 'No published counterpart found' 35.)
      knowledge facts; `lexicon.html` (standalone page, linked in the nav): sortable lexicon from data/evidence.json and the per-artifact
      table from data/artifact_coverage.json; network view: 9 Dec, each word page draws its neighbours in the accounts from data/word_network.json.) Lexicon page: every word with its distribution, its evidence in bits and its artifacts; an
      artifact page with the reading and its sense score; the network as a view.
Measures of success: types with a calibrated kind at 80%+ (now 65); types with a class; concepts at 70%+ beyond
the handful accepted today; share of 4+ word artifacts above chance; an honest Bayes factor per language.

### 4. Open items carried over
- Proposal sources still to add: (Younger's edition now read from academia.edu through the built-in browser, 9 Dec; local text in ../linear-a-papers/txt), Davis 2026 chapters, Duhoux,
  Best, Owens, Palmer, Georgiev, Nagy; fringe proposals as a negative control. KI-RO's in-list position needs a
  rule fixed in advance. PO Zg 1 reading (Dimopoulou, Olivier & Rethemiotakis 1993, BCH 117: an LM IIIA clay statuette from Poros) not yet seen.
- Earlier directions 1–7 and the 8 Dec to-do list: `notes/directions-and-todo-until-2026-12-08.md` (all first
  passes done).

## Pipeline
- Working copy: `~/Downloads/linear-a-atlas` on the Mac through `device_bash` (`~/mnt/Downloads/linear-a-atlas`
  in that shell). Python: `~/venv` (uv; pyaegean 0.80.0, numpy 2.5.3, scipy, networkx, pandas); if the session
  is new: `uv venv -p 3.12 ~/venv` and `VIRTUAL_ENV=~/venv uv pip install pyaegean==0.80.0 numpy==2.5.3 scipy
  networkx pandas`. Run `export ATLAS_ROOT=$PWD` first (scripts default to `/home/claude/linear-a-atlas`).
  Calls stop after 45 s and background jobs die with the call: vectorise, or save partial results in chunks.
  The cloud copy `/home/claude/linear-a-atlas` is stale after 5a07109; use it only for long computations.
- Corpora: `aegean.load('lineara'|'damos'|'cypriot'|'sigla')`. Linear B gold kinds: `analysis/lb_gold.py`.
  Downloaded lexicons and name lists (cloud only): `/home/claude/dl/lex`, `/home/claude/dl/names`.
- Site (9 Dec): four tabs, place → text → word → evidence (`#/place/<site>`, `#/text/<id>`, `#/word/<w>`, `#/evidence/<section>`); show current facts only, no correction history. Creator credit: Nikolaus Correll, AME, University of Notre Dame.
- After any change: `co/evidence.py` → `co/dictionary_build.py` → `co/annotate.py` → `lexicon_site.py` when the dictionary changes; `findings_add.py <file>` → `publication_status.py` (re-attaches the literature labels) → `pvalues_build.py` → `knowledge_build.py` → `hypotheses_build.py`
  → `bigpicture_build.py`; `node --check assets/js/app.js`; new data files get a line in app.js FILES.
- Downloads: the Mac's built-in browser (institutional access to Cambridge Core and De Gruyter; ≤1 request per
  few seconds); files land in `~/Downloads`. The Mac shell has no network; the cloud shell reaches GitHub only.
- Notes: `notes/big-picture.md` (state), `notes/2026-12-08-constraint-optimisation.md` (report on steps 16–32), `notes/2026-12-08-meaning-search.md` (steps 1–15),
  `notes/progress-log.md` (history and every lesson learned; append there, not here).

## No preprint citations (owner, 9 Dec 2026, 16:29 local)
The paper does not cite preprints (Zenodo, SSRN, OSF, arXiv-only, Humanities Commons and similar unreviewed works, including Goi 2026). They stay in the 'preprint' tier of data/priors.json as overlap to check, never as sources.
