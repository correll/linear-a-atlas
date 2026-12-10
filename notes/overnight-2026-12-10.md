# Overnight summary, 10 Dec 2026 (factor graph, Plan P15)

## Hand-over table (10:29Z): what stands and what was withdrawn after the night's corrections

| Claim | Status | Evidence (file) |
|---|---|---|
| Findspot and scribe priors raise Linear B genre recovery (I5, K1) | stands (document genres come from series, not the word key) | data/findspot_gate_lb.json, data/scribe_prior_lb.json |
| Genre factor adds 10-12 points to word classes inside an archive (G11) | stands on the hand key | data/w4_g11_handkey.json |
| Word-class tables do not carry between archives (G11, R3b) | stands (one exception: Pylos -> Knossos with genres, 50% vs 43%, 70 words) | data/w4_g11_handkey.json, data/w3_lengthfree_handkey.json |
| Persons vs places from position inside an archive (R6) | stands, lower: balanced 0.67-0.75 (wide key 0.78-0.86) | data/w4_r6_handkey_*.json |
| Anchor model above chance with Linear A-sized anchors (G12) | stands, lower: 0.45 / 0.64 (chance 0.25) | data/w4_g12_handkey.json |
| Persons rarely recur with changing numbers (R13) | stands in direction (Knossos p 0.001, Pylos p 0.03) | data/w3_lengthfree_handkey.json |
| Unit count: list-layout persons counted 1 (U8) | stands at Pylos (9 of 9); Knossos too few | data/w3_u8_handkey.json |
| Crib names receive measured amounts, fractions included (U13, U14, W17) | stands, also on the cleaner crib set (11 entries) | data/u13_fractions_la.json, data/u14_amount_persons_lb_handkey.json, data/w17_clean_cribs.json |
| No available referee can judge a Linear A person / non-person split (V1, V2, V4) | stands | data/v1_power_lists.json, data/v2_power_referee.json, data/v4_power_amountlist.json |
| KU-RO arithmetic: whole totals balance 9 of 20 (p 0.0001); fraction totals 1 of 5 (U18); Linear A sums the lines above more often than Linear B (U23), gap closes on single-commodity Linear B (4 cases, U24) | stands (no word key involved) | data/u18_fraction_arith.json, data/u23_balance_compare.json, data/u24_balance_single_lb.json |
| Object type splits 11 of 15 cross-site words (V6); offering objects barely move genres (V9); words shared by stone vessels and tablets stand outside the formula (V11) | stands (descriptive) | data/v6_object_split_la.json, data/v9_offer_genres.json, data/v11_shared_positions.json |
| Linear A name/non-name split (G14, 13 non-names) | WITHDRAWN at 07:10 (word-length artifact) | CLAUDE.md G14 |
| Person ranking from persons alone (S4, AUC 0.91 / 0.86) | WITHDRAWN (wide key is format-defined; hand key 0.60 / 0.62) | data/w2_pu_handkey.json |
| Crib contamination ruler 10-20% (S9), atypical-drop control (S14), 'Linear B works, Linear A fails' contrasts (U5-U7) | WITHDRAWN (rested on wide-key Linear B numbers) | data/w3_u5_handkey.json |
| Person / non-person split of Linear A via cross-site and numbers checks (S16-S23) | WITHDRAWN (referees fail on Linear B, U1-U4) | CLAUDE.md U1-U4 |
| Evidence-store 'place' kind from co/factors.py | FLAGGED for the owner: all 86 confident factor places are offering-object words (W11); the 10 confident places in the ledger rest on anchors and lists (W13) | data/factors_nooffer.json, data/w13_place_sources.json |
| Older calibrations (quantity, combine_check, list_rules, solve) | FLAGGED: person-side rates shrink on the hand key (W7); site untouched | data/*_handkey.json |
| 27 crib 'persons' | FLAGGED: 3 attested Linear B persons, 24 assumed by default (W15); KU-PA-RI likely a place (W14) | data/w15_crib_partner_classes.json |


**Second correction (09:35Z, read first):** the strong Linear B word-type numbers of P23–P25 (S4 AUC 0.91 / 0.86, U5 gate, U8, R6) used the 'wide' answer key, whose persons are DEFINED by tablet format (the word before '/' on Knossos D tablets, before AES on Pylos Jn, NAME / PLACE VIR 1 on Knossos As). A position model partly learns that rule. With the hand key alone, S4 falls to AUC 0.60 / 0.62. All wide-key position results are suspect until rerun.

W3, done on the hand key:
- **Survives:** the quantity clue (persons rarely recur with changing numbers; Knossos p 0.001, Pylos p 0.03), and the unit count in Haghia-Triada-style lists at Pylos (9 of 9).
- **Weakens:** the sibling clue (p 0.07).
- **Fails:** person ranking from position (AUC 0.55–0.62), and every Linear B vs Linear A contrast built on it (S9, S14, U5–U7). Those are withdrawn.

W4 (anchor model and early gates on the hand key):
- **Persons vs places from position:** survives at a lower level (balanced 0.67–0.75, chance 0.5).
- **The genre factor inside an archive:** still adds 10–12 points (G11).
- **G12** holds above chance (0.45 / 0.64, chance 0.25).
- **G6 and G8** were on the hand key all along.

What stands from the night: the word-length retraction; the crib names explained as recipients of amounts (U13–U14); the referee limits (V1, V2, V4); the KU-RO arithmetic (U18–U23); object type (V6, V9–V11).

**Update at 08:23Z (read before the 07:10 correction):** after the length retraction I tested 3 more lists of hypotheses (P23-P25, about 90 numbered tests, each set before running and recorded in CLAUDE.md with its result). Short version:
- **Linear B, word types:** can be learned inside one archive without word length, even from persons alone (AUC 0.86-0.91), with about 3 known examples per class. The clues mostly do not carry between archives because they come from tablet layout.
- **Haghia Triada:** uses a third list layout. In Linear B tablets with that layout, a word's position cannot tell persons from other entries either (U7), but persons are always counted '1' (U8, 26 of 26).
- **The 27 crib names:** the doubts raised tonight (repeated changing numbers, siblings, scatter) are explained by how the cribs were picked and by list type. On this layout they receive measured amounts, fractions included (U13), as Pylos persons do in lists of amounts (U14). They stand.
- **No validated person / non-person split of Linear A words exists yet.** S16-S23 were withdrawn because the checks they relied on fail on Linear B (U1, U2, U4).
- **Arithmetic:** KU-RO totals with whole numbers balance 9 of 20 (p 0.0001); totals with fractions 1 of 5.
- **Later (P26, 09:15Z): the word-type question is closed for the present data.** The counting check can't separate the readings at Linear A's list mix (V1). The one referee that works on Linear B loses all power if Linear A names sit in amount lists (V4). This goes in the paper's limits section, with numbers.
- **Object type** (stone vessel vs tablet) cleanly separates 11 of the 15 words found at 3+ sites (V6).
- Nothing from tonight is in the paper or the site findings.

**Correction at 07:10 (read this first):** the Linear A name/non-name result below (G14, the 13 non-names, the cross-site check) is a word-length artifact. All 13 'non-names' are two-sign words, as are the transaction anchors KU-RO and KI-RO; the model learned 'two signs = non-name'. Without the length feature the split and the cross-site check disappear (p 0.53). The Linear B results (findspot prior, genre factor inside an archive, failure of transfer between archives) are unaffected. Length check of earlier results (G30): roles3, the evidence store and combined_kinds are not carried by length (roles3 0.714 -> 0.690 without it, p 0.0001). The anchor model is parked (G29): Linear A has no non-name anchors except two-sign KU-RO/KI-RO and PO-TO-KU-RO. Acrophony test (I11): not supported, and the Linear B control shows it has little power.


The owner asked (20:54) to keep working all night on the factor graph and to add word type to it.

## What works
- Document genres in one model (G1): Knossos-tuned weights raise genre recovery at Pylos 54.7% -> 62.8% (people lists 0.65 -> 0.81); no gain the other way.
- Findspot as a prior passes the Linear B gate (I5): Pylos +4.6, Knossos +9.5 points.
- Word classes inside one archive (G11, G12): the document-genre factor adds 7-12 points; with Linear A-shaped anchors (30 persons, 3 places, 3 transaction words) balanced class accuracy is 0.59 (Pylos) and 0.74 (Knossos), chance 0.33.
- Linear A (G14): learned from Linear A's own anchors (27 persons, 1 place, 3 transaction words), the model splits names from non-names, and the split predicts something it never saw: non-names on 2+ documents are found at 2+ sites 47.5% of the time against 14.0% for names (p 0.0005 within document-count strata). Leave-one-anchor-out: persons 26/27, transaction 2/3.
- Calibrated (G13): 13 Linear A non-name words at 0.8+: SA-RA2, A-DU, DA-RE, MA-DI, KA-PA, SA-RU, SA-MA, *306-TU, KU-PA, RE-ZA, TE-RI, *21F-*118, A-RI.

- Robustness (G19, G21): the 13 non-names survive all 41 anchor-drop and relabel runs; with KU-RO held out the model still calls it a non-name (p 1.0). The Linear A split does not depend on the genre factor (removing or shuffling genres changes nothing), so in Linear A the slot patterns learned from Linear A's own anchors do the work.

- Context (G23): the 13 non-names are rarely on people lists (13.8% vs 33.1% for names of the same frequency, p 0.0001), but also less often on accounts with KU-RO (27.7% vs 40.8%) - the opposite of what I predicted. SA-RA2 sits mostly on aromatics/dye documents. Three of the 13 were proposed before (SA-RA2 Schrijver 2014; A-DU Pope 1958, Younger 2024, Salgarella 2025; KA-PA Gordon 1957, Pope 1958); the other 10 still need a library check before calling them new.

- Library check of the 13 (G22, preprints not used): 5 agree with published term readings (SA-RA2, A-DU, KA-PA, KU-PA, SA-MA), 3 disagree (MA-DI is read as a personal name; DA-RE as a place; *306-TU stands in a list of names), 3 have non-name readings only in preprints, 2 have no reading at all (TE-RI, A-RI). The list is useful but not clean.

- Totals (G25): in Linear B, totalling words stand mostly on land and bronze-allotment tablets (named holders with amounts); in Linear A, KU-RO stands mostly on lists of names with amounts. Same accounting habit in both scripts.

- Where the shared-word tie helps (G32): only on documents that share words with many others (Pylos, 21+ neighbours: 60% -> 80%). Two thirds of Knossos and of Linear A documents share no word with any other, which is why the gain is one-directional and why little can be expected for Linear A genres.

- What carries the genre gain (G33): at Pylos, a handful of frequent words that belong to one kind of document - ko-wo and ko-wa (boys, girls) on people lists, o-na-to, ko-to-na, pe-mo, e-ke on land tablets. Without words on 20+ tablets the gain vanishes. Linear A's frequent words (KU-RO, KI-RO, recurring names) run across document kinds, which is why the same model pulls Linear A documents towards 'other' (G31). Next test (G34): use only frequent words concentrated in one kind of document (SA-RA2 on aromatics tablets is a candidate).

## What failed
- Tables learned on Linear B do not carry to Linear A (G3) - or even from Knossos to Pylos (G11: 10-17%, below the commonest class).
- With a representative Linear B key the first word-class model lost accuracy; fixed by learning genre-class links on inferred genres (post hoc, G6 revised).
- Against published word categories (G18) the pre-registered comparison fails (p 0.17); unambiguous categories only (post hoc) agree 66% vs 52% (p 0.027). The model's name side is too broad.
- A list-length feature does not fix the three likely names among the 13 (G26).
- Places cannot be learned in Linear A (one accepted place on administrative documents; G16).

- Why the misses (G27): in Linear B, names and terms standing before numbers differ consistently only in how many documents they occur on. The Linear A non-names are frequent words (6 documents on average against 1.5 for name anchors), so frequently recurring names like MA-DI and DA-RE get misclassed. The cross-site check controls for this and still holds.

## Next (CLAUDE.md G19-G21)
Robustness of the 13 non-names to anchor changes, their context, and a genre-swap test of whether the genre factor carries the Linear A result.

## State of play at 03:45 local (08:45Z)
- Holds (Linear B gates): findspot as a genre prior (I5); a document-genre factor inside one archive (+7-12 points on word classes, G11); the shared-word tie between documents (+8 points at Pylos), which works through frequent words specific to one kind of document (G33) and keeps two thirds of its effect when those words are picked without the answer key (G34).
- Does not carry to Linear A: word-class tables learned on Linear B (G3, G11); the anchor model (length artifact, G14 retracted); the shared-word tie (Linear A's frequent words run across kinds of document; with the safe restriction it changes 8 of 516 documents).
- Implication for the paper: the factor graph is a sound method with clear Linear B gates and an honest negative for Linear A - Linear A lacks the frequent, document-specific words and the varied anchors that make it work. What would change this: new anchors (place names, commodity words) of several lengths.

## After 04:00 local (09:00Z onwards)
- Names cluster by findspot in Linear B (I7: Pylos p 0.023, Knossos p 0.0001); Haghia Triada tablets point the same way (n.s.).
- Failed or not supported: acrophony (I11, low power), local pictograms (I12), equal shares (T5), room spread as a name/term cue (P16 H1), genre-concentrated frequent words as terms (P16 H2). I10 (vessel shapes) infeasible without a shape typology.
- The scribe as a genre prior (P17 K1): on Linear B it beats findspot (Pylos +11.5, Knossos +20 points). At Haghia Triada hands lean to genres (Scribe 9 people lists, Scribe 2 aromatics, Scribe 8 oil/rations), p 0.069 beyond findspot.
- Scribe in the factor graph (K4-K6): an answer-key-free scribe tie beats the room tie for Pylos genres (59.1% vs 55.2% alone; 64.2% with shared words) but does not improve word classes; on Linear A it moves 5 documents to people lists (output only). K3 (people-list hands write the KU-RO documents) not supported.
- Hand spread (P18 L1): in Linear B, personal names are written by more different scribes per tablet than terms are (0.65 vs about 0.4 at both sites) - the opposite of my prediction, but the same at both archives and independent of word length. Next: test it as a factor across archives (L2).
- Hand spread as a feature (L2) gives no consistent gain - most words are on too few tablets with a known scribe; at Haghia Triada the evidence store's names lean the Linear B way (L3) but on only 17-21 words.
- Rescuing 'other' documents by scribe (P19): the scribe's other documents carry real information on Linear B (15.6% / 49.1% right vs 3% / 8% by chance), but most 'other' documents really are other, and no trust rule carries from Knossos to Pylos. 44 Haghia Triada candidates listed (data/rescue_other.json), not a finding.

## Short version for the morning (05:10Z)
1. Two document-level priors pass on Linear B and are new tools for Linear A: findspot (+5-10 points) and scribe (+12-20 points; as an answer-key-free tie +4 points at Pylos).
2. Names stay local in Linear B: they cluster by findspot, and are written by more different scribes per tablet than terms - both checked at two archives.
3. Word classes cannot be carried from Linear B to Linear A (not even Knossos -> Pylos); inside Linear A the anchors are too few and too short, and tonight's apparent Linear A split was a word-length artifact (retracted).
4. Nothing tonight is yet a Linear A finding; the paper-ready parts are the Linear B-gated methods and the negative results that bound what Linear A can give.

## Multiple testing (data/pvalues_overnight.json)
29 pre-registered tests ran overnight; after Benjamini-Hochberg at 5%, six survive - all on Linear B: findspot genre prior (Pylos, Knossos), scribe genre prior (Pylos, Knossos), names clustering by findspot (Knossos), same-genre scribes sharing vocabulary (Knossos). No Linear A test survives. These are kept apart from the site's findings ledger until you decide what goes into the paper.
- Scribal specialisation (P21 O1): Haghia Triada hands are about as specialised by kind of document as Mycenaean hands in matched samples (0.13 vs 0.14 / 0.13) - an administration organised the same way, within wide limits.

## Candidate figure: paper/fig_overnight_gates.pdf (script paper/fig_overnight_gates.py)
(a) Linear B document priors: genre recovered from commodity signatures alone, with the findspot and with the scribe (leave-one-out; both priors p < 0.0001 by 10,000 label shuffles). (b) Word classes on the hand key (redrawn 09:53Z; the wide key's format-defined persons made the earlier panel partly circular): inside an archive, the genre factor adds 10-12 points (Pylos 22% -> 33%, Knossos 51% -> 63%), and slot evidence alone is at or below the commonest-class rate (dashed lines) at Pylos. Carried to the other archive the classes collapse, except Pylos -> Knossos with genres (50% vs 43%, 70 words). (c) The overnight Linear A anchor model classed 316 of 766 words as non-names only through word length; without length 4 remain and the cross-site check disappears. For the owner to decide whether it belongs in the supplement.


### 05:59Z  P23 R1-R3: word-type cues without length (Linear B)
Where the next token falls, and whether a word heads its tablet, tell persons from places and terms well inside an archive (p 0.0001 at both sites, length held fixed), but the two archives point opposite ways: at Knossos a person heads a one-person tablet and is followed by a word, at Pylos a person sits inside a list and is followed by a logogram. A model fitted on one archive and used on the other gets worse than length alone. These cues come from tablet format, so the word-type layer has to be learned inside each archive, which for Linear A means from its own few anchors (R4-R6 next). Seal motifs (I3): one geometric seal sealed only name roundels and the figural seals sealed commodity roundels, but that is one seal against seven, so it stays an observation.

### 06:02Z  P23 R4-R6: what the word-type layer needs
Without word length the Linear B anchor model does better, not worse (balanced accuracy Pylos 0.51 -> 0.56, Knossos 0.73 -> 0.88). Telling persons from places needs only about 3 known examples of each per archive (balanced 0.78 at Pylos, 0.85 at Knossos). Linear A has 27 known persons but only 1 accepted place on its administrative documents (PA-I-TO), so its layer sits at chance (0.31 vs 0.33). The bottleneck is known places, not the method. R7 (pre-registered) tries the candidate place names with an independent check; R8 and R9 ask which Linear B archive Haghia Triada resembles and whether a Haghia Triada layer carries to the other Linear A sites.

### 06:03Z  P23 R7-R8
Adding the candidate place name RI-KA-TA gives Linear A two place anchors; the model still cannot recover either when it is held out, so there is no place layer (R7 fails). Haghia Triada writes its names differently from both Linear B archives: a name followed straight by a number inside a list (two thirds of uses), where Knossos puts a name at the head of a one-person tablet and Pylos puts it before a commodity sign (R8). Haghia Triada is as far from either archive as the two are from each other, so Linear B cannot tell the Linear A model which way the position cues point.

### 06:11Z  P23 R10-R12: lists that count people
The idea was that words in lists counting men or women are personal names. On Linear B it is wrong: those lists name groups (the women of a place, the rowers of a town), and only 5% of their entries at Pylos are individuals. So this gives no new Linear A names. Of the words on the names-only roundels, only PA-SE-JA turns up on a tablet, counted as 20 men, which makes it more likely a group or place than a person. Next: R13 (does a word's count vary between uses?) and R14 (does it keep the same neighbours from list to list?), both of which need to work across the two Linear B archives before they go near Linear A.

### 06:12Z  P23 R13-R15: the first cue that crosses archives
A word whose number changes from one use to the next is rarely a person in either Linear B archive (4 of 50 at Knossos, 6 of 42 at Pylos), and a model fitted on one archive with this cue beats the other archive's commonest class, if only just. It is the first word-type cue tonight that survives moving between archives, because it is about what gets counted, not where words stand. Applied to Linear A it clashes with the name cribs: 7 of 27 crib persons recur with changing numbers, where Linear B persons do that 5% of the time (p 0.0003; this check was added after seeing the result). Either Haghia Triada lists the same people again and again, or some crib "persons" are not persons; R16 is set up to tell these apart.

### 06:17Z  P23 R16: same office or a different kind of word?
The 7 crib names that recur with numbers mostly stay at one site and in one room (6 of 7 at a single site; TA-NA-TI and DI-DE-RU on three or four Haghia Triada tablets), which looks like one office listing the same people again. But they don't stand out significantly from other recurring words (findspot p 0.18), so it stays open. R17 asks first how real persons recur in Linear B: by one hand, in one office?

### 06:17Z  P23 R17
In Linear B, persons who recur with numbers are not more often written by one hand than other recurring words (Knossos p 0.46, Pylos p 0.91). So 'one office listing its people again' isn't how real persons recur there, and the Linear A lean in R16 doesn't count as evidence. R15 stays open: the clash between the quantity clue and the name cribs is unexplained.

### 06:23Z  P23 R19
Adding the quantity clue to the Linear B model that works inside one archive changes its accuracy by between -0.01 and +0.02, which is noise. Inside an archive, word position already carries what this clue knows; its value is only that it carries over between archives. R20 asks whether it can find places with no known place names at all, which is exactly what Linear A lacks.

### 06:23Z  P23 R20
The anchor-free rule (numbers change AND the same neighbours come back) does not find places in Linear B: at Knossos it picks out terms, at Pylos it is no better than chance. In Linear A it would also flag three of the crib names. Places in Linear A stay out of reach without more known place names.

### 06:24Z  P23 R22
What a word is written before hints at its type in both Linear B archives: shepherds stand before sheep signs (20% persons at Knossos, 59% at Pylos), while grain and oil entries are almost never persons. But only four commodity groups are common enough at both sites, so the agreement (rho 0.80) isn't significant (p 0.16). R24 tests the livestock rule directly across archives; it was set up after seeing these numbers, so it counts for less.

### 06:30Z  P23 R24-R29: what carries between archives, and a doubt about the Linear A names
- The rule that entries before animal signs are persons doesn't carry from one archive to the other (R24).
- R26: a word that has a "sibling" (another word identical except its last sign) is less often a person in both archives (41% vs 75% at Knossos, 29% vs 54% at Pylos). With the changing-numbers clue and no length, this is the only combination tonight that beats the commonest type in both directions (R29), by 4 and 0.3 points, and I chose that combination after seeing R27.
- R28: the 27 Linear A words taken as names (because they match Linear B names) have such siblings far more often than chance (16 vs 6.8 expected). That is the opposite of Linear B persons.
- R15 already found these words recurring with changing numbers far more often than Linear B persons do. So two clues calibrated on Linear B say these words don't behave like Linear B names. Either the clues don't carry into Linear A, or many of those 27 words aren't names. R30 is the next test. It can only show whether matching to Linear B favours words from stem families, so it settles part of the question, not all of it.

### 06:35Z  P23 R30, R32: the doubt about the names was mostly an artifact
The Linear B names that the Linear A words were matched to have siblings far more often than other Linear B names too (18 vs 8.9 expected, p 0.0003). The matching lets the last sign differ, so it can only find words from common stems, on both sides. Linear A words from such stems also recur with changing numbers about twice as often as other words. Measured against those words instead of all words, the crib names' excess shrinks from p 0.0003 to p 0.04 (R15; I first wrote 'about 0.07' before computing it), and the sibling reversal (R28) is fully explained. The crib names stand, with a small open question about recurrence. The lesson for the model: cues measured on words picked by matching need controls picked the same way.

### 06:41Z  Correction to R32, and R31, R33
- **R32 was wrong.** Its baseline included the names themselves and words never written on administrative tablets. Against proper comparison words (R33: words of the same length whose stem is also a Linear B stem, also from administrative tablets), the sibling excess is explained by how the names were picked (p 0.10). The recurrence excess is not: 7 recurring with changing numbers vs 1.7 expected, p 0.0016. So R15 stands. Seven of the Linear A words matched to Linear B names recur with changing numbers far more than comparable words do. R34 and R35 ask whether Linear B has persons who behave like that (collectors who own flocks) or whether these are more likely terms.
- **R31:** the narrow cross-archive pass of R29 doesn't survive a split by Pylos series (0.18 accuracy against 0.82 for always guessing the commonest type). Changing numbers plus siblings is not a clue that travels.

### 06:47Z  P23 R34-R36: the 7 recurring names
In Linear B, the persons who come back with different numbers are flock owners written before sheep signs (9% of such words at Knossos, 15% at Pylos; the rest are mostly places). The 7 Linear A words never stand before a commodity sign at all: they carry small bare numbers (1, 2, 5, 9, fractions; at most 20). Linear B has almost no words that behave like that, names or not, so this is a Haghia Triada list format that Linear B can't explain. The doubt about these names doesn't count as evidence against them. R37 checks whether their tablets balance against a KU-RO total, which would make them recipients in a tally.

### 06:47Z  P23 R37: do their tablets add up?
Most of the tablets carrying the 7 words have no total. On HT 88, PA-JA-RE (and another crib name, SA-MA-RO) are among six words with one unit each, which KU-RO 6 sums exactly. On HT 117a, KI-DA-RO sits in a list of single units right after a list that balances to KU-RO 10. One balancing tablet instead of the two I asked for, so the test fails. But where these words do sit in tallies, they are counted one each, like names in a personnel list.

### 06:53Z  P24 S1-S5: ranking names from names alone
- **S1:** lists where every entry counts 1 hold more persons in both Linear B archives (39% / 47% vs 16% / 12%), but there are only about a dozen such lists per site, so it misses the threshold I set (p 0.03 and 0.05 vs 0.01).
- **S4:** with only 27 known persons and no other labels, the position clues rank Linear B words by personhood very well (AUC 0.91 at Knossos, 0.86 at Pylos). That is the situation Linear A is in.
- **S5:** in Linear A the same ranking puts the known non-persons (KU-RO, KI-RO, PO-TO-KU-RO, PA-I-TO) among the person-like words, because at Haghia Triada nearly everything stands in a list before a number.
- **S6** adds the size of the number, which should separate a total from a name.

### 06:54Z  P24 S6-S7
Adding the size of the number (S6) or the word's place in the list (S7) doesn't help. At Haghia Triada, KU-RO, KI-RO, PO-TO-KU-RO and PA-I-TO still rank among the name-like words. On Linear B the same ranking works (AUC about 0.9). S8 asks whether that is the list format or a mix of names and non-names among the 27 Linear A names, by deliberately spoiling the Linear B anchor names and watching what happens.

### 06:59Z  P24 S8-S9: how clean are the 27 Linear A names?
- **S8:** the Linear A check I used in S5–S7 was too strict. Even with clean names, the Linear B ranking leaves its totals near the middle and, at Pylos, most place names in the top half. Spoiling 30% of the Linear B anchor names wrecks the ranking (AUC 0.92 → 0.52 at Knossos).
- **S9:** this gives a ruler. How often a held-out anchor name still ranks above the middle falls steadily as the anchor names get spoiled. Linear A's names score 0.74, which on the Linear B ruler means about 10–20% of the 27 (roughly 2–5 words) may not be names. It's an upper bound, since the Haghia Triada format blurs the ranking too.
- **S10** asks which of the 27 those are.

### 07:00Z  P24 S10-S11: which names are doubtful?
The 7 names that recur with changing numbers are the most name-like by position, so the two doubts point at different words (S10). The least name-like by position are MA-TE-RE, A-PA-RA-NE, TA-NA-TE, I-JA-TE and KU-PA-RI. Only I-JA-TE ever appears off the account tablets, and once isn't enough to say anything (S11, p 0.15). S12 checks that the word-type results don't depend on these five.

### 07:05Z  P24 S12-S13
Without the five doubtful names, the Linear A model stops calling nearly every word a person (99% → 70%), and for the first time classes about a hundred words each as totals-like and place-like. Dropping five random names never does this (200 tries; the lowest was 88%). But those five were picked for being the least typical names, and dropping atypical examples narrows any class. S14 runs the same move on clean Linear B names to see whether that alone produces the effect.

### 07:06Z  P24 S14: a Linear B check on dropping the five
Dropping the five least typical names from clean Linear B anchors lowers the share of words called persons by only 6–8 points; in Linear A the drop was 29 points. So most of the Linear A shift isn't just the side effect of removing atypical examples, which moderately supports some of the five being non-names. Without them, the Linear A model again calls SA-RA₂, KA-PA, MA-DI, SA-MA and other two-sign words totals-like: words from the retracted length artifact. S15 tests whether length is leaking back in through the other clues before anything is made of it.

### 07:11Z  P24 S15-S17: length is not back
- **S15:** the words the pruned model calls non-persons have exactly the same length mix as all words (unlike G14), so length is not leaking back in.
- **S16:** non-persons turn up at two or more sites more often than predicted persons (41–47% vs 24%, within length and document-count strata, p 0.045). That only just passes, and I tried it after the stricter version missed (p 0.12).
- **S17:** the "place" predictions travel between sites like terms, whereas real Linear B places stay home. So this model can at best split persons from non-persons, nothing finer.
- **S18** asks the same question with a different signal: whether non-persons stand next to commodity signs more often.

### 07:11Z  P24 S18b: a second, independent check agrees
The pruned model never sees the numbers, so numbers make a fair check. The words it calls non-persons are followed by 10 or more in 38% of uses, against 28% for its persons (p 0.035). With the cross-site check (p 0.045), two independent signals agree on its person / non-person split. Both are near the line, and the model rests on tonight's choice of five names to drop. S19 repeats both checks on models with five random names dropped, to see whether that choice matters.

### 07:17Z  P24 S19
Dropping five random names instead of the five doubtful ones gives models that still call almost everything a person (95–99%). None of 20 passes both checks, but with only 6–38 non-persons each they have too little power to say much. S20 compares at equal size: each model's 229 least person-like words.

### 07:18Z  P24 S20: the signal is real; the five names dilute it
At equal size (each model's 229 least person-like words), all 20 models with five random names dropped point the right way on both checks: non-persons travel between sites more often and carry bigger numbers. Few reach significance alone. The model whose dropped five are the doubtful ones sits at the strong end. The effect grows the more of the doubtful five a random draw happens to include, but I spotted that after the fact, and the 20 models share most of their anchor names. S21 tests it properly by dropping one name at a time.

### 07:24Z  P24 S21: one name at a time
Dropping one name at a time, the numbers check rises steadily the less name-like the dropped name is (rho −0.77, p 0.0001). The cross-site check shows no such trend, so the test as I set it fails. More important: the model that keeps all 27 names already shows both signals when compared at equal size. So the person / non-person ordering doesn't depend on dropping anyone. S22 makes that unpruned model the reference and checks that the cut-off of 229 words doesn't matter.

### 07:25Z  P24 S22: the honest headline
With all 27 names kept, the person / non-person ordering points the right way at every cut-off, but none of it is significant (p 0.10–0.23). It only became significant after dropping five names that I picked using the same Linear A data. So the fair statement is: a consistent but not yet significant split. S23 tries a cleaner rule that doesn't look at Linear A usage: keep only names whose Linear B match is spelled exactly the same.

### 07:28Z  P24 S23: the split does not survive a clean rule
Keeping only the 6 names whose Linear B match is spelled exactly the same, both checks point the wrong way (non-persons travel less, and carry smaller numbers). So the person / non-person ordering of S16–S22 depends on which names are used as anchors. My verdict for P24: there is no robust word-type split in Linear A built from these names. S24 checks on Linear B whether six anchors are simply too few, in which case this test says nothing either way.

### 07:35Z  P24 S24, and where the word-type work stands
The numbers check isn't a universal referee: at Pylos the real persons carry numbers of 10 or more as often as non-persons do (flocks, rowers). So neither the earlier pass (S18b) nor the reversal (S23) counts for much.

**Wrap-up of P23–P24 (word type in the factor graph):**
- On Linear B, a word-type layer works well inside one archive, without word length. Persons can even be ranked from persons alone (AUC 0.86–0.91), and about 3 known examples per class suffice.
- The clues mostly don't carry between archives, because they come from how tablets are laid out. Haghia Triada has a third layout of its own.
- For Linear A, the 27 crib names give a consistent but not significant person / non-person ordering. It became significant only after data-driven pruning, and it reverses when only exact-spelling matches are used.
- About 2–5 of the 27 names may not be names (S9).
- The referees themselves need checking first (P25 U1–U2).
- Nothing from these nights is ready for the paper.

### 07:41Z  P25 U1-U2: the referees fail
In Linear B, where the answers are known, persons turn up at both Knossos and Pylos as often as other words do (13% vs 12%). Only places stay at one site. So the cross-site check couldn't tell persons from non-persons either. Both referees I used for the Linear A split (S16–S23) fail on known Linear B words, and I'm withdrawing all those results as evidence either way. Any later attempt needs a referee that passes on Linear B first.

### 07:41Z  P25 U3-U4
- **U3** can't be done: the museum layer is a selection of famous objects with only building-level findspots.
- **U4:** the one clue that does work on known Linear B words in both archives (words whose numbers change between uses are rarely persons) finds no person / non-person split in the Linear A model (7.0% vs 8.8%, p 0.85).

So the honest verdict for tonight's word-type work in Linear A is negative. U5 tries using that clue to supply the non-person examples Linear A lacks.

### 07:47Z  P25 U5-U6
On Linear B, using words whose numbers change as the non-person examples works well (AUC 0.90 / 0.82). In Linear A it fails: a held-out crib name ranks above the middle only 26% of the time, against 87–90% for Linear B names. The crib names look more like the recurring-number words than an average word does. Names written only at Haghia Triada do worst (14%), and those from other sites less badly (42%). So the Haghia Triada list format is part of the story. U7 asks whether Linear B tablets laid out like Haghia Triada lists reproduce the failure, which would let the format alone explain it.

### 07:53Z  P25 U7: the list format explains the Linear A failure
Restricted to Linear B tablets laid out like Haghia Triada lists (a word followed straight by a number), the same model collapses just as it does in Linear A. A held-out name ranks above the middle 27% / 16% of the time (Linear A: 14–26%). At Pylos, names even rank below the recurring-number words. The samples are small (13 and 11 persons), but the pattern is clear: in this format, a word's position can't tell a person from any other entry, even in a script we can read. So the Linear A word-type failure needs no doubt about the crib names to explain it. The one candidate left is the count itself (U8: are persons more often counted as 1?).

### 07:54Z  P25 U8-U9: counting
- **U8:** in Linear B lists laid out like Haghia Triada's, every person is counted as exactly 1 (26 of 26 at the two sites). Other entries rarely are.
- **U9:** in Linear A lists of that layout, the totals are never 1 (0 of 24), as expected. But the crib names get 1 no more often than other entries (34% vs 33%).

So either many crib names aren't persons, or these Linear A lists give amounts to people (rations) rather than counting heads. U10 checks how Linear B ration lists to named persons look.

### 07:59Z  P25 U10-U12: counting, continued
- **U10:** in Linear B lists that give amounts (word, commodity sign, number), persons are never counted as 1 (0 of 42).
- **U12:** in Linear B lists laid out like Haghia Triada's (word, then a number directly), persons are counted as 1 every time, whether or not a commodity sign appears elsewhere on the tablet (26 of 26).
- On that same layout, the Linear A crib "persons" are 1 only 10 times out of 29. So on this layout they don't behave like Linear B persons.
- U11's way of telling list types apart (by any commodity sign on the tablet) doesn't split anything in Linear B, so it says nothing.
- Two readings remain: many crib names aren't persons, or Linear A writes amounts to persons without a commodity sign in between.
- **U13** uses fractions, which only measured amounts can have, to tell these apart.

### 08:05Z  P25 U13-U14: the crib names are recipients, and that explains the doubt
- **U13:** on the Haghia Triada layout, crib names carry fractions (¼, ½, 1⅛, 9¼) as often as other entries do (21% vs 14%). Heads can't be fractional, so these lists give measured amounts to the named words.
- **U14:** at Pylos, persons in lists of amounts recur with changing numbers 42% of the time, while the Linear A crib names do so 26% of the time.

So the long-standing doubt (R15: crib names recur with changing numbers far more than Linear B persons) is explained by the kind of list, not by the names being wrong. The crib names stand. U15 checks whether their tablets carry ration goods.

### 08:11Z  P25 U15-U16
- **U15:** the tablets carrying crib names have ration signs no more often than other list tablets (29% each). Most such tablets have no commodity sign at all.
- **U16:** the crib names don't cluster. Only 3 tablets carry two of them, against about 5 expected by chance.

U17 checks whether real Linear B names cluster under the same test before I read anything into this.

### 08:16Z  P25 U17
Real Linear B names don't cluster on list tablets under the same test either (Knossos p 0.10, Pylos p 0.62; too few tablets and names). So U16 says nothing, and nothing from U15–U17 counts against the crib names. Next (U18) is a change of subject: does scribal arithmetic with fractions balance as often as arithmetic with whole numbers?

### 08:29Z  P25 U19-U21: totals that are almost right
- **U19–U20:** two of the Linear A totals with fractions (HT 9a, HT 13) miss their entries by less than 1 (by ¾ and ½), which is more than chance (p 0.018, but only two cases). Counting them, 12 of 25 KU-RO totals agree with their entries.
- **U21:** at Knossos, Linear B totals also miss by exactly one unit now and then (2 of 10, p 0.05).

So "almost right" totals look like ordinary scribal practice, but the counts are tiny. U22 adds the Pylos totals.

### 08:36Z  P25 U22-U23: totals in both scripts
- **U22:** at Pylos, totals that miss by one aren't above chance (1 vs 1.9), so "almost right" isn't a pattern in Linear B overall. The Linear A pair is best read as fractions handled differently.
- **U23:** Linear A KU-RO adds up the lines right above it more often than Linear B to-so does, each compared with chance (+0.35 vs +0.11 per total). The 95% interval of the difference only just misses 0.
- My guess is how totals are written: Linear B totals often cover several goods or a whole series. **U24** tests that by keeping only Linear B tablets with one kind of goods.

### 08:46Z  P25 U24-U28, and a turn to power
- **U24:** the arithmetic gap with Linear B closes on single-commodity Linear B tablets, but there are only 4 of them.
- **U25:** only 2 totals stand over head-count lists, too few to compare.
- **U26:** Zakros writes lists like Haghia Triada. Khania and Phaistos sit between Haghia Triada and Knossos-B. No Linear A archive looks like Pylos.
- **U27:** Khania and Phaistos have too few cribs and no repeating words.
- **U28:** Zakros shows the same mixed picture as Haghia Triada, on 6 entries.

The word-type questions can't be settled with the present tablets. P26 turns to power: how many more tablets of this kind would decide them.

### 08:53Z  P26 V1: why the counting check can't decide
I simulated the counting check with Linear B's rates for head-count lists and amount lists. "The crib names are persons" and "they're half persons, half terms" make the same prediction when about 3 in 10 lists are head counts. That is exactly where Linear A sits (crib names counted 1 in 34%, others 33%). So no number of new tablets would settle it with this check alone; what's missing is knowing which tablets are head counts. V3 tries the best proxy available: tablets with fractions are certainly amount lists.

### 08:59Z  P26 V2: power isn't the problem
If Linear A words behaved like Linear B words, the one referee that works at both Linear B sites would easily detect even a mediocre Linear A split (power 0.95–1.0 with today's 765 words). It found nothing (U4). Either the Linear A split is poor, or Linear A persons have changing numbers as often as other words because they stand in lists of amounts, as Pylos persons do in such lists. V4 measures how much of U4's null that alone explains.

### 09:04Z  P26 V4: the last referee can't judge Linear A either
If Linear A names sit in lists of amounts, as Pylos persons do in such lists, they change numbers more often than other words. Then the one referee that works at both Linear B sites points the wrong way and has no power (0.00–0.02). So U4's null says nothing about the Linear A model.

Conclusion for the word-type line: with today's tablets, no available referee can judge a split of Linear A words into persons and non-persons. That is a real finding for the paper's limits section, with numbers: V1, V2 and V4.

### 09:17Z  Draft paragraph for the paper's limits section (word types in Linear A)
Can Linear A words be sorted into personal names and other words? On Linear B, a model using where words stand on the tablet does this well inside one archive (AUC 0.86–0.91 from persons alone). But its clues come from tablet layout and don't carry between archives. Haghia Triada and Zakros use a list layout in which, even in Linear B, position can't tell persons from other entries.

The one clue that works at both Linear B sites, a number that changes from one use to the next, also loses all its power if Linear A names stand in lists of amounts (V4). The fractions after them suggest they do (U13).

With today's tablets, no available check can therefore judge such a split (V1, V2, V4). Deciding it needs tablets whose list type (head count or amounts) is known independently: for example, more lists that end in a balancing KU-RO, or new finds with commodity signs between names and numbers.

### 09:53Z  W5-W6
- **W5:** the candidate figure's panel (b) is redrawn from the hand key and checked by eye. Its caption is updated.
- **W6:** the site's findings contain none of tonight's numbers. But five older calibration scripts (factors, combine_check, quantity, list_rules, solve) also use the format-defined series key, and the open finding 'meaningsearch' cites combined_kinds. W7 reruns them on the hand key; any change goes to you before findings.json is touched.

### 09:59Z  W7: the series key also affects older tools (decision for you)
The format-defined series key was used by five older calibration scripts too. Rerun on the hand key:
- **G5 holds** (Linear A leave-one-anchor-out 0.78 → 0.80).
- **Person-side rates shrink:** 'a word followed by 1 is a person' in Linear B falls from 51% to 29%.
- The Linear A lexicon has 310 persons at 0.8+ instead of 381, and 114 places instead of 85.
- The list-rule calibration bins change shape.

Your evidence store, combined_kinds and the open finding 'meaningsearch' may need recomputing. I've changed nothing on the site; the hand-key outputs sit beside the originals as *_handkey.json. W8 reruns the rest of tonight's series-key scripts.

### 10:10Z  W8-W10: what the key change does to the lexicon (for you)
- The crib conclusions survive the hand key (W8).
- In the co/factors.py lexicon, 108 of 916 words change kind at 0.8+ (W9): 77 stop being confident persons, and 29 become confident places.
- All 29 new 'places' are words from offering objects (W10). On the hand key, the place class soaks up religious words that stay at one site.
- So neither key gives a clean lexicon: the wide key over-calls persons, the hand key over-calls places.
- W11 tries treating offering-object words as their own kind. That's for you to decide on; the site isn't touched.

### 10:11Z  W11: the lexicon's 'places' are offering-object words (important, for you)
Leave out the inscriptions on offering objects and no Linear A word reaches 'place at 0.8+', on either key. In the published lexicon all 86 confident places come from offering objects (formula variants such as A-NA-TI-*301-WA-JA, and other site-bound religious words). The 'support' and 'site' factors turn 'only on stone vessels at one site' into 'place'. So the evidence store's place kind looks like an offering class. W12 lists where the site uses it; changing anything is your decision.

### 10:17Z  W12-W13: how far the 'offering = place' artifact reaches
- The factors lexicon feeds the site's Lexicon tab, its knowledge graph and the evidence store (W12).
- In the evidence store, 79 weak 'place' votes come from it, all on offering-object words. None of the 10 confident places (PA-I-TO, SU-KI-RI-TA, TU-RU-SA, the Dikte forms ...) depends on it (W13).
- One conflict to look at: KU-PA-RI is a confident place in the store and a crib person in tonight's model. W14 lists its sources.

### 10:23Z  W14-W15: what 'crib person' means (please read)
- **KU-PA-RI** appears once, on PE 1 at Petras, before 50 men and GRA+PA. The evidence store and the knowledge seed call it a place. The crib match (to Linear B ku-pa-ro) only makes it a person by default.
- **The 27 'crib persons':** only 3 have a Linear B partner known to be a person (KA-SA-RU, DI-DE-RU, A-KA-TA). The other 24 are persons by default, because their Linear B partner has no class.
- Two partners, ma-te-re and i-ja-te, are common Linear B words that may be terms rather than names. You'll know better than I can from the data.
- So tonight's and earlier word-type results on Linear A rest on 3 attested and 24 assumed persons.

### 11:28Z  S8: a confidence warning about the lexicon (for you)
In the lexicon, words used only once reach 0.8+ more often (56–59%) than words on 4–9 documents (14–17%). Confidence falls as evidence grows. So most '0.8+' calls behind the site's lexicon counts rest on a single occurrence. G5 had already said to use the leave-one-out hit rate instead of the probability. S9b will measure that rate separately for one-use and multi-use words on Linear B.

### 11:41Z  S11-S12: the lexicon model, corrected (important, for you)
- 95% of the cleaned lexicon's confident calls are 'person', and almost all of them are words used once (S11).
- The 16 confident 'transaction' calls are all two-sign words: the word-length artifact again (co/factors.py has a length factor).
- Without length, every confident call is 'person', and the model's own check (G5) beats always guessing the commonest kind by only 2 points (0.689 vs 0.667).
- So the co/factors.py lexicon tells us little about individual Linear A words beyond 'probably a name'. The evidence store's 332 'usage (Linear A-shrunk)' rows and the site's Lexicon tab rest on it.
- I've changed nothing on the site. S13 checks the store's other kinds of evidence the same way.

### 11:47Z  A file I broke and fixed
At 06:53 my S1 script was saved under the name of an existing pipeline file (co/unit_lists.py and data/unit_lists.json, the 'unit list' factor of the evidence store). Both are restored exactly from git, and my script now lives as co/unit_lists_s1.py. The site wasn't rebuilt in between, so nothing downstream used the wrong file. The other existing scripts I changed tonight only gained optional switches.

### 11:59Z  The evidence store, rebuilt on the corrected basis (owner's request at 06:55 local)
- Each factor of data/evidence.json now reads a calibration made with the hand key only, and the usage factor's model no longer uses word length. Old store: data/evidence_prev.json; `LEGACY=1` rebuilds it exactly.
- Most calibrations moved only a little (list rates by at most 0.12, people count 0.81 -> 0.80, usage bins unchanged); the unit-list rate fell most (0.75 -> 0.63).
- I left out the co/factors.py 'usage (Linear A-shrunk)' rows. Kept in, they would have made about 250 more words 'persons at 80%+' on nothing but the base rate.
- Net: 381 words have evidence (was 655); 140 have a kind at 80%+ (was 160), of which persons 90 (was 111). 21 words drop from 'person' to the coarse 'name'; 6 two-sign 'transaction' words lose their label.
- The paper checks all pass (38/38). Site, paper and findings are unchanged until the owner decides.

### 12:14Z  Site rebuilt; commodities vs livestock (owner 07:10 local)
- The site's dictionary, annotations, Lexicon and knowledge pages are rebuilt from the corrected evidence store (commit a9c2c79). In the Lexicon, 274 words lost their only evidence (orange -> red) and 21 went from light green to yellow.
- Livestock is rare in Linear A: 26 documents carry an animal sign. Too few to train a livestock genre or word classifier.
- Y1: whether a sign is counted or measured can be read from fractions. On Linear B, the rule gets 94% (Knossos) and 88% (Pylos) of the known sign families right. On Linear A, all commodities come out measured and goats and people come out counted, but sheep and cattle each have one stray fraction, so the check fails narrowly. Y2-Y5 are queued (sealed animal transactions, where livestock is recorded, power, and whether *23M at Haghia Triada is an animal).

### 12:44Z  Day goal set; Z5 context profiles
- Owner's goal for the day: brute-force methods that line up several kinds of information, with hypotheses from the literature too. Only words found in two or more documents count (154 types; 98 of them unknown). Linear B checks are now evidence, not gates; the minimum is recovering Linear A's own known words.
- Z5 searched all 4,095 combinations of 12 context features. On Linear A it recovers the known recurring words well above chance (80% vs 61% commonest, p 0.0009; with independent evidence only 72% vs 31%, p 0.0007). On Linear B it helps only a little.
- For the 98 unknown recurring words, the calls are only partly stable (56 agree between two reference sets). The 'religious' calls mostly mean 'written on an offering object', and the 'person' calls lean on assumed crib persons. Z6 and Z7 test this next.

### 12:53Z  Z6 and Z7: the context method survives both cautions; the word calls only partly
- Without the 'written on a tablet or not' feature, and without the 27 assumed-person crib anchors, the method still recovers Linear A's known words well above chance (p 0.002 or better in all four runs).
- Of the 98 unknown recurring words, 36 get the same class in all six runs. For example, KA-PA, KU-NI-SU and DA-ME behave like transaction words such as KU-RO, while the evidence store calls them names. Z9 tests this with the arithmetic, and Z10 checks a literature reading of KU-NI-SU.

### 13:14Z  The crossword (owner 07:57 local), first version
- Built as asked: each recurring word gets one of the 50 most frequent Linear B words, or PERSON NAME, PLACE NAME or UNKNOWN. A meaning must fit all of the word's tablets ('across'), and neighbours on a tablet must fit each other ('down'), scored by how often their meanings share Linear B tablets. Each specific Linear B word can be used once.
- On Linear B, solving Pylos from Knossos works modestly: 8 of 60 hidden shared words found exactly (1 by chance), and persons and places classed right 59% of the time (26% by chance). The 'down' constraints matter: without them, no names are classed right.
- On Linear A it fails: KU-RO comes out as 'girls' (ko-wa) instead of 'total' (to-so), and almost every known name comes out UNKNOWN. With weights taken from Linear B, the UNKNOWN fallback is too cheap. Next (Z13): tune on half of Linear A's own known words and test on the other half.

### 13:25Z  Why the crossword failed on Linear A, and what replaces the profiles
- Linear B writes 'to-so pe-mo GRA 10' (the total word opens a phrase), while Linear A writes 'KU-RO 97'. Three ways of describing a word's context (by next token, by entry, by phrase) all leave Linear B's 'total' far from KU-RO, so statistical profiles copied from Linear B can't fill the Linear A crossword.
- Arithmetic is the same in both scripts. The next version (Z16) gives words functional labels (total, deficit, person, place, measured good, counted item, heading) and tests each label directly on every tablet, starting with the totals search (Z11).

### 13:33Z  How much can be settled word by word: almost nothing; tablet types help
- Z17: of the 98 recurring unknown words, 36 never stand before a number, and 25 do once. No arithmetic or list test can settle them one at a time; only SA-RA₂ has enough uses.
- Z18 uses Schoep's (2002) formal tablet types as a layer: recurring words stay within one type more than chance (p 0.002), as Linear B words stay within a tablet series. 17 unknown words occur in only one type; six share type III with the crib persons DI-DE-RU, PA-RA-NE and TA-NA-TI.

### 13:41Z  Tablet types, a fixed group of recipients, and a data slip of mine
- Schoep's types differ in what kind of known words they carry (p 0.007): type III, IV and Vb are mostly person lists, and II and Va mostly transaction words. What marks type III in our data is that the goods are hardly named (0.35 commodity signs per word vs 2.0).
- KU-NI-SU, read in the literature as a grain word ('emmer'), stands on four grain tablets (HT86a/b, HT95a/b) among the same five fellow entries each time, one of them the crib person DI-DE-RU. Its grain tie is shared by all of them, so the data fit a fixed group of grain recipients as well as a grain word. Z22 will test such recurring groups systematically.
- My slip: three of today's scripts used the uncorrected object type, which calls the Zakros tablets stone vessels. Patched; Z5-Z7 will be rerun.

### 14:01Z  Guessing whole tablets (owner 08:57 local): first cross-reference of the literature's readings
- Each tablet is parsed into headings, entries (word + number), lists and totals, using Linear A's own layout and no Linear B usage. A reading gives every word one role, and the same role on every tablet, under four written rules (lists are homogeneous; goods don't take the people sign; a total is at least as large as the entries of its section; heading words aren't entries).
- Eight readings from the literature clash with the tablets. The 'grain kinds' DA-ME and QE-RA₂-U and 'emmer' KU-NI-SU stand in one list with the crib names SA-RU and DI-DE-RU, so either those readings or those names have to give. KA-PA 'all, total' stands in a heading slot and after a larger entry. Four 'heading words' stand as ordinary entries elsewhere.
- Most other words fit almost any role, so the next step (Z27) is the joint tree search over all 101 tablets with two or more recurring words, checked by hiding the known words.

### 14:07Z  The joint reading: what the layout alone can and cannot say
- Hiding the known words and asking the search to rebuild them: only KU-RO comes back reliably (Z27 fails, p 0.18). Layout shows where totals and headings are, but not whether an entry is a person, a group or a place.
- Leaving one known word out at a time, with the others given (a crossword with letters filled in): 5 of 14 come back, mostly crib persons, propagated through lists of names (p 0.03; narrow).
- The first full fill has an artifact (ordinary entries labelled 'total' to dodge the same-role-in-a-list rule), so its readings aren't usable. The rules get tightened (Z31) and rechecked before any tablet is rendered.

### 14:18Z  Words belong to one commodity's accounts
- Recurring words, names included, come back in accounts of the same commodity more than chance would allow (3.0 commodity kinds per word vs 3.85; p 0.0002, with the two sides of each tablet merged).
- So the 'emmer' reading of KU-NI-SU can't be settled this way: the crib name DI-DE-RU is just as grain-only. But it gives every word a domain that any guessed meaning must fit.
- Next: readable guessed readings of the 101 tablets (Z34), and whether the binding is really about scribes rather than commodities (Z35).

### 14:21Z  Guessed readings written; the commodity binding is not just scribes
- notes/readings-2026-12-10.md has the 101 tablets with two or more recurring words as sentences. They mark what is fixed (totals, crib names, places, formula words), what is still open, and where the literature's readings fit or clash. Corrections and guesses from the owner can be fed back in as given letters (Z37).
- Words stay with one commodity even within a single scribe's tablets (p 0.0013), so the binding is not only a matter of who wrote them.

### 14:30Z  Fraction values by brute force (owner: 'do it now')
- Every combination of values for the six commonest fraction signs (3 million sets) was scored by how many KU-RO sections add up. Only 21 sections can be checked, and only one, HT104, depends on a fraction at all: two halves make one, which fixes 'half'. Our transcription's values tie with 10% of all combinations, and no combination does better.
- No choice of fraction values rescues the near misses (HT9a, HT13), so those miss for another reason (damage, a section boundary, or a slip). The totals are too few to test the literature's fraction values.

### 14:32Z  Words used once are often forms of recurring words
- Few once-only words are two recurring words written together (3 of 231, two of them from the offering formula).
- But 63 of 538 are a recurring word with one sign added, more than twice what random strings give (p 0.001), mostly a final -JA or an initial SI-, KA- or A-. That brings many 'ignored' words back into play as variants of recurring words, i.e. more crossings for the crossword (Z42 tests whether variants share their stem's commodity and tablet type).

### 14:50Z  Semitic dictionaries as crossword letters: at chance
- Each target word's consonants were matched against Kaphtor's open Semitic lexica, and a candidate meaning was kept only if its role fits all the word's tablets and its commodity. Real words keep about as many candidates as the same words with their signs shuffled (8.95 vs 8.94 per word; for words with 3+ consonants, 1.04 vs 1.19). KU-RO does keep 'all, total' (Hebrew kol, Akkadian kalû), as it must.
- Some single matches are tempting (MI-NU-TE ~ 'portion, measure'; SA-MI-DA-E ~ 'fine flour'), but chance yields as many. The Hurrian list is too small to serve as a rival.

### 14:58Z  Can trade explain MI-NU-TE and SA-MI-DA-E? (owner 09:55 local)
- SA-MI-DA-E 'fine flour' fails on its own tablets, once a bug of mine is fixed: it stands only on two Zakros wine tablets. MI-NU-TE 'portion, measure' still fits: it stands in the same grain lists every time.
- The statistics don't help a loan argument. Trade vocabulary comes up as often for shuffled spellings as for real ones (Z50), and words on single-commodity tablets match a Semitic word for that very commodity at chance level (Z52). The method can see real loans, though: on Linear B it finds the accepted Semitic loan for cumin, which chance would not give (Z51).
- A trade argument has to stand on evidence the sound match doesn't use: that the goods travelled between Crete and the Near East (texts and imports), that the gloss fits every tablet and its commodity, and that several loans share the same sound adaptations. Z53 sets these up; Z54 looks at the grain-variant signs beside KU-NI-SU and DA-ME.

### 15:14Z  Semitic against a fair rival: no difference
- With 701 glossed Anatolian entries (Luwian, Hittite and the other Anatolian languages) run through the same crossword checks, Linear A words keep slightly more candidates than shuffled spellings do, just as with Semitic (x1.11 vs x1.08 over chance). So the small excess reflects the shape of Linear A words, not a particular language.
- The Greek words thought to have reached Greek from Semitic via Pre-Greek don't turn up in Linear A more than chance would allow (1 of 14).

## Z57 scribe crossings in the fill
SCRIBE=1 leave-one-out: 6 of 14 strict knowns recovered (DI-DE-RU, KU-RO, PA-JA-RE, PA-RA-NE, QA-QA-RU, TA-NA-TI); shuffled-token null 1.96 mean, 95th 4, p 0.0099 (100 runs). One word better than Z29 (5 of 14).
