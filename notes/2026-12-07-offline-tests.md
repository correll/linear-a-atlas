# Offline hypothesis tests, 7 December 2026

Two hours of work on data already in the repository: no new downloads. Every result below is a finding on the
site (Findings → Recent) with its numbers, controls and data file. Scripts are in `analysis/` (see
`analysis/README.md`).

## The main new method: signs that keep company

Each syllabic sign is described by the signs that come before and after it inside words, and by where it
stands in the word. Two signs with similar profiles "keep the same company". Linear B (Greek, values known)
and the Cypriot syllabary (Greek, a different script) serve as controls.

- **Linear B consonants group in Linear A.** A sign's closest match shares its Linear B consonant 21% of the
  time against 7% chance (p 0.004, frequency-stratified). This is hard to reconcile with "the Mycenaeans
  kept only the shapes" (owner's H-a / H5). Caveat: in the main transcription it leans on the R, N and W series
  (without R: p 0.05; without R and N: p 0.10); on SigLA it survives without all three (24% vs 10%, p 0.03). Split by site, neither half shows it
  clearly (Haghia Triada 13.5% vs 9.5%, p 0.30; other sites 5% vs 7%), and words of 3+ signs alone give
  17% vs 9% (p 0.11). Status set to open and its weight in the hypothesis graph lowered to 1.
- **Vowels do not.** In Linear B and in Cypriot, same-vowel signs also group (from Greek endings); in Linear A
  they do not, even at equal sample size and with merged vowel systems. Only the I-signs keep together.
- **Some series are suspect.** R, N and W hang together in both scripts; P (the tightest series in Linear B)
  and Z are among the loosest in Linear A (new lead hypothesis H33).
- **As a predictor** the method gets a held-out sign's consonant right 23% of the time (3× chance) and places
  RA₂ with R, QA with K and TA₂ with J, as their Linear B values rya, kʷa, tya predict (on SigLA only
  RA₂ and *306→Q repeat).
- **One language.** Company structure correlates between Haghia Triada and the rest of Crete (r 0.47) as
  much as between Knossos and Pylos (r 0.44–0.58), and hardly between Linear A and Linear B (r 0.08).
- **Hieroglyphic and the Disc** read with Davis's values do not show Linear A's company structure
  (r 0.06 and −0.16, against 0.4–0.7 for Linear A samples of the same size).

- **Which values to trust.** A per-sign score (company in both transcriptions, word-initial rate, anchor
  words) ranks RO, DA, RE, TE, WA, RI, MA, TO, KU, KI as best supported and ZU, ZA, KE, JU, SE, ME, SU, JA
  as least (Statistics page; `data/value_support.json`). Descriptive.

## Linear B as a check on our own methods

- The rule "followed by a number ⇒ name" picks common words (ko-wo 'boys', me-zo-e 'larger') as often as
  names in Linear B; headings are almost all names. The Linear A label is now "local entry word".
- Same-hand vocabulary sharing at Knossos: +20 points (Haghia Triada +6.6 once the two faces of one tablet
  are not counted as a pair; +8.5 before). Faces of one tablet also inflated a content-based hand classifier
  (31% → 15%, chance 8%): check for this in any pairwise test.
