# Worksheet: the offering formula as a crossword (Z131, 21:5xZ, 10 Dec 2026)

For the owner. Descriptive: there is no ground truth for the roles, so this shows what the constraints force and what
they leave open. Every assumption is listed with its source; nothing here is a reading.

## The board (from the texts, tested today)
| order | slot | forms seen | where |
|---|---|---|---|
| 1 | A-TA-I-*301-WA-JA | -WA-JA (most), -WA-E (Palaikastro), JA-TA-I-*301-U-JA (Apodoulou), A-TA-I-*301-DE-KA (Zakros) | 11 objects |
| 1b | origin slot | JA-DI-KI-TU, TU-RU-SA, A-DI-KI-TE(-TE) (places); at Syme a different word on each table | Z126, Z129 (exploratory) |
| 2 | JA-SA-SA-RA-ME | A-SA-SA-RA-ME, JA-SA-SA-RA, SA-SA-RA-ME, JA-SA-SA-RA-MA | 13 objects |
| 3 | U-NA-KA-NA-SI | U-NA-RU-KA-NA-TI (Palaikastro), U-NA-KA-NA-SI-OLE (Syme: oil sign attached) | 7 objects |
| 4 | I-PI-NA-MA | I-PI-NA-MI-NA (Palaikastro) | 8 objects |
| 5 | SI-RU-TE | SI-RU (Palaikastro) | 9 objects |
The order 1 < 2 < 3 < 4 < 5 holds on every object that carries two or more slots (Z130: 43 of 43 pairs). Most objects
carry one slot only. The formula never appears on accounting tablets (Z123).

## Role classes and assumptions
Roles: D = deity name or address; V = act (a verb of giving or pouring); O = the offering (noun); E = epithet or other.
| assumption | source | strength |
|---|---|---|
| exactly one D | lore: offering texts of the neighbouring cultures name one recipient; Minoan libation practice on peak sanctuaries (Lupack 2012) | prior, not tested |
| at least one V and one O | lore: a dedication says that something was given | prior |
| slot 3 is O | the text itself: U-NA-KA-NA-SI-OLE at Syme carries the oil sign (OLE, edition-supported name, data/sign_names_sources.json) | internal evidence, one object |
| slot 1 is V or D | the text itself: the origin slot follows it (Z126/Z129) | internal evidence, exploratory |

## What the constraints force (data/z131_formula_roles.json)
- Lore priors alone: 250 role assignments fit; nothing is forced.
- Adding "slot 3 = offering": 76 fit; slot 3 forced to O.
- Adding "slot 1 = verb or deity": 46 fit. Slot 1: verb in 27, deity in 19. Slots 2, 4, 5 stay open (each can be any role).
So the board as it stands fixes one slot (the offering, through the oil sign) and narrows slot 1 to two readings.

## What would narrow it further (next steps)
- A second object where a goods sign is fused to a formula word (as OLE to U-NA-KA-NA-SI at Syme, OLIV to JA-SU-MA-TU in the origin slot): the corpus can be searched for every ligature inside formula words.
- Shared morphology: the JA- prefix alternates on slots 1 and 2 (JA-TA-I-, A-TA-I-; JA-SA-SA-RA-, A-SA-SA-RA-). If JA- marks one grammatical category, slots 1 and 2 share it (e.g. both nouns of address, or both verbs).
- Celestial and deity priors (owner 16:26-16:27): the neighbours' deity names did not match (Z127); a stronger prior would come from Minoan imagery on the objects that carry each slot (sealings and rings with sun, moon, stars), not from foreign names.

## Z132: fused goods signs (22:07Z, pre-registered)

Inscribed objects (Za–Zg) carry 274 word tokens. Five of these words have a goods sign fused into them:

| Object | Site | Word | Slot |
|---|---|---|---|
| SYZa2 | Syme | JA-SU-MA-TU-OLIV | origin |
| SYZa2 | Syme | U-NA-KA-NA-SI-OLE | 3 (offering) |
| PKZg22 | Palaikastro | VIN-VIN | outside the formula |
| THEZb13 | Thera | QI-VIN+TE | outside the formula |
| ARGZg1 | Arkhalkhori | VIN-MI | outside the formula |

