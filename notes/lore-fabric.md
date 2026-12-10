# Lore fabric: making some chance matches more likely than others

Owner, 10:57 local, 10 Dec 2026: "I don't dislike chance matches. What I would like to do is to build a strong
fabric of cultural lore that makes some chance matches more likely than others. Keep going building hypothesis
and tests and keep good track of everything."

## Idea
A dictionary match between a Linear A word and a foreign word is weak alone (Z43: Semitic and Anatolian both at
chance). It becomes stronger when independent lore says the word should be there: a culture word known to have
travelled in the Bronze Age East Mediterranean, in a domain Crete traded in, attested on both sides. The lore is
a prior, fixed before looking at Linear A contexts; the tablets then supply the likelihood (commodity context,
tablet rules). The tests ask whether lore-favoured matches behave differently from ordinary chance matches.

## Lore layers (each one a separate, citable strand)
1. Travelling culture words (data/lore_fabric.json, v1: 19 entries; Masson 1967, Rosol 2013, van der Poel 2019).
2. Period: Bronze Age attestation vs Iron Age and later only (Z72 used the lexicon-level version).
3. Trade evidence for Crete (Kaptara at Mari: textiles, weapons, tin; Soriga 2017): which domains moved.
4. Aegean uptake: the word also entered Mycenaean Greek (ku-ru-so, ki-to, sa-sa-ma, ku-mi-no, wo-no).
5. Linear A context: the commodity signs where the word should sit (la_signs), from the tablets, not the lore.

## Ledger (hypotheses, status, result: details in CLAUDE.md)
| id | question | status |
|---|---|---|
| Z74 | Do lore words find Linear A partners more often than ordinary Semitic words of the same skeleton length? | fail (9/19 vs 7.4, p 0.26) |
| Z75 | Do lore partners sit next to the commodity signs the lore predicts, more than random partners? | fail (5 vs 3.3, p 0.21) |
| Z76 | Lore-weighted dictionary: do lore-domain survivors of Z43 beat their own shuffled null when plain survivors do not? | pre-registered |
| Z77 | Mycenaean uptake: are the lore words also borrowed into Mycenaean more often matched in Linear A (Minoan as go-between)? | fail (p 0.82) |
| Z78 | Stem + 1 sign partners (prefix match) | pass vs random words (13/19 vs 8.9, p 0.010) |
| Z79 | Same, against the lore words' own consonants shuffled | fail (p 0.08): the Z78 excess is mostly consonant make-up |
| Z80 | Lore readings as a soft prior in the crossword | fail (recovery 4.15 vs 4.85 without) |
| Z81 | Lore v2: Mari Kaptara and Egyptian Keftiu goods as domain weights | fail (p 0.11 / 0.16); Crete's known exports (cloth, vessels, metal) are nearly absent from the tablets (TELA on 1 of 1,721 documents) |
| Z82 | Lore v3: staple and measure entries vs prestige entries | fail but in the predicted direction (staple p 0.15 / 0.10, prestige 0 fits) |
| Z83 | Combined lore score; top vs bottom third by context fit | fail, p 0.08 (kor pairs dominate; KU-RO, KI-RO among them) |
| Z85 | KU-PA family on CYP documents (exploratory, found by looking) | 3 of 7 documents vs 0.35 expected (p 0.0099); fits Myc ku-pa-ro (cyperus) written with CYP |
| Z95 | KU-PA family as the word before CYP | 4 of 88 CYP signs vs 0.39 (p 0.005 after a post hoc bug fix; 0.05 before) |
| Z98 | Do pre-fixed lore entries agree with the leading layout pairs? | fail (0 of 7, chance 0.55) |
| Z86 | Replication of Z85 on unseen material | (b) KU-PA₃ words: 0 of 11 documents with CYP, no replication; (a) open until new documents |
| Z84 | Lore list v2 (10 new entries fixed in advance) as a held-out replication | fail: v2 alone at chance (p 0.42 / 0.66); v1 + v2 combined score p 0.06 |

