# Analysis scripts

Each script writes the data files listed; findings quote their numbers. Corpora are loaded with pyaegean (`aegean.load`). Scripts marked * use absolute paths from the working machine (/home/claude/...) and need those adjusted to run elsewhere.

| Script | What it does | Writes | Corpora |
|---|---|---|---|
| add_literature_objects.py | Append Linear A documents known only from the literature to data/objects.json, flagged as provisional. Run after build_site_data.py. Readings are as cited in the source; check against the edition. | objects |  |
| alternations.py * | Which consonants alternate in Linear A? Word pairs that differ in one syllable with the same vowel (e.g. DA-x / RA-x). Davis's phonology predicts D~R (a dental fricative written d, heard near l/r) and PU₂~PU / P~W alt… | alternations | damos, lineara |
| analyze.py | Build the geographic + semantic dataset for the Linear A explorer. |  | lineara |
| anchors1.py * | Direction 1 + 2 (first pass): Minoan words preserved by other cultures, tested against Linear A. | sites | damos, lineara |
| arith.py | KU-RO / PO-TO-KU-RO arithmetic check on the Linear A corpus. |  | lineara |
| assoc.py | Word <-> context associations ('statistical side-by-side'). |  | lineara |
| audit.py |  |  | lineara |
| build_site_data.py * | Build the public data files for the site from the working outputs. Leaves out copyrighted material: no commentary text, no images (the site links to lineara.xyz for those). |  | lineara |
| ch_davis.py | Direction 5, Cretan Hieroglyphic: Davis (2026, Table 9.2) 21 CH/LB/LA homomorphs, tested on the complete index of CH sign groups (Civitillo, appendix to 'Cretan Hieroglyphic', CUP 2024), with three controls as for the… |  | damos, lineara |
| columns.py | Commodity-aware totals: 'KU-RO OLIV 93 J' is checked against the OLIV amounts only. |  | lineara |
| company_cypriot.py * | Method check on a third syllabary: Cypriot (Greek). Leave-one-out closest-context sign: same consonant / same vowel rates against frequency-stratified shuffles; Linear A and Linear B cut to the Cypriot size. | company_cypriot |  |
| company_matrix.py * | Export sign-company similarity matrices (Linear A, and Linear B Knossos text cut to Linear A's size) ordered by Linear B consonant series, for the heatmap on the Stats page. | company_matrix |  |
| company_regions.py * | One language? Sign-company similarity matrices built separately from Haghia Triada words and from all other Linear A words; correlation of the two matrices (over signs common to both) vs Linear B Knossos vs Pylos, wit… | company_regions, objects |  |
| context.py | Archaeological context for each findspot, and papers linked to sites. |  |  |
| dikte.py * | Among votive texts carrying libation-formula words, is the DI-KI-TE term concentrated at Palaikastro (site of the later sanctuary of Diktaian Zeus)? Fisher exact test, Palaikastro vs all other sites. | dikte, objects |  |
| disc.py | Phaistos Disc module. |  |  |
| disc_davis.py * | Direction 5: replicate Davis's (2026, ch. 8) test that the Phaistos Disc writes the Linear A language, using his own 14 Disc/Linear B/Linear A homomorphs (his Table 8.2), and add two stricter controls. |  | lineara |
| disc_fit.py | How much Linear A-likeness can fitting sound values to the disc buy, on the real text vs scrambled texts? |  |  |
| disc_words.py * | Phaistos Disc words read with Davis's 14 homomorph values: how many match whole Linear A words? Unmapped Disc signs are wildcards; a match needs the same length and at least two mapped signs. Controls: values permuted… | disc_words | lineara |
| endings_roles.py * | Do word endings go with a word's role? If Minoan marked case or word class with endings, the final sign should be associated with role (name / heading / before commodity / formula). Mutual information of final sign x … | endings_roles, word_roles2 |  |
| findings_add.py | Add or replace findings by id (idempotent). Usage: python3 analysis/findings_add.py file.json | findings |  |
| formula.py |  |  |  |
| genre.py | Genre side-by-side: Linear B Knossos Fp oil-offering lists (to deities) vs Linear A commodity lists. Signature of an offering list: a few recipients recur on most tablets, with small fractional amounts. |  | lineara |
| geo2.py * | Direction 2: semantic geomapping. (1) Sacred-landscape continuity: are Linear A votive findspots closer to sanctuaries used in Greek and     Roman times than Linear A administrative findspots are? (If yes, later cult … | sites | lineara |
| glyph_totals.py | Rebuild Linear A accounts from the original Unicode glyphs and test fraction value systems. |  | lineara |
| hypotheses_build.py | Write data/hypotheses.json: hypotheses, the observations that bear on them, future observations that would test them, and the links between them. | hypotheses |  |
| keftiu.py | Do Egyptian renderings of Keftiu (Minoan) words match Linear A words more than chance? Consonant skeletons are compared (Egyptian script writes consonants, Linear A syllables are read with Linear B values). Classes me… |  |  |
| kiro.py * | After KI-RO, are the entries unit entries (1 each) - like a list of persons owing one unit - more than other entries on the same kind of documents? | kiro | lineara |
| kn_py3.py | Linear A words of 3+ signs found in Linear B: Knossos vs Pylos vs Thebes, against shuffled sign values. |  | damos, lineara |
| kober.py | Kober-style test of Linear B sound values on Linear A. |  |  |
| kober2.py | Minimal pairs: same-length Linear A words differing in exactly one sign. Test: do the two differing signs share a Linear B consonant or vowel more often than when Linear B values are randomly reassigned among the sign… |  |  |
| kober3.py | Frequency-stratified control for kober2: permute Linear B values only among signs of similar frequency. |  |  |
| kuro_damage.py | Do KU-RO totals fail only on damaged texts? Splits the commodity-aware audit (columns.py) by whether the document has any lacuna, unclear sign or broken mark. | kuro_damage | lineara |
| lit_collect.py | Collect paper texts from saved browser tool results (single or newline-joined JSON objects). |  |  |
| literature_build.py * | Build the literature layer of the atlas. |  |  |
| loanwords.py * | Commodity loanwords as anchors: does each proposed word sit on documents recording the commodity its proposed meaning predicts, more than documents in general do? | loanword_tests, objects |  |
| localmeaning.py * | H-b (local meaning): words found at two or more sites — do they keep company with different goods at different sites more than sampling noise allows? Calibrated on Linear B (Knossos vs Pylos vs Thebes), where one lang… | local_meaning | damos, lineara |
| mark_abbrev.py | Nodule marks vs one-sign abbreviations on Haghia Triada tablets (numbers in the 'nodulemarks' finding). A one-sign abbreviation is a single syllabic sign directly followed by a number. Overlap of the 8 commonest with … | nodule_marks, objects | lineara |
| morph.py | Find affixes: a sign s is a suffix candidate if many attested words W also occur as W-s. Control: expected count of such pairs if the extra sign were drawn by sign frequency. |  |  |
| parse.py |  |  | lineara |
| prefix_lb.py * | Prefix pairs (w and X-w both attested) in Linear A vs Linear B, each against pseudo-vocabularies made by shuffling signs among words of the same length position by position (keeps positional sign frequencies). | prefix_lb |  |
| pvalues_build.py | Collect p-values stated in data/findings.json and apply Benjamini–Hochberg (5%). Run after findings change. | findings, pvalues |  |
| ratios.py * | Do goods given to the same entry stand in fixed proportions (ration scales)? For each pair of commodities recorded together within one entry (word + goods + numbers), compare the spread of log-ratios with the spread w… | ration_ratios | lineara |
| ratios_lb.py * | Do Linear B entries keep the same proportions between goods as Linear A? Same entry parsing, with Linear B measures converted to whole units (dry: T=1/10, V=1/60, Z=1/240; liquid: S=1/3, V=1/18, Z=1/72). | ration_ratios_lb | damos |
| ratios_tablet.py * | Within one tablet, are two goods given in the same proportion to every recipient? For each tablet where 3+ entries carry the same pair of commodities: spread of log-ratios, against (a) the same quantities re-paired at… | ration_tablets |  |
| role_shift.py * | T7 / H3: do words change their slot (what follows them, first word or not) between sites more in Linear A than in Linear B? For words at 2+ sites with 2+ occurrences at each, total-variation distance between the slot … | objects, role_shift |  |
| roles.py | Assign Linear A words to roles from how they are used, seeded with known cases; leave-one-out validation and a scrambled-feature control. |  | lineara |
| roles2.py * | Direction 3: what kind of word is each Linear A word? Evidence fused from place, goods, scribe, object type and position in the text. Every factor is scored against random documents of the same kind. | objects | lineara |
| roles_lb.py * | Validate the Linear A position rules on Linear B (Knossos + Pylos), where word meanings are known. Same rules as analysis/roles2.py (without the site test): words on 3+ documents, classified by what follows them. The … | roles_lb | damos |
| scribe_fractions.py * | Do scribes differ in how often they write fractions, beyond what their goods explain? Entries (commodity sign + quantity) on Haghia Triada tablets with a known hand. Statistic: chi-square of hand x (fraction / whole) … | objects, scribe_fractions | lineara |
| scribe_vocab.py * | Do Haghia Triada scribes write about different people/places? Shared words between tablets of the same hand vs different hands, against scribe labels shuffled among the same tablets. | objects, word_roles2 |  |
| scribe_vocab_lb.py * | Linear B control for same-hand vocabulary sharing: Knossos hands sampled to match the Haghia Triada per-hand tablet counts. Compare same-hand vs different-hand share of tablet pairs with a word in common. | objects, scribe_vocab_lb | damos |
| seals.py | Seal identities shared between sealed documents, from published concordances. |  |  |
| sign_neighbors.py * | Can a sign's company predict its sound? Each syllabic sign gets a context profile (which signs precede and follow it inside words, and its position in the word). Leave-one-out on signs with Linear B values: does the m… | sign_neighbors | lineara |
| site_economy.py * | Economic profile of each site: which goods its documents record and at what scale. (1) commodity mix by site vs shuffled site labels (chi-square-like statistic, permutation); (2) quantity scale per commodity by site (… | site_economy | lineara |
| sites.py |  |  |  |
| stats4.py * | Direction 4. (a) One language across Crete? Sign-sequence (syllabotactic) divergence between regions of Linear A,     against random regroupings of documents; positive control Linear A vs Linear B; negative control   … | objects | damos, lineara |
| stats4b.py | Genre-matched version: Haghia Triada tablets vs tablets from other sites; votive texts east vs elsewhere. |  |  |
| stats_more.py | More statistics, each with a control. 1 Association matrix between object attributes (bias-corrected Cramer's V, permutation p, BH). 2 Which goods are recorded together on tablets (hypergeometric, BH). 3 Words that oc… | assoc_matrix, commodity_pairs, objects, quantities, sign_position, word_network | damos, lineara |
| swaps.py | Which signs swap for each other in minimal pairs more often than their frequency predicts? |  |  |
| variants.py * | Regional spelling (H22): are near-identical words (one sign different) attested at different sites more often than random word pairs of similar frequency? Same test on Linear B (KN, PY, TH, MY...) as control. | objects, spelling_variants | damos, lineara |
| vowel_merge.py * | Does Linear A's sign-context structure fit a smaller vowel system? Score vowel agreement of each sign's closest-context sign under different mergers of the Linear B vowels, against frequency-stratified shuffles. Same … | vowel_merge |  |
