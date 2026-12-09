# Literature checks of the annotations and the corpus (9 Dec 2026)

Moved here from notes/dictionary.md, which is rebuilt by analysis/co/dictionary_build.py.

## Literature check of the annotations (9 Dec 2026)

24 object faces were checked by hand against the literature (analysis/co/hand_checks.py); 38 words carry a published
reading (analysis/co/literature_readings.py → data/literature_readings.json). Where we were wrong or differ:

- **KI-KI-NA** (HT 88): our evidence labels it a name; it follows the fig sign and Neumann (1960) read it as a kind of
  (sycamore) fig. Now marked as disputed.
- **qi-tu-ne (*21F-TU-NE)**, **MA-KA-RI-TE**, **SA-TA**: Davis and Valério (2020) treat these as headings or
  subheadings, not names. Our "two words before one number" note was rewritten: usually a lost numeral or a heading.
- **HT 25a**: the three two-word places are lost numerals in the edition used by Uchitel (11 + about 5 = 16).
- **HT 102**: our total mismatch (1060 vs 1070) has two published explanations: a damaged 10 restored by Uchitel, or
  WI marking an absent entry that is not counted (Younger). **HT 122b**: PO-TO-KU-RO 97 is right (GORILA, Younger:
  65 + 31 + 1); Gordon's 96 is the outlier.
- **HT 123+124a**: the olive total checks per commodity; our checker fails on the layout.
- **IO Za 2 / PK Za 11**: corpus segmentation (I for the damaged I-DA; A + SA-SA-RA-ME) differs from Valério's
  reading; formula variants now inherit the formula reading.
- **'Words that keep company'** (wordnet): the fixed circuit of 19 Haghia Triada words was published by Davis and
  Valério (2020); credited.

### Second pass against Younger's online edition (9 Dec 2026)

Younger's edition (2024 version, now on academia.edu; local text copy outside the repo) settles several points:
HT 27a follows GORILA in our corpus (KU-RO 335; numbers partly lost), so Uchitel's table is the outlier; HT 127b's
final KU-RO is 292 in Younger and Uchitel, against 291 in our corpus (a corpus error); HT 94a's 111 against KU-RO 110
is confirmed; on ZA 15 the match of the two totals with the entries is already in Schoep 2002 and Younger.

### Third check: SigLA (Salgarella and Castellan), 9 Dec 2026 (analysis/co/sigla_check.py)

350 objects have a SigLA reading. After normalising notation (*56 = PA₃, *79 = ZU, QI = *21F) 282 agree; 72 words
differ only in word division and 6 only because SigLA leaves a sign unread. Real reading differences that touch our
dictionary or the literature layer:
- **HT 117a TE-JA-RE**: SigLA reads TE-PA₃-RE. Davis's pair te-ja-re / Linear B te-ja-ro depends on the JA.
- **PH Wa 32 SU-KI-RI-TA** (Sybrita): SigLA reads SU-KI-RA-TA.
- **HT 129 KI-RE-TA₂**: SigLA reads TU-RU-TA₂ (Younger links KI-RE-TA₂ with ]RE-TA₂ on HT 125b).
- **HT 122a PA-TA-NE**: SigLA PA-RI-NE. **HT 52a DI-KA-KI**: SigLA DI-KA-TU. **HT 95b DA-ME**: SigLA DA-ZA.
  **HT 6b DA-KI**: SigLA DU-KI. **KN Zc 7 A-KA-NU-ZA-TI**: SigLA A-KA-NU-ZE-TI.
- Zakros *28B (Younger's Ib) is I in SigLA; Zakros *363 (Younger's SO) is *364 in SigLA.
Each object's annotation now states whether SigLA agrees.