## Candidate pairs carried forward (leads, weighted by lore, not evidence)
| Linear A | lore word | why it is in the fabric | tablet context |
|---|---|---|---|
| KU-MI-NA-QE | cumin: Akk kamūnu, Ug kmn, Myc ku-mi-no | spice traded across the Bronze Age; borrowed into Mycenaean | 2 documents; context to check (Z80) |
| MI-NU-TE | measure/portion: Akk minītu, Heb mnt; also mina (Akk manû) | bookkeeping term; owner's favourite | 4 documents |
| KA-DI | jar: Ug kd, Heb kad, Gk kados | container word; travelled into Greek | on VIN documents (fits) |
| SA-MI-DA-E | fine flour: Akk samīdu, Gk semidalis | grain product; Semitic loan in Greek | Zakros wine documents (does not fit GRA) |
| MU-RU | myrrh: Akk murru, Gk murrha | aromatic trade good | no AROM on its documents |
| A-KA-RU, QE-RA₂-U | kor: Akk kurru, Heb kōr, Gk koros | dry measure for grain | on GRA documents (fits); KR skeleton common |
| SA-SA-ME (hapax) | sesame: Akk šamaššammū, Myc sa-sa-ma | oilseed; borrowed into Mycenaean | hapax: outside the owner's rule; noted only |

## What the fabric says so far (16:1xZ)
- The lore strands point the same way, but each is too thin to pass alone: lore words match more than ordinary words only through their consonants (Z78/Z79); staple-domain partners fit their tablets more than prestige ones (Z82), not significantly.
- The tablets record staples; the goods Crete exported (cloth, vessels, metal) hardly appear. Loanwords from that trade, if any, would sit in records that did not survive or were never written on clay.
- Next strands: combine strands into one score per pair (a joint likelihood), and test the combined score rather than each strand (Z83).

## Status after Z84 (16:2xZ)
The fabric ranks leads but does not confirm any. Strands agree in direction; none passes; a fresh list did not replicate.
Ranked leads (combined score, context fit): KU-MI-NA-QE cumin (2.5, no fit); KA-DI jar (2, fits VIN); A-KA-RU and QE-RA₂-U kor (2, fit GRA); SA-MI-DA-E fine flour (2, no fit); MI-NU-TE measure/mina (no predicted sign, so unscored on context).

## Strongest lead so far (16:2xZ): KU-PA and the CYP sign
Tablets: KU-PA reads as GOODS once its family is pooled (Z65, q 0.065); its family sits on CYP documents 3 times in 7 at HT and KH (Z85, exploratory p 0.01). Lore: Mycenaean ku-pa-ro, Greek kupeiros 'cyperus', is the word Linear B writes with the same CYP sign; Greek kupros 'henna' has a Semitic etymology (kōper). Two independent strands meet on one word. Found by looking: needs replication (Z86).

## 19:1xZ: KU-PA beside CYP
KH5 KU-PA-ZU CYP 3; KH29 KU-PA 2 CYP 1/2; HTWc3015 KA-KU-PA CYP; HTWc3016 KA-KU-PA *304+PA-CYP+D; HT110a CYP+E 20 KU-PA 1. Four of five next to the sign, two of them on single-transaction roundels with nothing else written. This is how Linear B writes ku-pa-ro beside CYP. Lead, not result; Z95 tests adjacency.

