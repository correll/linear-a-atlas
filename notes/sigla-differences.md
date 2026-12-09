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
