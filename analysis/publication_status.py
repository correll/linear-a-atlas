"""Where each of the strongest findings stands against the literature (checked 8 Dec 2026). Labels:
  published          the finding itself is in the literature; ours replicates or quantifies it
  partly published   the observation or idea is published; our test, numbers or extension are not
  unpublished        no prior publication of this claim found (literature.json, the PDFs on hand, web searches)
'Unpublished' means not found, not proven new. Sources are named, not quoted. Patches data/findings.json in place
(field 'publication'); run after findings_add.py. Also writes data/publication_status.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json
S = {
 "values": ("published", "Reading Linear A with Linear B values goes back to Furumark (1956); Packard (1974) tested it statistically and Raison (1978) found the result stronger once context is used; Steele and Meissner (2017) argue it is legitimate as an approximation.", "The count of Cretan place names against shuffled sign values is our replication."),
 "knossosnames": ("partly published", "Linear A / Linear B name pairs were listed by Gordon (1966) and in Younger's online Linear A Lexicon; Steele and Meissner (2017) discuss them; Firth (1993; Minos 39, 2016) analysed the non-Greek names of Knossos statistically.", "The rate against shuffled sign values and the Knossos-versus-Pylos contrast are unpublished."),
 "greekadaptation": ("partly published", "Lejeune noted that Minoan -u is answered by Linear B -o (QA-QA-RU / qa-qa-ro, DI-DE-RU / di-de-ro); eight of our fourteen pairs are already listed (Gordon 1966; Younger's Linear A Lexicon; KA-SA-RU, discussed by Gordon in Antiquity, 'Notes on Minoan Linear A', is paired with ka-sa-ro in later compilations); Salgarella (2025) on -RU and -RE as Greek -os; Steele and Meissner (2017).", "The shuffle test (13 against 1.6), the -RE/-RU excess and six candidate pairs (A-TI-RU, KA-TA-RE, TA-NA-TE, A-KA-TA, A-TA-NA, QA-TI-JU) are unpublished."),
 "kiro": ("partly published", "KI-RO as 'owed, deficit' since the 1950s (Nagy 1963; Hooker 1975; Younger); Davis and Valério studied the 1-lists of HT 85 and HT 117 (names and designations of people).", "The count of 1-entries after KI-RO against a control (p 1e-7) is unpublished."),
 "accounts": ("published", "Bennett (1950) on fractional quantities and Minoan bookkeeping; Corazza, Ferrara, Montecchi, Tamburini and Valério (2021) on fraction values with the totals.", "Summing per commodity column, and the single section rule of step 35 (9 of 32 exact, chance 0.7), are our quantifications."),
 "quantities": ("published", "Fraction signs belong to measured commodities (Bennett 1950; Corazza et al. 2021; Montecchi 2021).", "The people-versus-goods count is ours."),
 "rations": ("partly published", "Best (Kadmos 1972, 1973; 'Fractions and food rations in Linear A') proposed fixed ration rules at Haghia Triada (grain partly replaced by figs, or double barley).", "The test that ratios stay steady across tablets against shuffled quantities is unpublished."),
 "siteeconomy": ("published", "Palmer (1995) and Schoep (1999; 2002) described how the Linear A administrations differ from site to site and argued that they were independent.", "The shuffle test is our quantification."),
 "sealmarks": ("partly published", "Noticed by hand by Pope (1960) and Hallager (1996, The Minoan Roundel and Other Sealed Documents).", "The full count against a control is unpublished."),
 "nodulemarks": ("partly published", "Hallager (1996); Weingarten (1987) on seal use at Haghia Triada.", "The mixing test and its replication on the DBAS-HTC catalogue are unpublished."),
 "formula": ("published", "Davis (2013, Kadmos 52: word order of the libation formula; 2014, Minoan Stone Vessels with Linear A Inscriptions); Valério (2008) on A-DI-KI-TE.", "The order count against shuffles is our replication."),
 "votiveinitials": ("partly published", "Prefixes in formula words: Duhoux (1997, i- 'to/in'), Facchetti (1999, (j)a-), Owens (1999), Thomas (Kadmos 2020).", "The comparison of word families on offering objects with administrative tablets is unpublished."),
 "morph": ("published", "Duhoux (1997) on i-; Owens (1999) and Thomas (2020) on ja-/a-.", "The Linear B control (no I- excess; A- excess as large in Greek) is ours."),
 "affixinventory": ("partly published", "Duhoux (1978) on Minoan prefixes; Davis (2026, Undeciphered Aegean Scripts) on Minoan morphology.", "The every-sign affix test against reshuffled vocabularies is unpublished."),
 "vowelposition": ("partly published", "The rarity of o-series signs in Linear A is long known (Packard 1974; later discussions of the o-series gap in Minos). Davis (2026, hyp. 19) takes a, i and u as the primary vowels and e and o as secondary, mostly near word ends; his phonology chapter counts five vowels in all, which fits.", "The measured position profile of e and o against Greek, on two transcriptions, is unpublished as far as found."),
 "signpos": ("unpublished", "Sign frequencies by word position were tabulated for Linear B (Ktistopoulos, Minos) and for Linear A (Packard 1974).", "The comparison of initial and final positions between the two scripts was not found in print."),
 "kober": ("published", "Linear A has almost nothing like Kober's inflectional trios (Davis 2026, introduction).", "The measured comparison with Greek is ours."),
 "onelanguage": ("partly published", "Davis presented a syllabotactic analysis of whether Linear A encodes the same language across Crete (talk, Texas, March 2022; with his Cretan Hieroglyphic study, Cambridge 2024, ch. 8); Firth (Minos 39, 2016) reports regional variation in free vowels, in some tension with our result.", "Our regional comparison, scaled against the Knossos-Pylos difference in Linear B, is unpublished."),
 "tabletsize": ("partly published", "Tomas (2011; 2012; 2017) on Linear A tablet making: Haghia Triada tablets were shaped without regard to text length.", "The scribe-versus-site test is unpublished."),
 "chdiscstructure": ("partly published", "Davis compared Linear A with the Phaistos Disc and with Cretan Hieroglyphic by syllabotactics, using sign values (chapter 'Investigations into the language(s) behind Cretan Hieroglyphic and Linear A').", "The comparison without any sign values is unpublished."),
 "roles3": ("unpublished", "Related: Davis and Valério on names and designations in HT 85 and 117.", "Learning word kinds from usage, checked against outside labels and Linear B."),
 "meaningsearch": ("unpublished", "Related: cognate-matching methods of Luo, Cao and Barzilay (2019) and Luo et al. (2021); ancient-scripts-datasets (Nacryos 2026).", "The evidence store, its Linear B calibration and gates, meaning-constrained language matching, the per-artifact score and the KU-RO constraint solve."),
 "vocabbench": ("unpublished", "The proposals tested are published (120 from 14 sources).", "Testing published meanings in groups against where words stand."),
 "phonotactics": ("partly published", "Firth (1993; Minos 39, 2016) compared the sounds of Linear A words with Greek and non-Greek names in Knossos Linear B.", "Our comparison of whole sound profiles across many name sets is unpublished."),
 "sealpractice": ("partly published", "Hallager (1996) on roundels, nodules and seal use in the Linear A administration.", "The per-seal test is ours."),
 "roundels": ("partly published", "Hallager (1996) on roundels.", "The split between name seals and goods seals is our count."),
 "sara": ("partly published", "SA-RA₂ is long recognised as an accounting term at Haghia Triada (Schoep 2002; Younger's lexicon).", "The two fixed goods bundles are our count."),
 "recipients": ("partly published", "Best (1984-85) argued that KU-NI-SU is not 'wheat'.", "The recipient pattern for the five words is our test."),
 "endingspread": ("unpublished", "Related: Duhoux (1978) and Davis (2026) on prefixing rather than suffixing in Minoan.", "The ending-concentration comparison with Greek in two scripts."),
 "suffixpairs": ("unpublished", "Related: Duhoux (1978); Davis (2026) on affixation as a test of Indo-European.", "The suffix-pair rates against Greek."),
 "signcompany": ("unpublished", "Sign statistics go back to Packard (1974).", "Whether Linear B consonant labels group by company, with Greek in two scripts as control."),
 "vowelagree": ("unpublished", "Related: Woodard (1997) on Linear B and Cypriot spelling rules; Davis (2026).", "The vowel-agreement comparison between the scripts."),
 "ligaturesites": ("partly published", "Salgarella (2020) tabulates the wine ligatures by site.", "The extension to all commodity ligatures, set against words."),
 "nameendings": ("partly published", "Salgarella (2025), from the names Steele and Meissner (2017) matched across the scripts.", "The count over all list persons, leaving out the two published pairs."),
 "docframe": ("unpublished", "", "How few words stand between entries in Linear A accounts, against Linear B."),
 "goodslexicon": ("unpublished", "", "Role lexicon learnable, goods lexicon not."),
 "roles2": ("unpublished", "", "Sorting words into roles from place, goods, position and object type."),
 "roleslb": ("unpublished", "", "Linear B check that 'followed by a number' does not mean 'name'."),
 "discdavis": ("partly published", "Davis (Oxford Journal of Archaeology, 2018) found Disc sign pairs, under his shape-based values, behave like Linear A's; Davis (Annual of the British School at Athens, online 2 Dec 2026) assigns experimental values to all Disc signs and reports 108 of 115 pairs attested in Linear A. Unreviewed studies of December 2026 also find that the original shape matches do no better than random ones.", "How often the test recognises Linear A at the Disc's size, by the number of correct shape matches (89% with 15 right, 55% with 12, 27% with 9; Greek 19%). Also our controls (shuffled and frequency-matched values, scrambled Disc, shape-based values on random signs), the global company test (which disagrees), and a held-out version with Linear A and Greek texts of Disc size (Disc 43%, Linear A 42%, Greek 33%, shape matches misplaced 37%)."),
 "chdavis": ("unpublished", "Tests Davis's published result (Cretan Hieroglyphic and Linear A, Cambridge 2024, ch. 8) that Hieroglyphic sign pairs occur in Linear A beyond chance.", "The frequency-matched control, under which any mapping does as well."),
 "disc": ("unpublished", "Tests published sign mappings of the Phaistos Disc.", "Scrambled-Disc control."),
 "rings": ("partly published", "Identical impressions at several sites come mostly from gold signet rings (the 'replica rings' debate: Betts; Weingarten; Krzyszkowska 2005; Montecchi; Goren and Panagiotopoulos).", "The share of rings at Haghia Triada, their nodule class and the rarity of written marks on them are our counts."),
 "lyktos": ("partly published", "The Kom el-Hetan list of Aegean places (Amenhotep III) and its reading of Lyktos are published (Egyptological literature).", "The link to RI-KA-TA on HT 146 was not found in print."),
 "keftiu": ("unpublished", "Tests published readings of the 'Keftiu' spell in the London Medical Papyrus (from Evans onwards; e.g. Haider 2001; Akulov 2017).", "The random-skeleton control."),
 "keftiunames": ("unpublished", "Tests the 'names of Keftiu' board BM EA 5647 (Peet 1927). Dautais (Journal of Ancient Egyptian Interconnections) redates it to Amenhotep II and reads the names as Hellenised Cretans, which fits our negative result.", "The random-name control."),
 "formulaslots": ("unpublished", "Tests Davis's reading of the formula as verb-first (Davis 2013; 2026).", "The variability test of the putative verb."),
 "alternations": ("unpublished", "Tests Davis's (2026) proposals for the sounds of D and PU2.", "The consonant-relabelling null."),
 "loanwords": ("partly published", "KU-NI-SU as Akkadian kunasu 'emmer', SA-SA-ME as 'sesame', KU-MI-NA-QE as 'cumin' are published proposals (Gordon; Younger's lexicon).", "The check that they sit on documents with the matching goods."),
 "placenamesgeo": ("unpublished", "Tests published look-alike identifications of Linear A words with later Cretan place names.", "The distance test."),
 "sacredlandscape": ("unpublished", "Related: Prent (2005) on continuity of Cretan sanctuaries.", "The distance test against Pleiades; too few sanctuaries to decide."),
 "scribegoods": ("unpublished", "Scribal hands at Haghia Triada are those of GORILA and Schoep; a scribe-commodity association was not found in print.", "The within-site test."),
 "scribefractions": ("unpublished", "Hands as in GORILA.", "Fraction use by hand."),
 "locality": ("unpublished", "Tests the owner's hypothesis H-b (local meanings); related: Tomas (2001) on vocabulary differences within Haghia Triada.", "Linear B as control."),
 "localmeaning": ("unpublished", "Tests H-b.", "Linear B shows the pattern with one language."),
 "vocabdistance": ("unpublished", "Related: Tomas (2001, The Administration of Haghia Triada) compares vocabulary between buildings within Haghia Triada.", "Shared vocabulary against distance across Crete."),
 "spellvariants": ("unpublished", "Searched (8 Dec): spelling variation is studied within Linear B (e.g. Duhoux on Pylos scribes); no Linear A site-clustering test found.", "Site clustering of final-sign variants, Linear A against Linear B."),
 "signvalues": ("unpublished", "Sign statistics go back to Packard (1974).", "Recovering consonants from company."),
 "endingsroles": ("unpublished", "", "Endings against roles, with Greek at the same size."),
 "splaces": ("unpublished", "Tests a lead of our own (pre-registered).", "Rejected."),
 "network": ("partly published", "Hogan (2025, in Salgarella and Petrakis eds, The Wor(l)ds of Linear A, ch. 4) built a network of Linear A tablets at lineara.xyz/network: entities (persons, places, centres) linked by proposed movements of goods.", "Our network links words by account structure (heading, entries, total) and tests its inferences on Linear B first."),
 "matrix": ("unpublished", "", "Association of all object attributes against shuffles."),
 "wordnet": ("partly published", "Davis and Valério 2020 found 19 Haghia Triada words (DA-RI-DA, PA₃-NI, DA-SI-*118, KU-ZU-NI ...) recurring in a fixed circuit across 14 tablet faces; Hogan (2025) network of Linear A transactions; fixed lists such as HT 86/95 are discussed in the literature.", "The co-occurrence test against shuffles."),
 "goods": ("unpublished", "Commodity bundles are described in Schoep (2002).", "The co-occurrence test against shuffles."),
 "power": ("unpublished", "", "Growth of testable words with corpus size."),
 "coverage": ("unpublished", "Uses Del Freo's report on new texts 2016-2021.", "Audit of the online corpus."),
 "disclength": ("partly published", "That the Disc is too short to be read is an old view, and an estimate from Shannon's theory put the text needed near the Disc's own length.", "The trials on texts whose sounds are known, and what each kind of find would change."),
 "specialisation": ("partly published", "Schoep (2002), Montecchi and Militello (1989) observed that Haghia Triada scribes did not keep to particular goods; Palaima (1987) contrasted mixed Linear A tablets with specialised Linear B series.", "The measurement against Linear B samples with the same number of scribes and tablets."),
 "discreadings": ("unpublished", "Many published Disc decipherments propose single readings in a chosen language; none we know of counts how many structure-preserving readings a period vocabulary admits, against scrambled Discs.", "Generation of readings from period vocabularies with controls; positive control shows the generator lacks power."),
 "lorenames": ("partly published", "The individual resemblances are published: DA-MA-TE and I-DA-MA-TE (Duhoux 1997; Owens; Davis 2026), A-TA-NA and PA-DE (Younger's lexicon and commentary).", "The test of a whole cult-and-myth name list against shuffled sign values and against random Linear B words, split by administrative and other objects."),
 "dikte": ("partly published", "Valério (2008) on A-DI-KI-TE / Dikte.", "The site-concentration test is ours."),
}
if __name__ == "__main__":
    F = json.load(open(ROOT + "/data/findings.json")); n = 0
    for f in F:
        if f["id"] in S:
            lab, prior, ours = S[f["id"]]; f["publication"] = dict(status=lab, prior=prior, ours=ours, checked="2026-12-08"); n += 1
    json.dump(F, open(ROOT + "/data/findings.json", "w"), ensure_ascii=False, indent=1)
    json.dump({k: dict(status=a, prior=b, ours=c) for k, (a, b, c) in S.items()}, open(ROOT + "/data/publication_status.json", "w"), indent=1, ensure_ascii=False)
    import collections; print(n, "findings labelled", collections.Counter(a for a, b, c in S.values()))