## Lore v4: material culture (owner 15:14 local)
Streams, by how directly they reach the tablets: (1) objects found with each tablet; (2) object types the script names (vessel signs); (3) what Minoans produced and used (saffron, purple dye, textiles, wine and oil presses, perfumed oil, metal vessels); (4) religious objects that carry Linear A.
Inventory 20:1xZ: findspots for 200 of 437 tablets, 7 places, nearly all Haghia Triada; rooms alone did not bind words (Z56), but rooms described by their contents are a different test (Z113). Vessel signs named in Younger 2024: *414 squat jug, *415 pithoid jar, *416 pithos, *417 basket (Z112).
Sources: local papers (Younger 2024, Schoep 2002 review, Hallager, Del Freo, Weingarten et al.), open museum data (Met Open Access, CC0), Wikidata, Open Context. Arachne/CMS refuses automated access: not used. Copyrighted or NC/SA material stays outside the repo.
| Z112 | Vessel shapes vs commodity signs on the same documents | pass by the letter (p 0.007) on three documents; vessel documents are mostly vessel inventories |
| Z114 | Libation-formula words on sanctuary objects (known-answer check) | pass: 40% vs 8%, p 3e-06 |
| Z113 | Room contents vs tablet commodities | untestable: contents indicate a commodity for 1 of 7 findspots (HT 24 wool, with loomweights); needs excavation inventories |

| Z117 | Met Open Access (CC0) Minoan objects for stream 3 | 71 Minoan records (91 of 809 fetched before bot protection); cups, bronzes, gold: collecting taste, not the tablets' staples; no test |

## Lore v5: the descriptive text as data (owner 16:02 local)
Goal: get the whole descriptive literature (papers, excavation reports, catalogues) into a searchable layer, and turn it into counted facts per document, place, object type and word, so that connections can be found and tested.
Step 1 (21:0xZ): mention index of the 235 local text files: 1,067 of 1,721 corpus documents are described somewhere (data/lore_mentions.json; counts only). Circularity rule: commodity terms near a tablet's siglum often restate its signs; object, place and activity terms are the independent part.
Next steps: (2) Z119, the descriptive context as a crossing; (3) the same index for words (what the literature says near each recurring word), kept apart from tests that must stay literature-free; (4) widen the body: excavation reports and catalogues from the owner, open-access papers via the browser, CC0 museum data where reachable; (5) fact cards (subject, relation, object, source, page) for the findspots and objects that matter most (HT62+73, HT95b, the KU-PA/CYP documents).
| L5-1 | Mention index of local texts | done: 1,067 of 1,721 documents described |
| Z119 | Descriptive context as a crossing (window counts) | fail, below chance (p 0.99): windows reflect what papers discuss, not what was found; next: fact cards (L5-2) |

| L5-2 | Automatic fact cards (sentence: siglum + find verb + object) | 71 cards; hand-checked precision ~0.53 (16/30); too noisy to test; preprints must be tagged and excluded |

## HT 24 drill (21:1xZ)
notes/lore/HT24-wool.md. The clearest meeting of tablet, find context and lore: a wool record (MA+RU ligatures, weighed amounts with *118) found with loomweights. Wool ligatures were encoded as words or *560, so wool was invisible to commodity tests; Z120 recodes them.

| Z120 | Wool recoded as a commodity | no power: 4 wool occurrences |
| L5-3a | Source classes for 235 local files | 101 peer-reviewed, 9 reference, 58 preprint/self, 67 unknown |
| L5-3b | Curated fact cards, batch 1 | 17 cards; caveat: Younger writes *303 where our corpus has CYP on the KU-PA documents |

**Downgrade (21:1xZ):** the sign called CYP on the KU-PA documents is A303, which Navarre's sign table and Younger leave unidentified ('?303', confidence none). The ku-pa-ro link needs A303 = cyperus; no source here supports it. The KU-PA lead is now layout only (KU-PA family beside A303).

## Sign names (21:2xZ)
data/sign_names_sources.json. Lore links through GRA, VIN, OLE, OLIV, NI and livestock rest on edition-supported names. Links through CYP (A303) rest on our corpus's label only: the cumin, sesame, saffron and KU-PA links via CYP are unsupported. TELA is the syllable WA in most uses, so cloth may be undercounted, not absent.

## Religious objects (owner 16:22 local)
| Z121 | Object shape vs formula words | (a) libation tables carry formula words 45% vs 14% (p 0.002); (b) not separated from place (p 0.09); A-TA-I-*301-WA-JA on 9 tables of 11 shaped objects |
| Z122 | Which parts of the formula each object type carries | fail (p 0.71): most objects carry one or two parts on any shape |
| Z123 | Ritual words on administrative tablets | fail and a finding: formula words never on tablets; only I-DA twice (Zakros); religious and accounting registers share no vocabulary |

