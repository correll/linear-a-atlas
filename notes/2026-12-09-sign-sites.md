# Site-bound complex signs, shared simple signs (9 Dec 2026)

Question (owner, after Salgarella): some complex signs occur at only one site, while another set of signs is shared
between sites. Script: analysis/sign_sites.py → data/sign_sites.json. Unit = document (sides merged); signs on 2+
documents; null = site labels shuffled across documents, each site keeping its number of documents (10,000
permutations; 2,000 for the full Linear B run).

| Linear A, all 1,553 documents | signs | single-site | chance | p |
|---|---|---|---|---|
| simple, shared with Linear B (AB) | 72 | 0.00 | 0.03 | — (never single-site) |
| simple, Linear A only (A1xx-3xx) | 37 | 0.43 | 0.24 | 0.004 |
| complex / ligature (A5xx-6xx) | 55 | 0.44 | 0.26 | 0.009 |
| fractions (A7xx) | 15 | 0.20 | 0.10 | 0.14 |

Without sealings, and without Haghia Triada, the pattern is stronger (complex 0.43 vs 0.05; 0.54 vs 0.10; p 0.0001).

**Control, Linear B:** ligatured logograms single-site 0.70 vs 0.29 (all documents), 0.92 vs 0.36 at Linear A size;
simple logograms 0.46 vs 0.17; syllabic signs 0.19 vs 0.14 (0.17 vs 0.19 at Linear A size).

Reading: the split is real in Linear A, and it is the split Linear B shows too: the syllabary is common to all sites,
the logograms and especially the ligatured logograms are local. Linear A ligatures are, if anything, less site-bound
than Linear B's. So site-bound complex signs mark local bookkeeping of local goods (Khania's *566, *411 vessel; Haghia
Triada's oil ligatures *608, *613), not local scripts or languages. Single-site complex signs: 24 of 55 (Khania 8,
Haghia Triada 14, Malia 1, ...); widely shared: GRA+PA (*574, 4 sites), OLE+KI (*618), VIR+KA (*568), MA+RU wool (*559).
Credit: the observation is Salgarella's (as cited by the owner; exact reference to be located); our part is the
frequency-controlled test and the Linear B control. Compare our earlier 'ligatures travel, words stay home'
(2026-12-07-offline-tests), which counted only signs on 3+ documents.

## Next step: Crete-wide and local words (analysis/word_spread.py → data/word_spread.json)

149 words occur on 2+ documents. Against a shuffle of documents between sites every kind is less widespread than
chance (39% at 2+ sites vs 88%): archives keep their own topics. Compared with each other (labels permuted among
words with the same number of documents, 10,000 times):

- Offering-formula words are Crete-wide: A-TA-I-*301-WA-JA, JA-SA-SA-RA-ME, I-PI-NA-MA, SI-RU-TE at 5 sites each,
  U-NA-KA-NA-SI at 3. Transaction terms (KU-RO, A-DU) reach 3 sites; I-DA too.
- Personal names stay home: 22-24% at 2+ sites. Transaction + religious words are more widespread than person and
  name words (difference 0.54 in the share at 2+ sites, p = 0.017).
- Words written only with signs shared with Linear B are somewhat more widespread than words that use Linear A-only
  signs (42% vs 25% at 2+ sites; stratified p = 0.08, not significant).

So the vocabulary splits like the signs: a Crete-wide layer (religious formula, accounting terms, some places) and
local layers (people). The annotations now show, for each word, the sites it is attested at.