- Prefix pairs: an A- excess appears in Greek too; the I- excess is specific to Linear A.
- Words differing in their last sign co-occur by site in Linear B (inflected forms), not in Linear A.
- Words change their slot between Knossos and Pylos without changing meaning, so a changed slot cannot show a
  local meaning (owner's H-b); future find T7 reworded.
- Random subsamples of a *vocabulary* break word families and gave a false contrast once; use whole-site
  vocabularies or samples of text.

## Administration and seals

- KI-RO heads lists of names with 1 each, closed by a KU-RO equal to the count (HT 88, 94b, 117a): fits
  'owing', like Linear B o-pe-ro ('owed, in deficit'). Entry-level p 1×10⁻⁷, tablet-level p 0.20. KU-PA₃-NU sits in three of these lists (3 of its 6
  documents; a lead found after looking).
- KU-RO audit split by damage: 7 of 14 totals balance on undamaged texts; two misses are by a fraction, two
  totals exceed everything on the face (carried totals).
- Within one tablet, HT 123+124a gives *308 at about a quarter of the olives to every recipient.
- Scribes differ in how often they write fractions (p 0.0003 shuffling entries, but only p 0.04 shuffling whole
  tablets, the fairer test).
- Nodule marks: KU/KA/SI/RO recur across many seals (a shared code), but each seal uses its own mix
  (χ² 51, p 7×10⁻⁶; replicated on the DBAS nodule catalogue). **Correction:** an earlier version today said
  the mix was the same on every seal; it had used the DBAS per-seal 'marks' field, which is not a nodule count.
  KU, KA, SI, TE are also tablet abbreviations, ZE and RO are not. The ring CMS II.6 11 also carries the words I-RA₂, SI-KA,
  DA-KA — frequent words the literature hardly mentions.

## Places and religion

- **Religious words begin with I- and JA-.** A third of word families on offering objects begin with I-, JA- or
  U- against a tenth on tablets (p 4×10⁻⁶), also with the libation-formula words left out (31% vs 11%) and
  with any one sanctuary left out; A- does not differ; Greek offering texts show no such effect. Most of
  these words have no bare form attested, so I-/JA- are not yet shown to be detachable prefixes.
  A- and JA- alternate on the same stems (A-/JA-SA-SA-RA-ME). Religious words are also longer (3.6 vs 2.9
  signs; in Linear B 3.7 vs 3.6). Religious word families also travel more
  between sites than administrative ones (0.73× vs 0.37× of their random spread); in Linear B it is the
  reverse (0.22× vs 0.50×): Greek offering lists are local, the Minoan formula is shared.

- The DI-KI-TE word is at home in Palaikastro (3 of 5 formula texts vs 1 of 21 elsewhere, p 0.014), the site
  of the Greek sanctuary of Diktaian Zeus.
- D~R alternation is enriched in Linear A (5.7×) but not Linear B (2.6×), as Davis's fricative D predicts;
  weak (p 0.03, does not survive correction), and the company predictor does not place D with R.

## Later in the session

- **Ligatures travel, words stay home.** Commodity ligatures (OLE+KI, GRA+PA, CYP+E…) on 3+ documents are
  shared between sites 58% of the time against 31% for words; Linear B ligatures are not more shared than its
  words (36% vs 34%). One notation for goods across Crete.
- **Fractions: hands, not sites.** Hands at Haghia Triada differ in fraction use (p 0.04 at tablet level);
  sites do not (p 0.20).
- **Hieroglyphic and the Disc fail the company test** with Davis's values (see above); the Disc's earlier
  pair test passed, so the two Disc tests now disagree.
- **Seal CMS II.6 11**: marks and full words share one deposit; GORILA assigns each mark to essentially one
  hand, but single-sign hands cannot be compared across signs, so this does not show who a mark names.
- The p-value ledger now skips numbers marked as comparison runs (`"kind": "control"`).
- **Endings.** Linear A word endings are as varied as word middles (last − middle entropy −0.02 bits); in
  Greek, in both Linear B and the Cypriot syllabary, endings are concentrated (−0.83 to −1.10), and Greek
  names alone show it too. Word + final-sign pairs: Linear A 1.8× chance, Greek 2.4–4.2×; Linear A's most
  enriched added sign is -ME (6 vs 0.6).
- **No copy-vowel spelling.** Neighbouring signs share a vowel 1.23–1.31× chance in Linear B (the empty vowel
  of a cluster copies the next one), 0.98× in Linear A. Greek also avoids two identical signs in a row
  (0.47–0.49× chance; Cypriot 0.08×); Linear A much less (0.81×: SA-SA, DI-DI, TE-TE).
- **Two-sign words** are 37% of Linear A word types (Greek 8–21%) and reappear inside longer words more as
  ends than as starts (Greek the reverse), as they would behind prefixes.
- **Replication on SigLA** (independent transcription, `analysis/*_sigla.py`): sign company stronger (35% vs
  8%); endings unchanged; Knossos names 6 vs 0.31 (p 0.0005, adds A-TI-KA); word-initial rates ρ 0.60 (final
  0.20); prefixes A- 9 vs 2.4 and I- 3 vs 0.9 (I- rests on few pairs); P series still loose (0.61); D~R 8 vs 2.1
  (p 0.05); last-sign variants not site-bound (61% vs 63%); vowel agreement 0.93×; Linear A words in Linear B
  7 vs 0.59; closer to Knossos than Pylos (0.395 vs 0.455); 81% of repeated words at one site (24% random);
  Haghia Triada vs rest company r 0.42. Findings carry a 'replicated on SigLA' badge.

## Prior-work check (local texts only)

Searched the 113 local full texts for each candidate result. What turned up:

- Linear A against Greek (endings, suffix pairs, vowel agreement): no earlier corpus-wide statistics found. Related ideas: Duhoux (1978) that Minoan used many prefixes; Davis (2026, ch. 2) on affixation as a test of Indo-European; Woodard (1997) on cluster spelling, which Davis (2026, sect. 5.4) looks for in six Linear A words. Davis's syllabotactic chapters test sign pairs inside words, not endings or vowel agreement. Looks new as a measurement.
- I-/JA-/U- in offering texts: Duhoux (1997) i- as 'to/in'; Owens (1999) ja-/a- as a laryngeal; Facchetti (1999) a (j)a- prefix; Thomas (Kadmos 2020) argues ja-sa-sa-ra-me is not i- + a-. None counts initials across all offering texts against the tablets. The count is new; the reading of it is not settled.
- Nodule marks by seal: Pope (1960) said no mark is tied to one seal and the marks are not abbreviations. Our result agrees on the first point but measures a strong partiality, and the abbreviation test (4 of 8, p 0.02) speaks against the second. Worth writing up as a direct reply to Pope. Hallager (2018) gives a Khania parallel.
- KI-RO: 'owed' is an old reading (Nagy 1963, Younger 2003); Hooker (1975) doubted it outside HT 123. The name lists add support; modest.
- Ligatures by site: Salgarella (2020) tabulates VIN ligatures by site; the all-commodity comparison against words seems new.
- Not checked yet: works not in the local set (Hallager 1996, The Minoan Roundel; Weingarten on Haghia Triada sealings; Schoep 2002 on administration). These are the most likely to overlap with the seal and nodule results.

## Evening: the knowledge graph

Asked to organise everything known about grammar and vocabulary into one graph, with rules that make new statements. Built `data/knowledge.json` (2376 statements: 360 from published work, 1222 measured here, 794 derived; 1088 things linked), and a Knowledge page.

- Literature layer (`analysis/knowledge_seed.py`): paraphrased claims with sources, from the local texts: transaction words (Salgarella 2025 summarising Schoep, Younger), affixes (Duhoux 1978/1997, Valério 2007, Younger 2015), names across scripts (Steele and Meissner 2017), Davis 2026 (phonology, VSO, cluster spelling, a conjectural reading of the libation formula), Thomas 2020, Schrijver 2014 and Corazza et al. 2021 (fraction values), Uchitel 2007 (personnel signs), Tomas 2014, Neumann (KI-KI-NA, NI).
- Measured layer: word roles, contexts, Linear B parallels, quantities after words, words that share tablets (seven communities; the libation formula comes out by itself as one), words written by one hand, signs and series (values, company, position, alternations), goods (counting, sites, ration ratios, goods recorded together), and every finding restated as a grammar statement with how it sits with the literature.
- Rules R1–R18: affix stripping, compounds, stem families, meaning carried through derivation, variants, commodity terms, names from Linear B, local variants, affix readings, disagreements, sign-value checks, sound hypothesis + alternation, name by ending, published multi-sign affixes (TA-NA-, -U-TI-NU), ligatures as kinds, converging evidence, competing readings.
- Distilled outputs: a lexicon (one line per word), converging evidence (26 word-kind convergences), disagreements and competing readings (KI-RO, J, H, D, A-SA-SA-RA-ME, JA-).

New findings from this work:
- affixinventory: prefix and suffix signs are enriched to the same degree in Linear A (2.2× / 2.3×); Greek is suffix-heavy (Knossos 2.2× / 3.4×, Pylos 2.6× / 5.6×; 18–19 suffix signs stand out against 1 in Linear A, also in size-matched Knossos draws). I- and -ME stand out on lineara.xyz; A-, SI-, KA- on SigLA. -TI and -SE are enriched on both.
- nameendings: persons in 'word 1' lists end in -RE/-RU 17% vs 6% (p 0.0013), -U 26% vs 13.5%, -A less; Knossos control finds Greek -o (67% vs 50%).
- Exploratory: a-i inside words commoner than at Knossos (p 0.05); e-u (Greek -eus) almost absent (1 word vs 62).
- Tensions now listed in the graph: SA-RA₂ (store bundle here vs a class of people, Schrijver), H = 1/3 (Schrijver) vs 1/16 (Corazza) and our HT 123 caveat, VSO (Davis) vs our formula-slot result, A- as prefix vs our Greek-level count, vowel harmony (Younger 2015) vs no vowel agreement here, Pope 1960 on countermarks.

Later the same evening:
- vowelposition (holds): e/o signs are 3.1× as common in the last syllable as the first in Linear A (SigLA 4.0×), against 1.7× Knossos and 1.3× Pylos; next-to-last 1.5× (SigLA 2.2×) against 1.0× in Greek. Quantifies Davis 2026 hyp. 19; new hypothesis node H34 (three basic vowels).
- Davis hyp. 22 (exploratory): n/r/s/t syllables are final-heavy in Linear A (22% → 59%) but also in Greek (19% → 45%); signs added to whole words are no more often n/r/s/t or e/o than final signs in general (63% vs 66%). Weak support at best.
- Rule R19 checks every published single-sign affix against the affix test: only -TI (and A-) stand out on both transcriptions; I- and -ME on one; -RE, -RO, -RU, -TE, -TU, -JA, JA- on neither.
- Tried and dropped: '-TI forms turn up at other sites than their bases' (3 of 5, but 59% for all suffix pairs).

### What the graph suggests testing next
1. -TI as 'from': the only published suffix that survives on both transcriptions; collect every -TI word with a place-name or person base and check the contexts (needs a reading of each document).
2. SA-RA₂: our counts (heads fixed bundles of goods, before commodity signs) against Schrijver's class of 100 ration receivers on HT 94; check whether SA-RA₂ entries ever behave like a count of people.
3. Fractions H and D: Schrijver (1/3, 1/5) against Corazza et al. (1/16, 1/6); our accounts data could score each assignment on the tablets whose sums are complete.
4. Name endings by site: do -RE/-RU persons concentrate at Haghia Triada only, or hold at Khania and Zakros lists too?
5. Word groups 4 (Zakros wine list) and 7 (HT 7, 87, 117): recurring personnel; check whether the same names keep the same order and numbers (a register copied between tablets).
6. Converging-evidence persons without a Linear B match (KU-PA₃-NU, TA-NA-TI, TE-TU, DA-RE): candidates for name endings and for H25.

## Night: testing every finding

Asked to test all findings. Each check is stored in `data/robustness.json` (script in `analysis/robust/`) and shown under its finding on the site ("Robustness checks"). 118 checks on 57 findings so far: 84 hold, 23 weaken, 11 not possible with these data.

Kinds of check: second transcription (SigLA); tablet faces merged; whole tablets shuffled instead of entries; leave one site or tablet out; split by site; split-half replication (documents split at random 20 times); frequency-matched nulls; Linear B positive controls at Linear A's size; batch-size sensitivity for nodules; ascertainment-bias sensitivity; other random seeds.

What changed:
- Data fix: pyaegean labels the 44 Zakros tablets 'Stone vessel'. `analysis/support.py` takes object types from objects.json; roles, genre and parse scripts patched and re-run (conclusions unchanged; role accuracy 78%).
- formula: the 'east Crete spells it differently' part is really Palaikastro (13 of 14 eastern occurrences) and is p 0.0075 by word but p 0.13 by inscription; title and hypothesis weight adjusted.
- kober: restated. Split by position, words that differ only in the last sign keep its consonant beyond chance (106 vs 83, p 0.0025; SigLA 57 vs 43.5, p 0.02; both halves 20 of 20), as in Greek but about half as strongly; nothing at word starts. Now open, not against.
- nodulemarks and rings set to open: the KU/KA/SI/RO mix by seal is lost if nodules came in batches of more than three; 6 of 7 cross-site rings is lost if rings were twice as likely to be traced.
- siteeconomy: the commodity mix holds with whole tablets shuffled (p 0.0004, now including Zakros), but only the cyperus scale difference holds with one value per tablet.
- KI-RO: within the same tablets, entries after KI-RO are 1 far more often than entries before it (25 of 38 vs 4 of 25, p 0.0001; worst leave-one-out p 0.009).
- SA-RA₂ bundles: order learned from the other tablets predicts the held-out tablet (29 of 39 pairs, p 0.002).
- Held: sound values and Knossos names under frequency-matched shuffles and with 4+-sign words only; sign position without vowel signs; phonotactics without shared words and against names only; votive initials within word lengths (odds ratio 3.9); quantities, accounts (glyph rebuild, both fraction systems), seal practice (batches up to 20), roundels, word roles (other seeds).
- Tried and dropped: collapsing runs of catalogue numbers as sealing batches (GORILA numbers nodules by seal and inscription, so runs are the editors' order).

Later in the night (reproducibility and more checks; now 175 checks: 140 hold, 25 weaken, 10 not possible):
- Re-ran about 45 analysis scripts. All committed numbers reproduce (exactly, or within permutation noise from Python's set ordering; `PYTHONHASHSEED=0` noted in `data/PROVENANCE.md`).
- Found and fixed three gaps where a data file had no saved code: the sign-company controls (`analysis/sign_neighbors_controls.py`), the series-cohesion table (`analysis/series_cohesion.py`) and the formula slots (`analysis/formula_slots.py`). Linear A numbers reproduce exactly; the Linear B comparison samples differ a little (P series 0.17 not 0.13; finding updated). Saved `analysis/glosses.py` and `analysis/affix_kn_subsets.py`. `prefix_lb.py` no longer rewrites its data file when imported; two scripts that sliced its source were fixed.
- Split-half replication (documents halved at random 20 times): vowel position, ending spread, Kober word-end pairs, name endings, vowel agreement, sign position, phonotactics, votive initials, D~R all point the same way in both halves 20 of 20 (or 19 of 20 for the affix balance).
- New results from the checks: in Linear A the e/o-at-the-end ratio grows with word length (2.4×, 3.9×, 7.3× for 3, 4, 5+ signs; Greek falls 2.0, 1.7, 1.2), which fits endings bringing e and o; affix pairs (word and word-plus-one-sign) are related words (same site 41–46% vs 28–29% for matched random pairs; 22% for pairs that only share two signs).
- Status changes: raised to holds: votive initials, vowel agreement, Kober word ends. D~R stays open (p 0.03 with 3,000 relabellings; fails the ledger correction). Ligatures vs words matched on document count: p 0.12 (weakens). Vocabulary distance: power 99% for a strong gradient (5× more sharing at 20 km than 100 km), 69% for 2.2×, so only a gentle gradient could have been missed.

End of the night: 180 checks on 57 findings (142 hold, 27 weaken, 11 not possible). Findings now: 24 hold, 26 open, 7 against, 2 corrections. Last additions: rations re-paired within the same entries (grain:oil p 0.0002, cyperus:figs 0.018, *304:oil 0.016, figs:wine 0.052); tablet size within one site (no scribe grouping at Haghia Triada or Khania); e/o at word ends not traceable to visible suffixes (32% vs 29%); consonant-keeping word-end pairs only weakly more related than others (38% vs 32% same site, p 0.12); the 'Linear A against Greek' table gained five rows.

## Second night: the five directions again

Direction 1 (anchors), new: **greekadaptation** (holds). Linear A words of 3+ signs with the final vowel changed to -o are Knossos Linear B words 13 times against 1.6 expected (SigLA 11 vs 1.3; Pylos 2 vs 1.1; -a 4 vs 0.5; -e 0). 7 of 13 Linear A forms end in -RE/-RU (8% base). Linear B forms sit in As/B/Dc/De/Dv personnel and shepherd lists. New candidate pairs: A-RA-NA-RE/a-ra-na-ro, A-TI-RU/a-ti-ro, KA-SA-RU/ka-sa-ro, KA-TA-RE/ka-ta-ro, QA-QA-RU/qa-qa-ro, SI-KI-RA/si-ki-ro, TA-NA-TE and TA-NA-TI/ta-na-to, A-KA-TA/a-ka-to, A-TA-NA/a-ta-no. Lead: KU-PA-RI (Petras) / ku-pa-ro 'cyperus'.
Tried (exploratory, `analysis/greek_derivation.py`): Linear A words with one extra sign in Linear B. No overall excess at Knossos (111 vs 120 expected); -ro, -to, -no and -ko stand out there (-ko 7 vs 1.2, p 0.0005, among about 30 signs), nothing at Pylos. Mostly two-sign stems, so left as a lead.

Direction 5 (joint model), new: **chdiscstructure** (open). Value-free word structure (length mix, how much the first and last sign positions differ): Cretan Hieroglyphic words look like Linear A words of the same genre; the Phaistos Disc does not. Genre matters: Linear A offering texts differ from Linear A accounts as much as Hieroglyphic does.

Direction 3 (word roles), new: **roles3** (holds). 42 Linear A words whose kind is known from outside Linear A usage (persons via Knossos Linear B names and Greek adaptations, places, published transaction terms, formula words). Nearest-centroid on usage features, leave-one-out: 71% vs 26% shuffled (p 0.0005), 67% without the -RE/-RU feature, 64% on features Linear B also has, 67% with 5-nearest-neighbours, 72% without the adaptation-only persons. Linear B positive control (59 words of known kind, Knossos + Pylos): 46% vs 25% (p 0.007; 73 of 100 size-matched subsets significant). Predictions for frequent unlabelled words go into the knowledge graph as `usage_suggests` and count as a line of evidence in R17 (convergences 30 → 40).

Direction 4 (power), new: about 60 persons (some 11 list tablets) outside Haghia Triada would test the -RE/-RU name ending with 80% power; today's 1 of 19 is not yet evidence against it (p 0.14).

Knowledge graph: the Knossos ivory sceptre (KN Zg 57/58) as document entities from the preliminary publication; three new future finds in the hypothesis graph (T15 the KN Zg 58 fraction sequence, T16 personnel lists outside Haghia Triada, T17 the KN Zg 57 reading).

### 10,000 permutations (owner's request, 8 Dec)

Every permutation test feeding the p-value ledger that ran with fewer than 10,000 draws was re-run at 10,000 (ledger: `data/perm10k.json`, 50 entries; helper `analysis/robust/setp.py` edits the finding and logs old → new p). No result crossed p 0.05 in either direction. Floors dropped (0.0005 → 0.0001) for roles3, greekadaptation, knossosnames, values, ligaturesites, vowelposition, signcompany (SigLA), siteeconomy, nodulemarks, onelanguage (SigLA), localmeaning. Changes worth noting:
- **alternations corrected**: the relabelling null gave every consonant pair the same expectation, so frequent consonants looked enriched (R~T and K~T as much as D~R). With each consonant's frequency kept (`analysis/robust/rb_alternations_freq.py`), D~R is 14 vs 9.1 (1.5×, p 0.07), 26th of 190 pairs; Knossos 5 vs 3.9. Davis's D~R is a weak lead at best.
- **affixinventory**: at 10,000 the A- prefix also passes correction (p 0.004, q 0.04), beside I- and -ME; Pylos now shows one prefix (E-).
- **rations** re-counted once per tablet with faces merged (`rb_rations_pertablet.py`): grain:oil 15 tablets p 0.001, figs:wine 10 p 0.001 (re-paired 0.06), cyperus:figs 0.006, *304:oil 0.010.
- **votiveinitials** A-/JA- stems p 0.013 → 0.004; **morph** I- 0.005 → 0.0003, A- 0.01 → 0.004; **suffixpairs** -ME 0.005 → 0.0001; **kober** 0.0025 → 0.0015.
- roles3 vectorised (10,000 leave-one-out runs in under a second); kNN check now counts neighbours tied at the 5th distance (identical usage profiles are common; tie-breaking had moved accuracy between 60% and 67%).

### Vocabulary test bench (direction 4 → toward a lexicon)

**vocabbench** (open): `analysis/vocab_bench.py` scores any word → meaning list by where the words stand on every document (total closes a list; person in a numbered list on clay; goods word beside its goods sign; place name within 30 km; formula word on an offering object), against the same meanings given to the 30 words closest in frequency (10,000 draws). Accepted readings 0.90 vs 0.50; 16 meanings from outside Linear A 0.68 vs 0.36 (p 0.0001); Semitic etymologies (Gordon 1975, S. Davis 1959) 0.48 vs 0.16 but chosen to fit known contexts; I-DA, TU-RU-SA, RI-RU-MA not near the proposed places; U-TI and SA-SA-ME lack their goods signs; libation glosses untestable beyond findspot. Single words almost never pass alone.
Tried: blind goods-loan test (`analysis/loan_goods.py`): Linear B words tied to one kind of goods vs their Linear A consonant look-alikes, 13% vs 11% (p 0.27); the same test inside Greek (Knossos → Pylos) has only 4 exact pairs (p 0.08), so it lacks power rather than showing absence.

### Can a lexicon be learned at all? (cross-validation, 8 Dec)

- **goodslexicon** (holds): guessing each word's goods from half the documents and checking on the other half works for Linear B at Linear A's size (held-out +0.50, 88 of 100 splits) but barely for Linear A (+0.15, 23 of 100; only ~10 words guessable). A word's *place* in the document (heads, closes a list, entry with a quantity) is the opposite: 68% right on held-out uses vs 35% shuffled, 100 of 100 splits, steadier than Linear B (63% vs 50%). Linear A words are defined by role, not by goods: goods are written with signs. Consequence for systematic vocabulary work: guess roles and kinds (person, place, transaction, formula), check arithmetic and places; goods meanings cannot be learned from this corpus.
- Bench v2: meanings-shuffled null (do the specific meanings matter?), a quantity may be a goods sign plus a number, totals checked by arithmetic where the text allows (KU-RO matches the sum above it in 57% of checkable cases vs 15% for similar words), Linear B control with 38 known words (0.45 vs 0.21 and 0.25, p 0.0001 both). The Linear B run exposed rule limits (to-so heads lines; genitive owners).
- Knowledge graph: 37 words with a stable role (`usually`), bench verdicts as `meaning_check` facts.

### Lead: words ending in an S-series sign look like place names

Among the 42 outside-labelled and 150-odd usage-classified words (roles3), words whose last sign is SA/SE/SI/SO/SU
are places 5 of 8 times against 15% for other words (one-sided Fisher p 0.008; S is the most place-like of 14
final-consonant series, so about p 0.1 after correction). The words: TU-RU-SA (labelled), A-SE, DU-RE-ZA-SE,
U-*34-SI, KU-NI-SU (usage only). This would fit the pre-Greek -s(s)- of Cretan place names (Knossos, Amnisos,
Tylissos; Linear B ko-no-so, a-mi-ni-so, tu-ri-so), but it rests on 8 words. Test again when roles3 can label more.
For comparison, Cretan place names in Knossos Linear B (pa-i-to, ku-ta-to, da-*22-to, ru-ki-to, ra-su-to, tu-ri-so, a-mi-ni-so, ko-no-so, ku-do-ni-ja, su-ri-mo, se-to-i-ja, u-ta-no, ri-jo-no) end in -to 5 times and -so 3 times of 13; in Linear A the T-final words are the next most place-like (4 of 13). Both fit pre-Greek -ss-/-tt- toponyms, but S and T were not chosen in advance.

### Final e

Word + e-sign pairs (31): -ME (6: SA-RA-ME, MA-RU-ME, I-JA-PA-ME, JA-SA-SA-RA-ME, A-SA-SA-RA-ME, A-RA-TU-ME), -RE (5: DU-RA-RE, A-DU-RE, A-TA-RE, PA-JA-RE, TE-JA-RE), -TE (6, incl. SI-RU-TE, A-DI-KI-TE-TE), -SE (4), -NE (3), -DE (2), -QE (2). -ME and -TE favour offering objects, -RE, -SE and -NE clay; too few pairs per sign to test genre.

## Corrections and lessons (found by checking our own work)

- 8 Dec: a run piped into `head` stopped before writing its JSON (lexicon_cv.json kept an older 20-split result while the finding quoted the 100-split run). Re-run without a pipe; data and text now agree. Rule: never pipe a script that writes data into `head`.

- The DBAS per-seal 'marks' field is not a nodule count; the nodule-marks finding was rebuilt and reversed.
- The two faces of one tablet are separate objects; in pairwise tests they inflate results (hand classifier
  31% → 15%; same-hand word sharing +8.5 → +6.6).
- Shuffling entries one by one overstates tests where entries cluster on tablets (fractions by hand
  p 0.0003 → 0.04).
- Random subsamples of a vocabulary break word families; use whole-site vocabularies.
- Older finding corrected the same way: KU-NI-SU on grain is 2 of 2 tablets (p 0.08), not 3 of 3 documents
  (p 0.024); the word-role counts also treat faces as documents (a trial re-run changes no role, drops 6 single-tablet
  words incl. PA-RA-NE; adopted: 125 words, Knossos check 3 of 3, Hogan 47 of 64; endings-vs-roles weakens to p 0.054).
- The sign-company result leans on the R series and on two-sign words and is unclear in each half of the
  corpus: now 'open', weight lowered.

## Site changes

Hypotheses page ranks future finds by how many statuses they would flip; findings carry added/updated dates
and a Recent filter; Statistics has a 'Linear A against Greek' table, sign-company heatmaps and a series
table; Literature lists frequent words the literature passes over, and word matching now handles subscripts;
the object panel flags lineara.xyz lines that carry interpretive glosses ('gives', 'this dedication') rather
than readings; the map's 'Word → place' layer links DI-KI-TE to the Diktaian Zeus sanctuary at Palaikastro.

## Tried and dropped

Night of 8 Dec (scripts in `analysis/dropped/`): suffixed forms vs their base, where each stands on the document (only 6 Linear A pairs with both forms used twice; in Linear B suffixed forms keep the base's role, so the test measures relatedness, not case); classifier-first vs classifier-second in two-word list entries (18 Linear A entries on 7 tablets; Linear B itself is mixed, p 0.13–0.40); blind goods-loan test (kept in vocabbench as exploratory: no power even inside Greek); fraction values from KU-RO totals (glyph text, contested signs tried at 16 values each): only 17 undamaged totals with 2+ entries, 4 with fractions, none with the contested H, D or B, so the totals cannot choose between Schrijver 2014 and Corazza et al. 2021.
roles3 per kind: recall person 72%, place 50%, religious 100%, transaction 78%; leaving any one kind out keeps the result (68–82% vs 33–36%, p ≤ 0.001), so the offering-object kind does not carry it.
LB to-so totals as calibration (almost all damaged); MM→LM IB vocabulary continuity (21 word types);
east/west and votive/admin company comparisons (too small); acrophony of abbreviations and of ligature
components (not separable from frequency); affixed-word share votive vs admin (34% vs 34%); writing density
by scribe (p 0.21, broken tablets); brute-force values for *301/*118 via Linear B matches (only 2-sign words
match).

## Next steps that need no new data

1. Extend the company method to sign *pairs* (ligatures) and to logograms, to type unknown signs.
2. Use headings (reliable names in Linear B) as the Minoan name list for anchor tests.
3. Seal CMS II.6 11: the abbreviation lead (I ↔ I-RA₂, SI ↔ SI-KA) needs nodule-level data on
   counter-marks or joins; deposit and GORILA hands cannot decide it.
4. Review older findings for comparison runs still counted in the p-value ledger (today's and the obvious
   Linear B ones are marked `"kind": "control"`).
5. Run the new language tests on the Knossos sceptre text (KN Zg 57/58) once its reading is entered.
6. Re-check older pairwise and permutation tests for the faces and entry-clustering issues. Done so far:
   tablet size (holds), scribe and goods (holds, smaller), KU-NI-SU loan (2 of 2, p 0.08), word roles (6 words
   drop; adopted), seal practice and nodule marks (batch caveat). Rations hold with one ratio per tablet; commodity pairs hold with faces merged;
   deposits need no change (faces could only have created the grouping that was not found).
