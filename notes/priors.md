# Priors from the literature

What the field already holds or proposes about Linear A, in our words, with sources and where this project tests it.
Built by `analysis/make_priors.py` (data in `data/priors.json`). Claims marked *rediscovered* are ones our own tests
reached again; from now on they are priors to start from, and a result is new only if it goes beyond them.
Texts of the sources stay outside the repository (linear-a-papers).
First pass (9 Dec 2026): Davis 2026 Appendix A, Salgarella 2024/2025, the 391 strongest hypothesis sentences in 173
library texts, data/hypotheses.json, and a second pass over 19 further Linear A papers; to be extended as the rest of the library is read.

## Accepted: take as given

| id | topic | claim | sources | our tests | note |
|---|---|---|---|---|---|
| notgreek | language | The language of Linear A is not Greek. | Ventris and Chadwick 1956/1973; Davis 2026, hyps 28-29, 33, 46 | grammarrobust, endingspread, values (*rediscovered*) |  |
| lbvalues | phonology | Signs shared with Linear B have roughly the same sound values in Linear A. | Ventris and Chadwick 1973; Salgarella 2024 | values (*rediscovered*) | Steele and Meissner 2017 warn against projecting values back wholesale |
| liquids | phonology | The r-series covered both l and r. | Davis 2026, hyp 14 |  | Not testable from the texts alone. |
| formula | religion | The libation formula is a fixed liturgy with variant spellings by site. | Duhoux 1992; Davis 2013, 2014; Thomas 2020 | formula (*rediscovered*) |  |
| kuro | administration | KU-RO means total, PO-TO-KU-RO grand total, KI-RO deficit or owed; U-MI-NA-SI perhaps owed; A-DU assessment. | Bennett; Schoep 2002; Salgarella 2024 | accounts, kiro, totalentries (*rediscovered*) |  |
| hands-uncertain | administration | Identifying scribes' and nodule makers' hands on HT roundels is uncertain. | Montecchi 2019 | personslabeller, desktest, siglahands | Why our hand-free tests exist; siglahands finds the published HT hands supported by the drawings on average |
| khania-archive | archaeology | Khania kept a Linear A archive with tablets, roundels and nodules in LM IB. | Hallager 1973; Hallager and Vlasakis 1986; Hallager and Andreadaki-Vlazaki 2018 | officetest |  |
| placenames | places | Linear A writes place names that survive in Linear B and Greek (Phaistos, Tylissos, Sybrita, Ida, Setoija, Dikte). | Salgarella 2024; many | placenamesgeo, lyktos |  |
| no-family | language | No language or family can yet be identified behind Linear A. | Davis 2026, Epilogue; Salgarella 2024; Duhoux 1998 | candidatelanguage, langnull9 |  |
| maru-wool | language | The monogram MA+RU is the Minoan word for wool; Linear B kept it as the wool sign and Greek borrowed the word (mallos). | Salgarella 2024; Neumann | corpuscorr | Not testable from the texts alone. |

## Supported: argued with evidence, not settled