## Depicted genders and animals (owner 16:26 local)
Idea: if religious practice depicts certain genders or animals, those beings are likely named or addressed in the spoken formula. Two meeting points: votive figurines at sanctuaries with inscribed libation tables (Z124), and seal pictures beside written words on roundels (Z125; ~20 motifs at Haghia Triada in Younger 2024).
| Z124 | Votive figure gender/animals vs formula variants by sanctuary | not testable: repertoire similar everywhere (both sexes, bovines); formula variants cluster at Palaikastro (east) = regional, not iconographic |
| Z128 | East Cretan spelling tradition beyond the formula | fail (p 0.84): the Palaikastro variants stay a local formula tradition |
| Z125 | Seal motif beside a word vs the word's role | figurative seals beside goods signs 6/7, talismanic seal 1/9 (p 0.006); but one talismanic seal = one office: confounded |

## Celestial symbols and the religious crossword (owner 16:27 local)
Sun, moon and star symbols, depicted genders and animals become priors for a crossword of the religious texts (a separate board from the accounts). Known letters: the place names inside the formula.
| Z126 | Religious crossword: recover held-out place names | fail as set up; post hoc: all 4 places sit right after A-TA-I-*301-WA-JA (p 0.0005), a place slot; 8 other words there are candidate places |
| Z129 | Do the place-slot words behave like places elsewhere? | untestable (none on tablets); but at Syme each table has a different word in the slot: slot = origin of the offering or offerer, not the sanctuary's name |
| Z127 | Deity-name lexicon (with gender and celestial domain) vs formula words | fail: one match (SI-RU-TE ~ Šaḥar, 'dawn') where chance gives 1.2 (p 0.81) |

| Z130 | Order of the formula's five anchors | pass: 43/43 pairs in canonical order (p 0.0001); most objects carry one anchor |

| Z131 | Formula crossword worksheet | slot 3 = offering forced (oil sign at Syme); slot 1 act or deity; slots 2, 4, 5 open |

| Z132 | Goods signs fused into formula words (offering / origin slots) | fail: p 0.049 with SYZa2, p 1.0 without it (0 of 3); the only evidence is the table that suggested the idea |

| Z133 | JA-/A- prefix alternation: more than chance, and in the religious register? | fail: 3 pairs vs 1.4 by chance (p 0.16); all on inscribed objects, but without SA-SA-RA only JA-WA-PI/A-WA-PI remains (p 0.065) |

| Z134 | Celestial imagery on inscribed objects vs formula words | untestable: no inscribed object with recorded sun, moon, star or rosette imagery; needs per-object motif coding (CMS) |

| Z76 | Lore-weighted dictionary (Z43 survivors in lore domains only) | fail: Semitic 0.69 survivors per word vs 0.76 shuffled (p 0.82); Anatolian p 0.96 |

| Y2 | Animals travel under seal (owner's animals prior) | Linear B: Thebes only (known answer, p 0.0001), Knossos reversed; Linear A: sealed documents lean to livestock (p 0.029, 11 documents, sign list corrected after a look): lead |

- Batch 3 cards (wool documents): the 45-noduli room holds a wool tablet in both sources (HT 12 per BSA, HT 24 per Younger/Schoep); wool amounts are small round contributions; the ligature spans MM III to LM IB at three sites.

| Z135 / Z135b | Deposit binding: same findspot, more shared words? | fail: Haghia Triada +0.002 (p 0.094); Khania + Zakros (Younger's deposits) p 0.26, 29 documents |

| Z138 | Stems shared across registers after stripping A-/I-/JA- | fail: 2 vs 4.6 by chance (p 0.97) |

| Z140 | Pictographic residue: does the 'cow' sign KI lean to livestock tablets? | fail, low power (4 of 36 vs 31 of 325; p 0.47); axe untestable |