- Counting all objects, 2 of the 5 fused words sit in the offering or origin slot, against 19 of the 269 other words (Fisher p 0.049, permutation p 0.047).
- Without SYZa2, which is the table that suggested the idea, the count is 0 of 3 (p 1.0). The test fails as pre-registered.
- **What this means for the board:** the constraint slot 3 = offering still stands as a reading of SYZa2. No second object supports it, so it should be weighted as one witness, not as a rule. The fits listed above (76 and 46) depend on it.
- The three other fused words all carry VIN (wine) and sit outside the formula, on objects other than stone libation tables.

## Z133: the JA-/A- prefix (22:13Z, pre-registered)

The corpus has 610 word types of three or more signs. Only three pairs of them differ just by an initial JA- against A-. No pair alternates I- or U- with JA-.

| JA- form | A- form | Where |
|---|---|---|
| JA-SA-SA-RA-ME | A-SA-SA-RA-ME | 8 inscribed objects (formula slot 2) |
| JA-SA-SA-RA | A-SA-SA-RA | IOZa16, PKZa4 |
| JA-WA-PI | A-WA-PI | KNZf31, PEZb7 |

- **More pairs than chance?** No. Three pairs, where reshuffling first signs gives 1.4 on average and up to 8 (p 0.16).
- **Concentrated on religious objects?** All six words appear only on inscribed objects, never on tablets (p 0.0004). That is mostly SA-SA-RA, which suggested the idea. Without it, only JA-WA-PI/A-WA-PI is left (p 0.065), so the test fails.
- **JA-DI-KI-TU and A-DI-KI-TE are not a pair.** They also differ at the end, so the origin-slot example does not count.
- **What the prefix could be:** the data do not support a productive grammatical marker on slots 1, 2 and the origin slot. A- and JA- alternate on too few stems. The most this supports is a spelling or ritual-register variant seen in two stems.
- **Lead:** JA-WA-PI/A-WA-PI is an independent second pair, on a Knossos object (KNZf31) and a Petras vessel (PEZb7). If more religious inscriptions turn up, it is the stem to watch.

## Z134: celestial priors (22:19Z)

No inscribed object in our data has recorded sun, moon, star or rosette imagery, so celestial symbols cannot yet act as priors on the board. The stone libation tables that carry the formula are described by shape, not decoration. Rosettes are known from seal impressions on roundels, which carry no formula. To test this prior we need a motif description, coded in advance, for every inscribed stone vessel and every seal impressed on a Linear A document.

## Z133 follow-up: the two JA-WA-PI / A-WA-PI objects (22:55Z, descriptive, no test)

Sources: our corpus and Younger 2024 (other sites), paraphrased.

- **KN Zf 31 (A-WA-PI):** a silver pin from a tomb at Knossos (Mavrospelio), LM IA by style. Its reverse carries a row of crocus blossoms. The inscription runs to nine words, separated by dividers: SI-SI-ZA-NE-*310, DA-DU-MI-NE (DA-KU-MI-NE possible), QA-MI-*47-NA-RA, A-WA-PI, TE-SU-DE-SE-KE-I, A-DA-RA, TI-DI-TE-QA-TI, TA-SA-ZA, TA-TE-I-KE-ZA-RE. None of the offering-formula anchors appears on it.
- **PE Zb 7 (JA-WA-PI):** a storage jar (pithos) from the north magazines at Petras, LM IB. It has inscriptions on both sides of a vertical handle, one cut after firing and one before. One side reads ]-A JA-WA-PI 1. Younger notes that the '1' is a very tall stroke and may not be a number.
- **What this changes:** the pair does not sit in the religious register as Z133 assumed. One member is on a personal object from a tomb, without the formula. The other is on a storage jar in a magazine, possibly with a count. So JA-WA-PI / A-WA-PI is the first prefix pair that may cross from the religious and personal sphere into storage. That fits the 'shared stems across registers' hypothesis (hypothesis 2 of the evening summary, not yet pre-registered). Crocus imagery on the pin is a lore item (saffron) to keep, not to match.
