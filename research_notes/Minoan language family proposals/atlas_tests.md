# Our own tests of the candidate families (linear-a-atlas, all pre-registered)

## Z385 (20 Dec 2026; data/z385_key.json, analysis/co/z385.py, data/z385_result.json)
- Data: the 27 Linear A words with a published meaning, each given a semantic field (fixed 9 Dec, before any run).
- Lexicons (12): Greek (Dodson, 5,408 entries), Hebrew (Strong, 8,674), Akkadian (Oracc/ANEE, 7,570), Hittite (Wiktionary 429; Mainz glossed texts 11,779), Ugaritic (Wiktionary 844), eDiAna minor Anatolian (2,337), Melchert Cuneiform Luwian (691), Hurrian (259), Etruscan (503), Elamite (286), Proto-Semitic (139).
- Method:
  - A Linear A word counts if a lexicon word has the same written shape AND a meaning in the same field.
  - The Bayes factor weighs "as close as Mycenaean is to later Greek" against "unrelated". The fit rate under the first comes from Linear B against later Greek: 24 of 60 form matches fit, so q1 = 0.40.
  - r is the share of published meanings assumed right; 0.5 is primary.
- Known answer:
  - 200 sets of 27 Linear B words, half of their fields replaced at random.
  - Greek wrongly excluded in 1% of sets; a wrong language supported in 0.05% of cells. SAFE.
  - BUT Greek is supported in only 1% of sets. The test cannot pick out even the true language at this size.
- Linear A, r = 0.5: Anatolian 0.26, Semitic 1.54 (Akkadian 4 fits of 14 vs 2.6 by chance), Hurrian 0.33, Tyrsenian 0.51, Greek 1.38, Elamite 0.64. All UNDECIDED (lines: 1/10 and 10).
- Linear A, r = 1.0 (every published meaning right; no known answer at this setting):
  - Anatolian 0.047 and Hurrian 0.078 would be EXCLUDED AS CLOSE relatives. Example: the Mainz Hittite list gives 13 form matches and 0 meaning fits; eDiAna gives 16 and 0.
  - Semitic 1.04 and Tyrsenian 0.22 are undecided.
- Limits: lexicons differ greatly in size; the Hurrian, Etruscan and Elamite lists are small. A distant relation is never excluded.

## Earlier atlas tests
- Z376: on Linear B against later Greek, about 80 words of known meaning are needed to detect the relation at 80% power when several candidates are tried. Linear A has 27, and perhaps half of their meanings are right.
- language_fine / language_hyp (9 Dec): no lexicon beats shuffled fields on Linear A.
- candidatelanguage (word-shape screen of 17 languages respelled in the syllabary): it excludes Greek and the strongly suffixing agglutinative languages. It admits several others, Hebrew nearest, and none falls within the distance expected for the same language.
- Z383 / Z384 (19 Dec): Pre-Greek substrate words (Wiktionary, 1,594) vs Linear A words. No signal; the known answer was underpowered (66 of 100). Linear A 7 exact matches vs 3.2 by chance (p 0.07), one of them PA-I-TO (Phaistos).
