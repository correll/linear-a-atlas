# Where the 80%+ lexicon differs from a published proposal (9 Dec 2026)

From `analysis/co/lexicon_novelty_library.py` (data/lexicon_novelty.json, combined = "published kind differs").
For each word: our kind and its evidence (data/evidence.json), the published proposal (data/proposals_verdicts.json,
which also holds the bench verdict: does the proposal fit how the word is used), and where the word stands.

| Word | Ours | Published | Where it stands | Better supported |
|---|---|---|---|---|
| MU-RU | name, 0.85 (one list factor) | 'issued', a transaction verb (Gordon 1957) | an entry with 1, once directly before KU-RO 43 (HT 46a) | ours; the bench finds Gordon's verb does not fit; weak (one factor) |
| KA-PA | name, 0.81 (list, frequency; usage says transaction) | 'all, a total' (Gordon 1957; Pope 1958) | heads large people counts (HT 94a VIR 62, HT 105 VIR 234) and SA-RA₂ GRA 976 (HT 102); twice an entry with ½ | neither: 'total' does not fit (KU-RO is the total), but a heading term is as likely as a name; our 0.81 is too confident — open |
| JE-DI | name, 0.95 | a word that heads a record (Younger) | first word of HT 8a, HT 36, HT 122b | no real conflict: 'heads a record' is a role; a heading can be a name |
| KU-NI-SU | name, 0.97 | emmer, Akkadian kunasu (Gordon 1966; Pope) | in recipient lists with SA-RU, DI-DE-RU, 10 each (HT 95); a grain sign follows it (HT 86) | ours, with Younger, Hooker 1975 and Duhoux 1989 (a place or recipient, not grain); see finding 'recipients' |
| U-TI | person, 0.84 | a kind of grain (S. Davis 1959) | once, an entry U-TI 1 before DA-RE 2 (HT 10b) | too rare to decide; leans ours |
| DA-ME | name, 0.99 | a kind of grain (S. Davis 1959) | recipient lists with MI-NU-TE (HT 86, 95); before GRA (HT 120) | ours (finding 'recipients'; probably a place, HT 120) |
| KI-KI-NA | name, 0.94 | figs, sycamore figs (Neumann 1960; Younger) | once: … NI ¦ KI-KI-NA 7 KI-RO (HT 88), after the fig sign | open; one attestation; our 0.94 rests on one list factor and is too confident |
| DA-MI-NU | person, 0.96 | a possible transaction term (Younger) | in a run of entries with 1 each (HT 117a) | ours (unit-list position) |

Summary: in 5 of 8 our reading is the better supported one (MU-RU, KU-NI-SU, DA-ME, DA-MI-NU, U-TI leaning), and for
KU-NI-SU and DA-ME it agrees with later published work against the older grain readings. JE-DI is no conflict. KA-PA
and KI-KI-NA are open, and our probabilities for them are too high: a single list factor carries them past 80%. That
is a calibration warning for words with one factor and one or two uses.
