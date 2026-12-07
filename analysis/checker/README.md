# Linear A new-find checker

Reports what a newly published Linear A inscription confirms, contradicts or unlocks,
measured against the fact list in `facts.json` (the same tiers as the "What is certain" doc).

## Run it

    python check_find.py examples.json
    python check_find.py my_finds.json --md report.md

Standard library only (Python 3.9+). Data in `data/` comes from the pyaegean corpus
(with the Zakros tablets ZA 1-33 relabelled as tablets), a hand-made findspot gazetteer,
published seal concordances, and the Phaistos Disc text.

## A find

    {"id": "NEW 1", "site": "Zakros", "object": "Tablet",
     "text": "KU-PA3-NU 1 SA-MA-RO 1 | KU-RO 2",
     "seals": ["CMS II.7 45"],
     "disc_signs": [["02", "12"]],
     "disc_mapping": {"19": "DA", "23": "NA"}}

Words are hyphenated syllables; numerals are digits; fractions J E F B D K (JE = 3/4);
`|` is a word divider; other capitals without hyphens are logograms or single signs.

## What it checks

- Arithmetic: KU-RO / PO-TO-KU-RO totals, and whether an uncertain fraction (B, D, K) is needed to balance them.
- Vocabulary: new words, one-offs that gain a second context, words reaching a new site, Linear B place names with distance from the findspot, libation-formula words.
- Context: KI-RO lists; words standing before commodity signs.
- Seals: impressions matching a known ring or seal (chains across sites), and whether the countermark agrees.
- Phaistos Disc: disc-script signs on a new object; any proposed disc-to-Linear A mapping scored against random mappings (`disc_test.py`).

## Disc tools

- `disc_test.py` scores a fixed mapping against random syllable assignments.
- `disc_fit.py` shows why fitted mappings prove little: fitting 30 values makes scrambled discs as Linear A-like as the real one.

## Keep it current

Add new inscriptions to `data/inscriptions.json` and `data/words.json` (regenerate from pyaegean / SigLA),
new seal identities to `data/seals.json`, and new or changed facts to `facts.json`.