| id | topic | claim | sources | our tests | note |
|---|---|---|---|---|---|
| onelanguage | language | One language (a koine at least for accounts and cult) is written across Crete, with regional spelling. | Davis 2026, hyp 31 and ch. 2; Salgarella 2024 | onelanguage, wordspread (*rediscovered*) |  |
| isolate | language | Minoan has no known relatives; it was probably native to Crete, developed there over millennia and absorbed loans. | Chadwick 1975; Duhoux 1998; Davis 2026, ch. 2; Salgarella 2024 | candidatelanguage, langnull9 |  |
| agglutinative | language | Minoan was agglutinative, with many prefixes as well as suffixes. | Duhoux 1978; Davis 2014; Davis 2026, ch. 2 and hyp 23 | affixinventory, affixes9, morph, grammarrobust (*rediscovered*) |  |
| notIEnotAA | language | Because it prefixes and suffixes agglutinatively, Minoan is unlikely to be Indo-European or Afroasiatic; an Afroasiatic language would show stem-internal vowel change in verbs, an Indo-European one many declensions and mostly suffixes. | Davis 2026, ch. 2, implications 7-8 | candidatelanguage | Our root-and-pattern test of the Afroasiatic diagnostic failed its known-answer check (root_pattern.py) Not testable from the texts alone. |
| eteocretan | language | Eteocretan (Praisos, Dreros, 7th-3rd c. BCE) continues Minoan. | Duhoux 1982; Brown 1976; Guarducci IC III; Finkelberg 2002 |  | Corpus of a few dozen words: too small for our word-shape method Not testable from the texts alone. |
| pregreek | language | Many pre-Greek words in Greek (weaving, plants, place names) come from Minoan. | Furnee 1972; Renfrew 1998; Beekes 2008, 2010 | knossosnames, greekadaptation |  |
| greeknames-o | language | Linear B adapts Minoan personal names by adding Greek -o; Linear A -u and -e may answer Greek -os. | Salgarella 2025 talk; Pierini 2025; Lejeune; Steele and Meissner 2017 | greekadaptation, nameendings, namecribs (*rediscovered*) | Our namecribs adds the -a and ethnic -jo adaptations, a names-only test and the Knossos-only contrast with Pylos |
| cm-different | language | Cypro-Minoan writes a different language from Linear A; Eteocypriot is the language of Cypro-Minoan. | Davis 2026, hyps 49-50 |  |  |
| ch-same | language | Cretan Hieroglyphic writes the same language as Linear A. | Davis 2026, hyp 39 | chdiscstructure, chdavis (*rediscovered*) |  |
| vowels3 | phonology | Minoan had three basic vowels a, i, u; e and o are secondary, mostly in final and penultimate syllables near suffixes; Linear A had no full o-series. | Davis 2026, hyp 19; Salgarella 2020; Nagy 1963 | vowelposition (*rediscovered*) |  |
| novoicing | phonology | Voiced and aspirated stops were not phonemic; the stop series are voicing-indifferent. | Davis 2026, hyps 1-4 |  | Not testable from the texts alone. |
| d-fricative | phonology | Linear A d was a dental fricative, hence Greek d/l renderings. | Davis 2026, hyps 5-7 | alternations |  |
| z-affricate | phonology | Linear A z was an affricate near ch; Mycenaeans wrote it with z or k. | Davis 2026, hyps 9-13 |  | Not testable from the texts alone. |
| u-reduction | phonology | u was reduced before labials (Linear B a). | Davis 2026, hyp 20 |  |  |
| affix-list | morphology | Initial a-, i- and final -re, -ro, -te, -ti mark affixes; coronals n, r, s, t and e, o matter in suffixes. | Davis 2026, hyps 22-23; Duhoux 1978 | affixes9, affixinventory, vowelposition (*rediscovered*) |  |
| te-ti | morphology | -te marks a genitive/ablative or toponymic adjective; -ti means 'from, of' (TU-RI-SI-TI from Tylissos). | Davis 2026, hyp 24; Salgarella 2024; Facchetti 1999 (locative -ti) | affixes9 (*rediscovered*) |  |
| ja-prefix | morphology | JA- marks an object or locative case in the offering formula. | Salgarella 2024; Davis 2013 | affixes9, votiveinitials (*rediscovered*) |  |
| vso | syntax | Minoan word order was verb-subject-object, from the libation formula. | Davis 2013, 2026 hyp 25 | formulaslots | Our formula test cannot decide |
| fractions | numbers | Fraction signs: J = 1/2, E = 1/4 (Bennett system) perform best; K perhaps 1/16; W only at Khania. | Bennett 1950; Schrijver 2014; Corazza, Ferrara and Montecchi 2020 | ht123, scribefractions |  |
| mixedgoods | administration | Linear A tablets mix several commodities, unlike the specialised Linear B tablets; so they were likely written away from the storerooms. | Palaima 1987; Schoep 2002; Montecchi 2018 | specialisation, desktest (*rediscovered*) | Our matched test quantifies it |
| roundels | administration | Roundels are receipts; the seal names a person, perhaps of high rank, and the way it is impressed may be personal. | Hallager 1996, CMS Beiheft | roundels |  |
| ht-series | administration | The 147 HT tablets fall into Linear B-style series by commodity class. | Montecchi 2011 | siteeconomy |  |
| ht-centre | archaeology | Haghia Triada was an administrative centre, not a summer villa. | Tomas 2001 |  | Not testable from the texts alone. |
| lb-from-tablets | script | Linear B was developed from Linear A as written on tablets, at Knossos. | Salgarella 2020; Tomas |  |  |
| site-signs | script | A shared core of simple signs plus site-specific subsets; complex signs are mostly local. | Salgarella 2020, 2024 | signsites (*rediscovered*) |  |
| dikte | places | A-DI-KI-TE names Dikte ('Diktaian master'). | Owens 1993; Valerio 2008; Davis 2026, ch. 4 | dikte |  |
| *34-minoan | script | Linear B sign *34 is a Linear A leftover whose use shrinks over time at Knossos. | Pierini 2025 | sign34, knossostime |  |
| i-to-a-from | morphology | Prefix I- means 'to'; prefix A- and suffix -TU mean 'from'. | Duhoux 1997; Valerio 2007; Younger 2015 | morph, affixes9 | Our tests show the affixes are real, not their meanings |
| roundel-rim-seals | administration | Seals on roundel rims belong to the people responsible for delivering (and perhaps returning) the goods; the Gournia and Pyrgos roundels may both be LM IA. | Hallager 1996; Younger 2015 | roundels, sealcontrol |  |
| occupations | administration | Complex signs on HT personnel lists mark occupations and age groups: *304+PA textile workers (fullers?), the 'table' *318 a female occupation (cooks?), the 'double bow' *305 an age group. | Uchitel 2007, 2017 | quantities |  |
| second-formula | religion | Petsophas has a second libation formula, and the 'branch' sign of the Hieroglyphic formula may mean 'holy'. | Davaras 1972; Grumach 1968 | formula, lorenames |  |
| open-syllables | language | The syllabary suggests a language of open syllables without complex clusters, with qu = kw. | Chadwick 1959 |  | Not testable from the texts alone. |
| seal-offices | administration | Seals stood for offices with fixed procedures rather than for individuals. | Pope 1960; Hallager 1996 | sealmarks, sealpractice, sealcontrol |  |
| grain-recipients | administration | Words listed with grain on HT tablets are recipients, not kinds of grain. | Best 1972 | recipients (*rediscovered*) |  |
| packard-positional | morphology | Where each sign falls in words (initial, medial, final), compared with its expected share, reveals affixes; Packard (1974) did this for Linear A and Davis (2026, ch. 4) repeated it with a sign-by-sign Linear B control. | Packard 1974; Pope and Raison 1978; Davis 2026, ch. 4 (now read in full) | signpos, affixinventory, vowelposition, grammarrobust (*rediscovered*) | Our matched positional tests are a further refinement of this method, not a new one |
| syllabotactic | method | Comparing which signs follow which inside words, with known-answer controls (Linear B against the Cypriot syllabary), tests whether two scripts write the same language without any sound values. | Davis 2026, Part II | onelanguage, chdiscstructure, candidatelanguage (*rediscovered*) | Our same-language and candidate-language tests belong to this family; ours add respelled natural languages; Davis already sizes his controls to the target (ch. 6) |
| sara2 | administration | SA-RA2 is a transaction term for outgoing goods (it never shares a tablet with TE, read as incoming), or the place goods go to; Davis suggests the name of the palace (Phaistos). | Schoep 1994-95, 2002; Davis 2026, ch. 11; Salgarella 2024 | sara, sarate | Our sara finding (two fixed bundles of goods) adds to this rather than repeating it |
| te-incoming | administration | TE marks incoming goods. | Schoep 2002 | sarate |  |
| la-lb-lookalikes | language | Several Linear A words resemble Linear B words and names (A-KA-RU / a-ka-re-u, DI-DE-RU / di-de-ro). | Younger, Linear A texts (2024 PDFs) | knossosnames, greekadaptation |  |
| kairo-balance | administration | KA-I-RO (and perhaps KI-RA) mean 'balance'; KU-RA and DA-I may be further words for 'total'. | Schoep 2002; Younger, Linear A Lexicon; Salgarella 2024 |  | Each is attested once or twice: too rare for our arithmetic tests |
| adu-prefix | morphology | A-DU ('assessment') also occurs as a prefix (A-DU-RE-ZA, A-DU-KU-MI-NA). | Salgarella 2024; Davis 2026 | affixes9, morph |  |
| heading-terms | administration | One-off words that open both sides of a tablet (A-SI-JA-KA on HT 28) act as headings or transaction terms by position. | Salgarella 2024 | roles2, roles3, docframe |  |
| ch-transaction | administration | Cretan Hieroglyphic already had terms for 'total paid' and 'total owed', the forerunners of Linear A KU-RO and KI-RO; KI-RO means 'owed' (HT 30, 118, 123) and on HT 1 perhaps 'balance'. | Younger (Cretan Hieroglyphic transaction terms) | kiro | No Cretan Hieroglyphic corpus in our data Not testable from the texts alone. |
| roundel-procedure | administration | A roundel was shaped first, then each transaction certified by an impression; the scribe held it while (probably two) seal owners impressed it, so writer and sealers were different people. | Rehak and Younger 1998 (Pyrgos roundel); Hallager 1996 | scribeseal, roundels | Our scribeseal result (seals carry several hands) fits writers and sealers being different people. Outside HT, Hallager (1996 CMS chapter) shows Khania roundels of one seal (13) written by at least three hands, and one scribe working with seals 13 and 24; our Khania test measures it (kappa 0.44 over 34 objects, four seals with several hands) |
| intersite-sealing | administration | Sealed containers and documents moved between Neopalatial sites (two-hole hanging nodules, ring impressions such as the Sklavokambos bull-leaping rings); Pyrgos had its own bureaucracy. | Rehak and Younger 1998 (overview); Weingarten | rings, sealcontrol |  |
| thebes-sealer-writes | administration | At Thebes (Odos Oidipodos) the person who impressed the seal normally also inscribed the nodule, judging from handling traces; in about ten cases two or three people were involved. | Piteros, Olivier and Melena 1990 | scribeseal, sealcontrol | The Mycenaean contrast to our Haghia Triada result |
| sealing-without-seals | administration | At LM I Khania households sealed objects with clay mostly without seal impressions; seals in LM I may authenticate rather than secure, and sealing practice changed from object sealing (MM IIB Phaistos) to documents. | Hallager 1987/2001 (Sealing without seals) | sealpractice |  |
| tablets-autonomous | administration | Linear A tablets formed a largely self-contained record kept apart from the sealed documents; at the end of a cycle their contents were probably copied onto perishable documents with single-hole hanging nodules; roundels and flat-based nodules (mostly ring impressions, travelling clay) recorded other, perhaps wider-scale or higher-status matters. | Schoep 2001 (Ktema 26); Schoep 2002; Hallager 1996 | sealcontrol, roundels, rings |  |
| malia-roundels | administration | Five MM III roundels from Malia show unusual inscriptions and sealing procedures, implying an administration still experimenting before LM I. | Weingarten and Hallager 1993 (BCH 117) |  |  |
| ht86-ht95 | administration | HT 86 and HT 95 record the same group of entries in a different arrangement. | Word 15 (1959), on Furumark; Montecchi 2010 (Kadmos 49) | parallels | Ours: eight such pairs of accounts against 2.2 expected; amounts not clearly related. Sources known from search summaries only. |

