# Mycenaean lore: audit sheet (draft of 11 Dec 2026, not frozen)

Files: `concepts.json` (27 concepts), `statements.json` (38 statements), `rules.json` (10 blind rules, 5 informed),
`binding_counts.json` (how many recurring words each rule binds; computed by `analysis/co/z155_lore_bind.py` from what
is visible on the tablets, **without the answer key**).

## Why an audit

I drafted this, and I know the Linear B readings. A statement I marked A, P or N may still rest on what the tablets say.
Please mark the provenance column **without looking at mine first** if possible (cover column 2), then compare. Rule for
disagreements, fixed in the design note: a statement goes to T (informed arm only).

Provenance: A archaeology; P what a sign depicts; N practice in a read neighbouring archive; assumption (a modelling
choice); T known only from reading the Linear B tablets.

| id | mine | yours | verified in library | statement |
|---|---|---|---|---|
| A01 | A | | no | At Pylos most tablets were found in two small rooms beside the palace entrance; others lay in w... |
| A02 | A | | no | Palace storerooms held rows of large jars set in benches (liquid storage) and pantries held tho... |
| A03 | A | | no | A separate storage building at Pylos with large jars yielded clay sealings stamped with the vin... |
| A04 | A | | no | At Knossos tablets were found in many deposits; one deposit (the Room of the Chariot Tablets) h... |
| A05 | A | | no | Palace workshops are attested by working debris (metal, stone, ivory, leather) in rooms near th... |
| A06 | A | | no | Wall paintings at Mycenaean palaces show processions of people carrying vessels and leading ani... |
| A07 | A | | no | Cult rooms with figurines, altars and offering vessels exist inside Mycenaean citadels (Mycenae... |
| A08 | A | | no | Animal bones from Mycenaean sites are dominated by sheep and goat, with cattle and pig; loomwei... |
| A09 | A | | no | Chariots are shown on frescoes, stelae and vases; horse bits and chariot fittings are found. |
| A10 | A | | no | Copper and bronze came in oxhide-shaped ingots by sea (shipwrecks at Uluburun and Cape Gelidony... |
| A11 | A | | no | Stirrup jars, many with painted inscriptions, were the standard container for transported liqui... |
| A12 | A | | no | Knossos and Pylos were two separate palace states, on different islands and some 300 km apart, ... |
| P01 | P | | no | Two signs depict a standing man and a woman; a number follows them. |
| P02 | P | | no | Signs depict the heads or bodies of sheep, goat, pig, cattle, horse and deer, some with marks f... |
| P03 | P | | no | Signs depict a chariot with and without wheels, a chariot frame, and a wheel. |
| P04 | P | | no | Many signs depict vessels of distinct shapes (tripods, jugs, jars, bowls, cups). |
| P05 | P | | no | Signs depict a corselet, a helmet, a sword and arrows. |
| P06 | P | | no | Two signs depict ears of grain of different shapes; a vine-like sign stands for a plant product... |
| P07 | P | | no | A sign depicts a piece of cloth with a fringe. |
| P08 | P | | no | Several commodity signs are not pictures of anything recognisable (the signs labelled AES, AUR,... |
| P09 | P | | no | Numbers are written in a decimal system; separate small signs follow some numbers in a fixed de... |
| N01 | N | | no | Palace archives that can be read (Ugarit, Alalakh, Nuzi) keep lists: a heading names the place,... |
| N02 | N | | no | Near Eastern palaces fed dependent workers (women and children above all) on fixed rations and ... |
| N03 | N | | no | Herding records list a herder and the animals entrusted, with expected yield and shortfalls. |
| N04 | N | | no | Metal was issued to smiths by weight and their output accounted for later. |
| N05 | N | | no | Chariot inventories (Nuzi, Alalakh, Ugarit) list chariots and wheels with words for their mater... |
| N06 | N | | no | Offering lists at Ugarit name deities with small amounts of animals, oil, wine and cloth, arran... |
| N07 | N | | no | Land registers list holders with plot sizes in a measure unit and the kind of tenure. |
| N08 | N | | no | Palace administrations had a small set of high offices whose titles recur across lists and acro... |
| G01 | assumption | | yes | A word written in both the Knossos and the Pylos archives is more likely an office, a transacti... |
| G02 | assumption | | yes | A word written directly before signs of three or more different goods families describes an ope... |
| T01 | T | | no | The non-pictographic commodity signs mean bronze, gold, wool, oil, aromatics, figs and others a... |
| T02 | T | | no | Bronze is issued to smiths by weight, with amounts owed. |
| T03 | T | | no | Many documents with grain amounts and no other goods record land holdings. |
| T04 | T | | no | Lists that count men and women usually name groups by trade or place, not individuals. |
| T05 | T | | no | Offerings of oil, honey, cloth and animals go to named deities and sanctuaries; some lists are ... |
| T06 | T | | no | Perfumed oil was made in the palace: oil and aromatics are issued to perfumers. |
| T07 | T | | no | The series letters of the editions group documents by subject (sheep, land, personnel, chariots... |

## Points I am least sure of

1. **P08 / blind families.** Which commodity signs count as recognisable pictures? I pooled AES, AUR, LANA, OLE, OLIV, AROM,
   NI, CROC, FAR, the numbered signs and the syllabic commodity signs as 'unidentified' (27% of goods occurrences of
   recurring words). OLIV, CROC and some numbered signs may be pictographic; TUN, GAL, PUG as armour may lean on reading.
2. **A03 (wine sealings).** The vine-like sign's meaning rests on the find and the shape together; it may be T.
3. **A10 / N04 (metal by weight).** Kept out of the blind rules: the bronze sign is not pictographic, so no blind rule can
   find metal entries. Same for land (N07). The blind arm therefore cannot see two of the biggest Linear B record types.
4. **Concept list.** It follows Near Eastern archives as much as Mycenaean archaeology. Someone who knows only the
   archaeology might not posit 'held' (tenure) or 'assessed'. Both are in because N03 and N07 make them likely, but no
   blind rule binds them except R12.
5. **Rules that bind almost nothing** (full corpus, recurring words): R10 offerings 1, R5 vessels 3, R7 total 4. Changing
   them now is allowed (binding counts are not accuracy), but each change should have a stated reason. R6 heading binds
   260 and R11 both archives 212: these are broad and carry most of the blind arm's weight, as U3 and G02 did in Z153e.
6. **Verification.** Only the two modelling assumptions count as verified. The library has almost no Mycenaean
   excavation or Near Eastern archive sources (it has citations of Driessen 2000 and Halstead, not the texts). Until each is
   checked, the Linear A convention says a statement enters only as a switch; for Z155 I propose running the blind arm
   with all statements in, and listing the unchecked ones in the result.

## Still to decide before freezing

- Your provenance marks; changes to rules; whether OLIV/CROC/TUN etc. are blind-identifiable.
- The model change from Z153e: spread a rule's weight over kinds first, then concepts (otherwise multi-person concept
  sets tilt words to 'person' again).
- The scoring map from these concepts to the Z153 concept key (needed only for concept accuracy; kinds score as before).
