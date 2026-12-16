"""Priors: claims about Linear A and its setting already made in the literature, in our own words, with sources, a
status and where this project has tested them. Built by hand from the library (linear-a-papers, outside the repo:
hypothesis sentences in derived/hypothesis_strong.tsv; Davis 2026, Appendix A; Salgarella 2024/2025; the Facchetti
review of language proposals) and from data/hypotheses.json. status: 'accepted' (field consensus, take as given),
'supported' (argued with evidence, not settled), 'contested', 'open' (stated as an open question), 'preprint'
(unreviewed 2025-26 preprints, many AI-assisted: overlap to check, never counted as known facts).
ours: our finding ids that test the claim; 'rediscovered' marks findings that reached a published claim again.
Writes data/priors.json. Run from the repo root."""
import json
P = []
def p(id, topic, claim, sources, status, ours=(), rediscovered=False, testable=None, note=""):
    P.append(dict(id=id, topic=topic, claim=claim, sources=list(sources), status=status, ours=list(ours),
                  rediscovered=rediscovered, testable_with_text=testable, note=note))
# --- language: identity and affiliation
p("notgreek", "language", "The language of Linear A is not Greek.", ["Ventris and Chadwick 1956/1973", "Davis 2026, hyps 28-29, 33, 46"], "accepted", ["grammarrobust", "endingspread", "values"], True, True)
p("onelanguage", "language", "One language (a koine at least for accounts and cult) is written across Crete, with regional spelling.", ["Davis 2026, hyp 31 and ch. 2", "Salgarella 2024"], "supported", ["onelanguage", "wordspread"], True, True)
p("isolate", "language", "Minoan has no known relatives; it was probably native to Crete, developed there over millennia and absorbed loans.", ["Chadwick 1975", "Duhoux 1998", "Davis 2026, ch. 2", "Salgarella 2024"], "supported", ["candidatelanguage", "langnull9"], False, True)
p("agglutinative", "language", "Minoan was agglutinative, with many prefixes as well as suffixes.", ["Duhoux 1978", "Davis 2014", "Davis 2026, ch. 2 and hyp 23"], "supported", ["affixinventory", "affixes9", "morph", "grammarrobust"], True, True)
p("notIEnotAA", "language", "Because it prefixes and suffixes agglutinatively, Minoan is unlikely to be Indo-European or Afroasiatic; an Afroasiatic language would show stem-internal vowel change in verbs, an Indo-European one many declensions and mostly suffixes.", ["Davis 2026, ch. 2, implications 7-8"], "supported", ["candidatelanguage"], False, False, "Our root-and-pattern test of the Afroasiatic diagnostic failed its known-answer check (root_pattern.py)")
p("hattic", "language", "The only regional language of the same type (agglutinative, prefixing and suffixing) is Hattic of central Anatolia; Hurrian is agglutinative but only suffixing.", ["Davis 2026, ch. 2", "Salgarella and Petrakis eds. 2026 (a contribution likens the prefixes to Hattic)"], "open", [], False, False, "No Hattic corpus usable by our method")
p("semitic", "language", "Linear A writes a Semitic language (West Semitic dialect; KU-NI-SU emmer, etc.).", ["Gordon 1957, 1966, 1969", "Best 1972, 2001", "Woudhuizen and Best 1989"], "contested", ["candidatelanguage", "loanwords"], False, True, "Hooker 1975 and Davis 2026 criticise it; our word-shape screen puts respelled Hebrew nearest but cannot single out a relative")
p("luwian", "language", "Minoan is Luwian or another Anatolian Indo-European language.", ["Palmer 1958", "Brown 1992/93", "Finkelberg"], "contested", ["langnull9", "candidatelanguage"], False, True)
p("etruscan", "language", "Minoan is related to Etruscan (Tyrsenian).", ["Facchetti 2001, 2017 review"], "contested", ["candidatelanguage"], False, True)
p("hurrian", "language", "Minoan is related to Hurro-Urartian.", ["Monti 2002"], "contested", [], False, True, "No running Hurrian corpus in hand")
p("indoeuropean", "language", "Minoan is an archaic Indo-European language.", ["Witczak 2000", "Witczak and Zawiasa 2002-3"], "contested", ["candidatelanguage"], False, True)
p("othermatches", "language", "Look-alike matching with Uralic, Proto-Celtic, Luwian and other lexicons gives candidate glosses.", ["Revesz 2017", "Nepal and Perono Cacciafoco 2024"], "contested", ["langnull9", "vocabbench"], False, True)
p("eteocretan", "language", "Eteocretan (Praisos, Dreros, 7th-3rd c. BCE) continues Minoan.", ["Duhoux 1982", "Brown 1976", "Guarducci IC III", "Finkelberg 2002"], "supported", [], False, False, "Corpus of a few dozen words: too small for our word-shape method")
p("pregreek", "language", "Many pre-Greek words in Greek (weaving, plants, place names) come from Minoan.", ["Furnee 1972", "Renfrew 1998", "Beekes 2008, 2010"], "supported", ["knossosnames", "greekadaptation"], False, True)
p("greeknames-o", "language", "Linear B adapts Minoan personal names by adding Greek -o; Linear A -u and -e may answer Greek -os.", ["Salgarella 2025 talk", "Pierini 2025", "Lejeune; Steele and Meissner 2017"], "supported", ["greekadaptation", "nameendings", "namecribs"], True, True, "Our namecribs adds the -a and ethnic -jo adaptations, a names-only test and the Knossos-only contrast with Pylos")
p("cm-different", "language", "Cypro-Minoan writes a different language from Linear A; Eteocypriot is the language of Cypro-Minoan.", ["Davis 2026, hyps 49-50"], "supported", [], False, True)
p("ch-same", "language", "Cretan Hieroglyphic writes the same language as Linear A.", ["Davis 2026, hyp 39"], "supported", ["chdiscstructure", "chdavis"], True, True)
p("disc-same", "language", "The Phaistos Disc writes the language of Linear A.", ["Davis 2026, hyp 35"], "contested", ["discdavis", "discreadings"], False, True)
# --- phonology and spelling
p("lbvalues", "phonology", "Signs shared with Linear B have roughly the same sound values in Linear A.", ["Ventris and Chadwick 1973", "Salgarella 2024"], "accepted", ["values"], True, True, "Steele and Meissner 2017 warn against projecting values back wholesale")
p("vowels3", "phonology", "Minoan had three basic vowels a, i, u; e and o are secondary, mostly in final and penultimate syllables near suffixes; Linear A had no full o-series.", ["Davis 2026, hyp 19", "Salgarella 2020", "Nagy 1963"], "supported", ["vowelposition"], True, True)
p("novoicing", "phonology", "Voiced and aspirated stops were not phonemic; the stop series are voicing-indifferent.", ["Davis 2026, hyps 1-4"], "supported", [], False, False)
p("d-fricative", "phonology", "Linear A d was a dental fricative, hence Greek d/l renderings.", ["Davis 2026, hyps 5-7"], "supported", ["alternations"], False, True)
p("z-affricate", "phonology", "Linear A z was an affricate near ch; Mycenaeans wrote it with z or k.", ["Davis 2026, hyps 9-13"], "supported", [], False, False)
p("liquids", "phonology", "The r-series covered both l and r.", ["Davis 2026, hyp 14"], "accepted", [], False, False)
p("u-reduction", "phonology", "u was reduced before labials (Linear B a).", ["Davis 2026, hyp 20"], "supported", [], False, True)
p("clusters", "spelling", "Linear A spells consonant clusters by a hierarchy of orthographic strength, differently in central and eastern Crete.", ["Davis 2026, hyp 26"], "open", ["spellingconvention"], False, True, "Davis calls it very tentative")
p("du-su", "spelling", "Linear A du became Cypriot su by acrophony.", ["Valerio 2009"], "open", [], False, False)
# --- morphology and syntax
p("affix-list", "morphology", "Initial a-, i- and final -re, -ro, -te, -ti mark affixes; coronals n, r, s, t and e, o matter in suffixes.", ["Davis 2026, hyps 22-23", "Duhoux 1978"], "supported", ["affixes9", "affixinventory", "vowelposition"], True, True)
p("te-ti", "morphology", "-te marks a genitive/ablative or toponymic adjective; -ti means 'from, of' (TU-RI-SI-TI from Tylissos).", ["Davis 2026, hyp 24", "Salgarella 2024", "Facchetti 1999 (locative -ti)"], "supported", ["affixes9"], True, True)
p("ja-prefix", "morphology", "JA- marks an object or locative case in the offering formula.", ["Salgarella 2024", "Davis 2013"], "supported", ["affixes9", "votiveinitials"], True, True)
p("vso", "syntax", "Minoan word order was verb-subject-object, from the libation formula.", ["Davis 2013, 2026 hyp 25"], "supported", ["formulaslots"], False, True, "Our formula test cannot decide")
p("formula", "religion", "The libation formula is a fixed liturgy with variant spellings by site.", ["Duhoux 1992", "Davis 2013, 2014", "Thomas 2020"], "accepted", ["formula"], True, True)
p("a-feminine", "morphology", "Words ending in -A on HT lists may be women's names (-A feminine).", ["Godart 1984", "Schoep 2002", "Younger"], "open", ["nameendings"], False, True)
# --- administration and numbers
p("kuro", "administration", "KU-RO means total, PO-TO-KU-RO grand total, KI-RO deficit or owed; U-MI-NA-SI perhaps owed; A-DU assessment.", ["Bennett", "Schoep 2002", "Salgarella 2024"], "accepted", ["accounts", "kiro", "totalentries"], True, True)
p("fractions", "numbers", "Fraction signs: J = 1/2, E = 1/4 (Bennett system) perform best; K perhaps 1/16; W only at Khania.", ["Bennett 1950", "Schrijver 2014", "Corazza, Ferrara and Montecchi 2020"], "supported", ["ht123", "scribefractions"], False, True)
p("gra-land", "administration", "GRA with fractions may measure land, as in Linear B.", ["Schoep 2002"], "open", [], False, True)
p("feast", "administration", "HT 114/121 may record contributions to a communal feast.", ["Salgarella 2024 summarising earlier work"], "open", [], False, True)
p("mixedgoods", "administration", "Linear A tablets mix several commodities, unlike the specialised Linear B tablets; so they were likely written away from the storerooms.", ["Palaima 1987", "Schoep 2002", "Montecchi 2018"], "supported", ["specialisation", "desktest"], True, True, "Our matched test quantifies it")
p("roundels", "administration", "Roundels are receipts; the seal names a person, perhaps of high rank, and the way it is impressed may be personal.", ["Hallager 1996, CMS Beiheft"], "supported", ["roundels"], False, True)
p("nodules-perishable", "administration", "Hanging nodules hung from documents on perishable material, or from containers and goods.", ["Montecchi 2018"], "open", ["sealpractice"], False, False)
p("ht-series", "administration", "The 147 HT tablets fall into Linear B-style series by commodity class.", ["Montecchi 2011"], "supported", ["siteeconomy"], False, True)
p("hands-uncertain", "administration", "Identifying scribes' and nodule makers' hands on HT roundels is uncertain.", ["Montecchi 2019"], "accepted", ["personslabeller", "desktest", "siglahands"], False, True, "Why our hand-free tests exist; siglahands finds the published HT hands supported by the drawings on average")
p("ht-centre", "archaeology", "Haghia Triada was an administrative centre, not a summer villa.", ["Tomas 2001"], "supported", [], False, False)
p("khania-archive", "archaeology", "Khania kept a Linear A archive with tablets, roundels and nodules in LM IB.", ["Hallager 1973", "Hallager and Vlasakis 1986", "Hallager and Andreadaki-Vlazaki 2018"], "accepted", ["officetest"], False, True)
p("lb-from-tablets", "script", "Linear B was developed from Linear A as written on tablets, at Knossos.", ["Salgarella 2020", "Tomas"], "supported", [], False, True)
p("one-script", "script", "Linear A and Linear B are essentially one script adapted for another language.", ["Salgarella 2020"], "open", ["signsites"], False, True)
p("site-signs", "script", "A shared core of simple signs plus site-specific subsets; complex signs are mostly local.", ["Salgarella 2020, 2024"], "supported", ["signsites"], True, True)
p("radix", "script", "A composite logogram in Linear A and B stands for 'root' (spice), distinct from wool.", ["Ferrara, Salgarella and Bellinato 2025"], "open", [], False, True)
p("wine-variants", "script", "Variants of the wine sign carry different meanings by graphic alteration.", ["Salgarella 2020 (Ktema)"], "open", [], False, True)
# --- names, places, religion
p("dikte", "places", "A-DI-KI-TE names Dikte ('Diktaian master').", ["Owens 1993", "Valerio 2008", "Davis 2026, ch. 4"], "supported", ["dikte"], False, True)
p("placenames", "places", "Linear A writes place names that survive in Linear B and Greek (Phaistos, Tylissos, Sybrita, Ida, Setoija, Dikte).", ["Salgarella 2024", "many"], "accepted", ["placenamesgeo", "lyktos"], False, True)
p("keftiu", "places", "The Egyptian 'Keftiu' spell and name lists record Minoan.", ["Vercoutter 1956"], "open", ["keftiu", "keftiunames"], False, False)
p("*34-minoan", "script", "Linear B sign *34 is a Linear A leftover whose use shrinks over time at Knossos.", ["Pierini 2025"], "supported", ["sign34", "knossostime"], False, True)
# --- second pass (14:30Z): further library papers
p("i-to-a-from", "morphology", "Prefix I- means 'to'; prefix A- and suffix -TU mean 'from'.", ["Duhoux 1997", "Valerio 2007", "Younger 2015"], "supported", ["morph", "affixes9"], False, True, "Our tests show the affixes are real, not their meanings")
p("roundel-rim-seals", "administration", "Seals on roundel rims belong to the people responsible for delivering (and perhaps returning) the goods; the Gournia and Pyrgos roundels may both be LM IA.", ["Hallager 1996", "Younger 2015"], "supported", ["roundels", "sealcontrol"], False, True)
p("scribe-seals", "administration", "At Haghia Triada the scribes themselves sealed the roundels; inventories were also kept on perishable material.", ["Pope 1960"], "contested", ["sealcontrol", "personslabeller", "scribeseal"], False, True, "Our scribeseal test: seals at HT are written on by several hands, unlike Thebes")
p("occupations", "administration", "Complex signs on HT personnel lists mark occupations and age groups: *304+PA textile workers (fullers?), the 'table' *318 a female occupation (cooks?), the 'double bow' *305 an age group.", ["Uchitel 2007, 2017"], "supported", ["quantities"], False, True)
p("ships", "administration", "Some HT tablets (HT 11, 26, 140) record shipments of vessels; *86 may be a ship.", ["Uchitel 2017"], "open", [], False, True)
p("metrology", "numbers", "Minoan weights and dry and liquid measures can be reconstructed from fractions; at HT a quarter unit of wool was one fleece.", ["Was 1971-1974"], "contested", ["rations", "scribefractions"], False, True, "Superseded in part by Schrijver 2014 and Corazza et al. 2020")
p("second-formula", "religion", "Petsophas has a second libation formula, and the 'branch' sign of the Hieroglyphic formula may mean 'holy'.", ["Davaras 1972", "Grumach 1968"], "supported", ["formula", "lorenames"], False, True)
p("ht31-semitic", "language", "The vessel names on HT 31 have Semitic etymologies.", ["Gordon 1976"], "contested", ["loanwords"], False, True)
p("open-syllables", "language", "The syllabary suggests a language of open syllables without complex clusters, with qu = kw.", ["Chadwick 1959"], "supported", [], False, False)
p("potnia", "religion", "A Minoan 'mistress' (Potnia) figure can be traced in Linear A sources behind the Linear B title.", ["Tomas 2014"], "open", ["lorenames"], False, True)
# --- from data/hypotheses.json (literature-origin entries not yet listed)
p("kunisu", "language", "KU-NI-SU is a Semitic loanword for emmer wheat.", ["Gordon 1966", "Best 1972"], "contested", ["loanwords"], False, True, "Ours: KU-NI-SU sits with grain; the other proposed loans are too rare to test")
p("seal-offices", "administration", "Seals stood for offices with fixed procedures rather than for individuals.", ["Pope 1960", "Hallager 1996"], "supported", ["sealmarks", "sealpractice", "sealcontrol"], False, True)
p("grain-recipients", "administration", "Words listed with grain on HT tablets are recipients, not kinds of grain.", ["Best 1972"], "supported", ["recipients"], True, True)
# --- Davis 2026, chapters 4-6 and Epilogue (chapter 4 text not yet in the library; read via the contents and Appendix A)
p("packard-positional", "morphology", "Where each sign falls in words (initial, medial, final), compared with its expected share, reveals affixes; Packard (1974) did this for Linear A and Davis (2026, ch. 4) repeated it with a sign-by-sign Linear B control.", ["Packard 1974", "Pope and Raison 1978", "Davis 2026, ch. 4 (now read in full)"], "supported", ["signpos", "affixinventory", "vowelposition", "grammarrobust"], True, True, "Our matched positional tests are a further refinement of this method, not a new one")
p("vso-prepositions", "syntax", "If Minoan was VSO, some prefixes should be prepositional and genitives should follow their nouns.", ["Davis 2026, ch. 5 (universals 16-17)"], "open", ["morph"], False, True, "Fits the proposed meanings of I- 'to' and A- 'from'")
p("syllabotactic", "method", "Comparing which signs follow which inside words, with known-answer controls (Linear B against the Cypriot syllabary), tests whether two scripts write the same language without any sound values.", ["Davis 2026, Part II"], "supported", ["onelanguage", "chdiscstructure", "candidatelanguage"], True, True, "Our same-language and candidate-language tests belong to this family; ours add respelled natural languages; Davis already sizes his controls to the target (ch. 6)")
p("no-family", "language", "No language or family can yet be identified behind Linear A.", ["Davis 2026, Epilogue", "Salgarella 2024", "Duhoux 1998"], "accepted", ["candidatelanguage", "langnull9"], False, True)
# --- targeted checks of our findings against the library (14:45Z)
p("sara2", "administration", "SA-RA2 is a transaction term for outgoing goods (it never shares a tablet with TE, read as incoming), or the place goods go to; Davis suggests the name of the palace (Phaistos).", ["Schoep 1994-95, 2002", "Davis 2026, ch. 11", "Salgarella 2024"], "supported", ["sara", "sarate"], False, True, "Our sara finding (two fixed bundles of goods) adds to this rather than repeating it")
p("te-incoming", "administration", "TE marks incoming goods.", ["Schoep 2002"], "supported", ["sarate"], False, True)
p("vowel-harmony", "morphology", "Suffix vowels follow the stem by vowel harmony (U-TA-I-SE beside U-TA-I-SI).", ["Younger 2015"], "open", ["vowelagree"], False, True, "Our vowelagree test finds no general vowel agreement between neighbouring Linear A syllables, against a broad harmony")
p("la-lb-lookalikes", "language", "Several Linear A words resemble Linear B words and names (A-KA-RU / a-ka-re-u, DI-DE-RU / di-de-ro).", ["Younger, Linear A texts (2024 PDFs)"], "supported", ["knossosnames", "greekadaptation"], False, True)
# --- Salgarella 2024 Element, transaction terms and commodities (15:35Z)
p("maru-wool", "language", "The monogram MA+RU is the Minoan word for wool; Linear B kept it as the wool sign and Greek borrowed the word (mallos).", ["Salgarella 2024", "Neumann"], "accepted", ["corpuscorr"], False, False)
p("kairo-balance", "administration", "KA-I-RO (and perhaps KI-RA) mean 'balance'; KU-RA and DA-I may be further words for 'total'.", ["Schoep 2002", "Younger, Linear A Lexicon", "Salgarella 2024"], "supported", [], False, True, "Each is attested once or twice: too rare for our arithmetic tests")
p("adu-prefix", "morphology", "A-DU ('assessment') also occurs as a prefix (A-DU-RE-ZA, A-DU-KU-MI-NA).", ["Salgarella 2024", "Davis 2026"], "supported", ["affixes9", "morph"], False, True)
p("heading-terms", "administration", "One-off words that open both sides of a tablet (A-SI-JA-KA on HT 28) act as headings or transaction terms by position.", ["Salgarella 2024"], "supported", ["roles2", "roles3", "docframe"], False, True)
# --- OCR of scanned Younger and Rehak-Younger papers (15:50Z)
p("ch-transaction", "administration", "Cretan Hieroglyphic already had terms for 'total paid' and 'total owed', the forerunners of Linear A KU-RO and KI-RO; KI-RO means 'owed' (HT 30, 118, 123) and on HT 1 perhaps 'balance'.", ["Younger (Cretan Hieroglyphic transaction terms)"], "supported", ["kiro"], False, False, "No Cretan Hieroglyphic corpus in our data")
p("wool-units", "numbers", "Cretan Hieroglyphic records wool in units of a double mina, and Linear A MA+RU derives from a Hieroglyphic sign.", ["Younger (Cretan Hieroglyphic wool units)"], "open", [], False, False)
p("roundel-procedure", "administration", "A roundel was shaped first, then each transaction certified by an impression; the scribe held it while (probably two) seal owners impressed it, so writer and sealers were different people.", ["Rehak and Younger 1998 (Pyrgos roundel)", "Hallager 1996"], "supported", ["scribeseal", "roundels"], False, True, "Our scribeseal result (seals carry several hands) fits writers and sealers being different people. Outside HT, Hallager (1996 CMS chapter) shows Khania roundels of one seal (13) written by at least three hands, and one scribe working with seals 13 and 24; our Khania test measures it (kappa 0.44 over 34 objects, four seals with several hands)")
p("intersite-sealing", "administration", "Sealed containers and documents moved between Neopalatial sites (two-hole hanging nodules, ring impressions such as the Sklavokambos bull-leaping rings); Pyrgos had its own bureaucracy.", ["Rehak and Younger 1998 (overview)", "Weingarten"], "supported", ["rings", "sealcontrol"], False, True)
p("neopalatial-politics", "archaeology", "Two rival models of Neopalatial political organisation (Knossos-centred state against several polities), with change in LM IA after the Thera eruption.", ["Rehak and Younger 1998 (overview)"], "open", ["answerability", "sitechannels", "distancedecay"], False, False, "Our answerability result: polities and territory need more text than exists")
# --- new downloads 9 Dec 17:10Z: recent preprints that overlap our methods
p("goi-simulator", "method", "Linear B cut to Linear A's size as a test bed: about 130 languages tested against Linear A with positive controls and Markov-generated fake word lists; no language matches beyond chance, the test only finds near-identical languages, lists of commodities and livestock carry little signal, and a small bilingual matters more than more tablets.", ["Goi 2026 (preprint, 6 Dec 2026, Zenodo)"], "preprint", ["answerability", "candidatelanguage", "langnull9", "power"], False, True, "Unreviewed, likely AI-assisted preprint (owner: weak); same design idea as our matched Linear B controls, so check overlap but do not treat as established")
p("gorila-pipeline", "method", "Corpus records used in Linear A studies are not tied to GORILA's printed pages; errors propagate unless records are checked against the edition.", ["Walter-Evans 2026 (working paper, Zenodo)"], "preprint", ["corpuscorr", "datafixes"], True, True, "Our edition cross-check addresses the same problem")
p("ku-family", "administration", "The KU- family on HT accounts splits into closing terms (KU-RO, KI-RO, PO-TO-KU-RO), process signs and names (KU-PA3-NU).", ["Halloub 2026 (preprint, Zenodo)"], "preprint", ["accounts", "totalentries"], False, True)
# --- owner-supplied PDFs (9 Dec, 20:45Z): Thebes nodule edition, Davis ch. 4, Hallager, Schoep review
p("thebes-sealer-writes", "administration", "At Thebes (Odos Oidipodos) the person who impressed the seal normally also inscribed the nodule, judging from handling traces; in about ten cases two or three people were involved.", ["Piteros, Olivier and Melena 1990"], "supported", ["scribeseal", "sealcontrol"], False, True, "The Mycenaean contrast to our Haghia Triada result")
p("sealing-without-seals", "administration", "At LM I Khania households sealed objects with clay mostly without seal impressions; seals in LM I may authenticate rather than secure, and sealing practice changed from object sealing (MM IIB Phaistos) to documents.", ["Hallager 1987/2001 (Sealing without seals)"], "supported", ["sealpractice"], False, True)
# --- owner-supplied PDFs, second batch (21:15Z)
p("tablets-autonomous", "administration", "Linear A tablets formed a largely self-contained record kept apart from the sealed documents; at the end of a cycle their contents were probably copied onto perishable documents with single-hole hanging nodules; roundels and flat-based nodules (mostly ring impressions, travelling clay) recorded other, perhaps wider-scale or higher-status matters.", ["Schoep 2001 (Ktema 26)", "Schoep 2002", "Hallager 1996"], "supported", ["sealcontrol", "roundels", "rings"], False, True)
p("malia-roundels", "administration", "Five MM III roundels from Malia show unusual inscriptions and sealing procedures, implying an administration still experimenting before LM I.", ["Weingarten and Hallager 1993 (BCH 117)"], "supported", [], False, True)
p("la-lb-religion", "administration", "Linear A and Linear B administrations handled religious matters differently.", ["Tomas 2010"], "open", ["votiveinitials", "lorenames"], False, True)
p("birth-of-administration", "administration", "Administration and writing on Crete arose together, with Cretan Hieroglyphic and Linear A as successive solutions.", ["Perna 2016 (KE-RA-ME-JA)"], "open", [], False, False)
# --- web search 13 Dec 2026 (summaries and abstracts only; not read in full)
p("fixed-order-toponyms", "administration", "Minoan place names can be recognised by their fixed order in lists (Facchetti); a fixed order of places is a Pylos habit that Crete did not share (Uchitel).", ["Facchetti (toponym criterion)", "Uchitel 2016 (Minos 39)"], "contested", ["rosterorder"], False, True, "Ours: Linear A account words keep no order; in Linear B places keep order no more than other words. Sources known from search summaries only.")
p("ht86-ht95", "administration", "HT 86 and HT 95 record the same group of entries in a different arrangement.", ["Word 15 (1959), on Furumark", "Montecchi 2010 (Kadmos 49)"], "supported", ["parallels"], False, True, "Ours: eight such pairs of accounts against 2.2 expected; amounts not clearly related. Sources known from search summaries only.")
json.dump(P, open("data/priors.json", "w"), indent=1, ensure_ascii=False)
print(len(P), "priors;", sum(x["rediscovered"] for x in P), "marked as rediscovered by this project")
# notes/priors.md: the same list for reading, grouped by status
S = {"accepted": "Accepted: take as given", "supported": "Supported: argued with evidence, not settled", "contested": "Contested", "open": "Open questions", "preprint": "Unreviewed preprints (2025-26 wave, many AI-assisted): overlap to check, not known facts"}
md = ["# Priors from the literature", "",
      "What the field already holds or proposes about Linear A, in our words, with sources and where this project tests it.",
      "Built by `analysis/make_priors.py` (data in `data/priors.json`). Claims marked *rediscovered* are ones our own tests",
      "reached again; from now on they are priors to start from, and a result is new only if it goes beyond them.",
      "Texts of the sources stay outside the repository (linear-a-papers).",
      "First pass (9 Dec 2026): Davis 2026 Appendix A, Salgarella 2024/2025, the 391 strongest hypothesis sentences in 173",
      "library texts, data/hypotheses.json, and a second pass over 19 further Linear A papers; to be extended as the rest of the library is read.", ""]
for st in ("accepted", "supported", "contested", "open", "preprint"):
    md += [f"## {S[st]}", "", "| id | topic | claim | sources | our tests | note |", "|---|---|---|---|---|---|"]
    for x in P:
        if x["status"] != st: continue
        ours = ", ".join(x["ours"]) + (" (*rediscovered*)" if x["rediscovered"] else "")
        note = x["note"] + ("" if x["testable_with_text"] is not False else (" Not testable from the texts alone." if x["note"] else "Not testable from the texts alone."))
        md.append(f"| {x['id']} | {x['topic']} | {x['claim']} | {'; '.join(x['sources'])} | {ours} | {note.strip()} |")
    md.append("")
untested = [x["id"] for x in P if not x["ours"] and x["testable_with_text"]]
md += ["## Testable and not yet tested by us", "", ", ".join(untested), ""]
open("notes/priors.md", "w").write("\n".join(md))