## Contested

| id | topic | claim | sources | our tests | note |
|---|---|---|---|---|---|
| semitic | language | Linear A writes a Semitic language (West Semitic dialect; KU-NI-SU emmer, etc.). | Gordon 1957, 1966, 1969; Best 1972, 2001; Woudhuizen and Best 1989 | candidatelanguage, loanwords | Hooker 1975 and Davis 2026 criticise it; our word-shape screen puts respelled Hebrew nearest but cannot single out a relative |
| luwian | language | Minoan is Luwian or another Anatolian Indo-European language. | Palmer 1958; Brown 1992/93; Finkelberg | langnull9, candidatelanguage |  |
| etruscan | language | Minoan is related to Etruscan (Tyrsenian). | Facchetti 2001, 2017 review | candidatelanguage |  |
| hurrian | language | Minoan is related to Hurro-Urartian. | Monti 2002 |  | No running Hurrian corpus in hand |
| indoeuropean | language | Minoan is an archaic Indo-European language. | Witczak 2000; Witczak and Zawiasa 2002-3 | candidatelanguage |  |
| othermatches | language | Look-alike matching with Uralic, Proto-Celtic, Luwian and other lexicons gives candidate glosses. | Revesz 2017; Nepal and Perono Cacciafoco 2024 | langnull9, vocabbench |  |
| disc-same | language | The Phaistos Disc writes the language of Linear A. | Davis 2026, hyp 35 | discdavis, discreadings |  |
| scribe-seals | administration | At Haghia Triada the scribes themselves sealed the roundels; inventories were also kept on perishable material. | Pope 1960 | sealcontrol, personslabeller, scribeseal | Our scribeseal test: seals at HT are written on by several hands, unlike Thebes |
| metrology | numbers | Minoan weights and dry and liquid measures can be reconstructed from fractions; at HT a quarter unit of wool was one fleece. | Was 1971-1974 | rations, scribefractions | Superseded in part by Schrijver 2014 and Corazza et al. 2020 |
| ht31-semitic | language | The vessel names on HT 31 have Semitic etymologies. | Gordon 1976 | loanwords |  |
| kunisu | language | KU-NI-SU is a Semitic loanword for emmer wheat. | Gordon 1966; Best 1972 | loanwords | Ours: KU-NI-SU sits with grain; the other proposed loans are too rare to test |
| fixed-order-toponyms | administration | Minoan place names can be recognised by their fixed order in lists (Facchetti); a fixed order of places is a Pylos habit that Crete did not share (Uchitel). | Facchetti (toponym criterion); Uchitel 2016 (Minos 39) | rosterorder | Ours: Linear A account words keep no order; in Linear B places keep order no more than other words. Sources known from search summaries only. |

