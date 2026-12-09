# Reading differences found through SigLA's sign records (9 Dec 2026)

`analysis/co/sigla_manifest_words.py` rebuilds SigLA's words from its sign-by-sign records; `co/sigla_check.py`
compares them with our corpus. Of the 33 objects first compared this way, 8 show a SigLA word that we lack.
Checked against Younger's edition (data/edition_check.json) where it covers the object:

| Object | Ours | SigLA | Younger's edition | Verdict |
|---|---|---|---|---|
| HT 123+124b | TU-PA-DI-DA | TU-RO-DI-DA | agrees with ours | sign identification differs (PA vs RO); keep ours, flag |
| HT 154c | — | NA-MI | no words listed | SigLA reads signs our corpus leaves out; to check |
| HT 154ja | NU-TE | NU-RE | not covered | TE vs RE; to check on the photograph |
| HT Wa 1020 | *304+PA-KU-PA | KU-PA | not covered | ligature split differently; same signs |
| HT Wc 3004 | TA-NI-KA | *79-NI-KA | agrees with ours | first sign identified differently (TA vs *79) |
| HT Wc 3017 | QA-KU-RE, DI-*306 | QA-KU-RE-NA-*306 | partly (ligature not found) | word division and one sign differ |
| PH Wc 40 | TI-TI-MA | *320-*320-MA | agrees with ours | SigLA keeps the doubled sign as unidentified A320 |
| GO 2r | SI-DA-RO | SI-TE, SI-RO-PA, KU-SE | not covered | SigLA reads more of the object; ours looks incomplete |

So three of the eight (HT 123+124b, HT Wc 3004, PH Wc 40) are sign identifications where Younger agrees with us;
two are word division or ligature notation; three (HT 154c, HT 154ja, GO 2r) need a look at a photograph or drawing.

## The three open cases, sign by sign (9 Dec, evening)

- **GO 2 (Gournia):** ours, side r: SI, KA ⅛, SI 2, DA, SI-DA-RO ¼, SE; side v: 1 ⅛, DA, RE 1, SE-SI. SigLA, side a: RO-[?] KA F, SI-TE, SI-RO-PA E, KU-SE; side b: [?] F, DA, RE, [?], SE-SI. Side v/b agrees; on side r the two readings share SI, KA, a SI-…-RO word and SE but disagree on the signs between (our numeral 2 and DA against SigLA's TE; our DA-RO against RO-PA). A damaged face; needs the photograph.
- **HT 154c:** ours NA 2 ½; SigLA NA-MI J [?]. SigLA reads a second syllabic sign (MI) where our corpus has the numeral 2; the fraction agrees (J = ½).
- **HT 154ja:** ours NU-TE; SigLA NU-RE. One sign differs (TE against RE).

All three are flagged on their annotation pages ("SigLA reads differently"); none is used in a finding.
