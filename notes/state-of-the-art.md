# State of the art, after Salgarella's 2025 overview talk (PSL "rare languages" series)

Our own summary of the talk the owner shared on 8 Dec 2026, in our words, followed by where each point stands in
this repository. The talk restates and updates her Element (*Writing in Bronze Age Crete: 'Minoan' Linear A*, CUP 2024).
The transcript stays outside the repository.

## What the talk says

**Corpus and tools.** About 200 administrative and about 200 non-administrative inscriptions in her count of
substantial texts (clay tablets, roundels and sealings, versus stone, metal and pottery, mostly cultic); the whole
corpus is short, fragmentary and repetitive. Standard edition GORILA (Godart and Olivier, five volumes), with a first
supplement for later finds (Del Freo and Zurbach). Images: INSCRIBE 3D models (Bologna) and RTI models (a Rome,
Heraklion and Milan project). Databases: SigLA (palaeography; mostly Haghia Triada tablets plus selected sealings and
non-administrative texts) and LAIF (her catalogue and finder, under construction). Interpretation: Younger's former
website, now as PDFs on academia.edu, and her Element.

**Signs.** GORILA lists about 200 simple signs, just under 200 complex signs and just under 50 measure signs, in
order of graphic complexity, a habit inherited from Linear B before its decipherment. She argues for classifying
Linear A signs by form, not function: a simple sign can act as a syllable or as a logogram depending on context;
complex signs act as logograms (ideograms, even semasiograms). Most simple signs occur at every site; some simple signs
occur at one site only. Nearly all complex signs occur at one site only, and are mostly one-off; but the ways signs
are combined into complex signs ('configurations') recur across sites. Her model: a shared core of simple signs plus
local, site-specific subsets; a new sign list should show the core, the local subsets, and the composition patterns.

**Methods.** Etymological comparison with known languages (weak: Linear B spelling rules allow many restorations of a
sign sequence, and loanwords mislead); palaeographic comparison of shared Linear A/B signs (homomorphs, read with
Linear B values; justified by the administrative setting of the script's adaptation, Steele and Meissner 2017);
combinatorial, context-based analysis (as for KU-RO = total); Davis's syllabotactic analysis; statistics.

**What is known of the language.** Five vowels; full syllabic series for a, i, u, incomplete for e, o; about twelve
consonant series. Place names that survive into Linear B (Dikte, Phaistos, Tylissos, Ida, Sybrita, Setoija); personal
names that Linear B adapts with Greek -o endings (Linear A -u and -e correspond to Greek -os, speculatively).
Affixes: -TI 'from, of' (TU-RI-SI-TI, from Tylissos); JA- 'to, at' (an object case in the offering formula); A-DU- as
a prefix. Transaction terms: KU-RO total (also KU-RA, DA-I), PO-TO-KU-RO grand total, KI-RO deficit/owed, U-MI-NA-SI
perhaps owed, A-DU assessment, KA-I-RO balance, perhaps KI-RA. Two words survive in Greek: MA+RU wool (Greek mallos;
the monogram becomes Linear B's wool sign) and the fig word behind NI (Cretan nikuleon, Neumann). Syntax: the offering
formula suggests verb-subject-object order (Davis 2013): verb ('give'), dedicant, object (JA-SA-SA-RA-ME, 'offering'),
then perhaps a clause asking a favour of the deity. Conclusion: Minoan is best treated as an isolate, probably native
to Crete, with agglutinative features.

**Why it resists.** Too little text, too short and formulaic, no literary or private texts (perishable media are
implied by flat-based nodules pressed on folded parchment or leather), and no bilingual. Decipherment is a matter of
degree: 'reading plus' (context, Linear B comparison, iconography) already lets us make sense of many texts.

**Worked example, HT 28.** A balance-ledger tablet: side a contributions, side b deficits, commodities in nearly fixed
order. Transaction words open paragraphs; JA-QI (JA-*21F), A-RU-DA-RA, I-TA-JA, PU-RA₂ and WI-DI-NA are argued to be
women's names; VIR+KA is a group of personnel (perhaps porters). Adding the two sides gives the original assessment:
grain 30, oil 25, figs 10, wine 16, plus wine 6 for the VIR+KA group.

**New find.** An inscribed hippopotamus-ivory object from Knossos (Anetaki plot, published January 2025),
inscribed on handle and head, probably cultic.

## Where we stand on each point

| Point in the talk | In this repository |
|---|---|
| Shared core of simple signs, site-specific local subsets | Reproduced with a frequency-controlled test: no simple sign shared with Linear B is single-site; Linear A-only simple signs 43% single-site vs 24% by chance (notes/2026-12-09-sign-sites.md). Linear B shows the same split for its logograms, so it reflects local accounting, not local scripts. |
| Nearly all complex signs single-site, mostly one-off | 75% of 99 composite logograms single-site (63% by chance, p = 0.0001); 55% occur on one document (analysis/sign_configurations.py). |
| Configurations shared across sites | Only partly testable without sign shapes. The components (GRA, OLE, VIN as bases; KI, PA, E, RA as added signs) recur at 2-6 sites, but no more than their pooled frequency predicts (p = 0.98). Her claim is about graphic arrangement; it needs SigLA's drawings. |
| Transaction terms | All in data/literature_readings.json, with strengths; our evidence agrees for KU-RO, KI-RO, A-DU, U-MI-NA-SI, KA-I-RO. |
| Place names, -TI, JA- | Place names in the literature layer. JA- in the formula is in data/formula_slots.json. A -TI 'from' test against our corpus is still to do. |
| MA+RU wool, NI figs | MA+RU is shared across 3 sites; KI-KI-NA (HT 88) disputed between our 'name' label and the fig word. |
| VSO formula | Our formula slots follow the same order; no independent syntax test beyond the formula. |
| HT 28 reconstruction | Our corpus reproduces grain 30, figs 10, wine 16¼ and VIR+KA wine 6; oil comes to about 27 with all oil ligatures counted, against her 25. The five women's names are now in the literature layer (proposed). |
| Isolate, agglutinative | Consistent with our affix inventory and the failure of our language-family scans; we have no independent test of 'isolate'. |
| New ivory object, Knossos 2025 | Not in our corpus yet. |