## Open questions

| id | topic | claim | sources | our tests | note |
|---|---|---|---|---|---|
| hattic | language | The only regional language of the same type (agglutinative, prefixing and suffixing) is Hattic of central Anatolia; Hurrian is agglutinative but only suffixing. | Davis 2026, ch. 2; Salgarella and Petrakis eds. 2026 (a contribution likens the prefixes to Hattic) |  | No Hattic corpus usable by our method Not testable from the texts alone. |
| clusters | spelling | Linear A spells consonant clusters by a hierarchy of orthographic strength, differently in central and eastern Crete. | Davis 2026, hyp 26 | spellingconvention | Davis calls it very tentative |
| du-su | spelling | Linear A du became Cypriot su by acrophony. | Valerio 2009 |  | Not testable from the texts alone. |
| a-feminine | morphology | Words ending in -A on HT lists may be women's names (-A feminine). | Godart 1984; Schoep 2002; Younger | nameendings |  |
| gra-land | administration | GRA with fractions may measure land, as in Linear B. | Schoep 2002 |  |  |
| feast | administration | HT 114/121 may record contributions to a communal feast. | Salgarella 2024 summarising earlier work |  |  |
| nodules-perishable | administration | Hanging nodules hung from documents on perishable material, or from containers and goods. | Montecchi 2018 | sealpractice | Not testable from the texts alone. |
| one-script | script | Linear A and Linear B are essentially one script adapted for another language. | Salgarella 2020 | signsites |  |
| radix | script | A composite logogram in Linear A and B stands for 'root' (spice), distinct from wool. | Ferrara, Salgarella and Bellinato 2025 |  |  |
| wine-variants | script | Variants of the wine sign carry different meanings by graphic alteration. | Salgarella 2020 (Ktema) |  |  |
| keftiu | places | The Egyptian 'Keftiu' spell and name lists record Minoan. | Vercoutter 1956 | keftiu, keftiunames | Not testable from the texts alone. |
| ships | administration | Some HT tablets (HT 11, 26, 140) record shipments of vessels; *86 may be a ship. | Uchitel 2017 |  |  |
| potnia | religion | A Minoan 'mistress' (Potnia) figure can be traced in Linear A sources behind the Linear B title. | Tomas 2014 | lorenames |  |
| vso-prepositions | syntax | If Minoan was VSO, some prefixes should be prepositional and genitives should follow their nouns. | Davis 2026, ch. 5 (universals 16-17) | morph | Fits the proposed meanings of I- 'to' and A- 'from' |
| vowel-harmony | morphology | Suffix vowels follow the stem by vowel harmony (U-TA-I-SE beside U-TA-I-SI). | Younger 2015 | vowelagree | Our vowelagree test finds no general vowel agreement between neighbouring Linear A syllables, against a broad harmony |
| wool-units | numbers | Cretan Hieroglyphic records wool in units of a double mina, and Linear A MA+RU derives from a Hieroglyphic sign. | Younger (Cretan Hieroglyphic wool units) |  | Not testable from the texts alone. |
| neopalatial-politics | archaeology | Two rival models of Neopalatial political organisation (Knossos-centred state against several polities), with change in LM IA after the Thera eruption. | Rehak and Younger 1998 (overview) | answerability, sitechannels, distancedecay | Our answerability result: polities and territory need more text than exists Not testable from the texts alone. |
| la-lb-religion | administration | Linear A and Linear B administrations handled religious matters differently. | Tomas 2010 | votiveinitials, lorenames |  |
| birth-of-administration | administration | Administration and writing on Crete arose together, with Cretan Hieroglyphic and Linear A as successive solutions. | Perna 2016 (KE-RA-ME-JA) |  | Not testable from the texts alone. |

