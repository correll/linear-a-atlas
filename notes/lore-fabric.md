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
| Z81 | Lore v2: Mari Kaptara and Egyptian Keftiu goods as domain weights | pre-registered |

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