## Unreviewed preprints (2025-26 wave, many AI-assisted): overlap to check, not known facts

| id | topic | claim | sources | our tests | note |
|---|---|---|---|---|---|
| goi-simulator | method | Linear B cut to Linear A's size as a test bed: about 130 languages tested against Linear A with positive controls and Markov-generated fake word lists; no language matches beyond chance, the test only finds near-identical languages, lists of commodities and livestock carry little signal, and a small bilingual matters more than more tablets. | Goi 2026 (preprint, 6 Dec 2026, Zenodo) | answerability, candidatelanguage, langnull9, power | Unreviewed, likely AI-assisted preprint (owner: weak); same design idea as our matched Linear B controls, so check overlap but do not treat as established |
| gorila-pipeline | method | Corpus records used in Linear A studies are not tied to GORILA's printed pages; errors propagate unless records are checked against the edition. | Walter-Evans 2026 (working paper, Zenodo) | corpuscorr, datafixes (*rediscovered*) | Our edition cross-check addresses the same problem |
| ku-family | administration | The KU- family on HT accounts splits into closing terms (KU-RO, KI-RO, PO-TO-KU-RO), process signs and names (KU-PA3-NU). | Halloub 2026 (preprint, Zenodo) | accounts, totalentries |  |

## Testable and not yet tested by us

hurrian, cm-different, u-reduction, gra-land, feast, lb-from-tablets, radix, wine-variants, ships, kairo-balance, malia-roundels
