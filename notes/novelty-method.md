# Novelty of the method: prior-work search (14 Dec 2026)

Scope: the method of paper/paper.tex, split into six elements.

- (a) a factor graph over document kind, word class and the goods meant by commodity signs;
- (b) every clue, textual or archaeological, is one factor whose strength is a hit rate measured on the
  deciphered sister archive subsampled to the size of the undeciphered one;
- (c) a clue is admitted only if it raises a held-out known-answer score there; failed gates are reported;
- (d) repeated uses are joined by a tempered (power) likelihood whose dependence parameter is fitted on the
  deciphered archive;
- (e) an answerability map: per question, the share of draws that recover the known answer on the deciphered
  script cut to multiples of the undeciphered corpus size;
- (f) a replay tool: add or remove one inscribed object, recompute every probability, list what moved.

How to read this file. "Verified" means a publisher, DOI, ACL Anthology, library-catalogue or repository page
for the item was opened or returned by a search on 14 Dec 2026. It does not mean the full text was read: no
PDFs were opened, so for books and for articles without an HTML full text the description rests on the
abstract, the publisher's description, or a review, and says so. "Unverified" items are kept, flagged, and
must be checked before they are cited. All descriptions are paraphrases.

The search was adversarial: the aim was to find the paper a reviewer would name when saying "this was done
before". Where that paper exists, it is named in the verdict table.

---

## 1. Verdict table

| Element | Closest prior work | Verdict | Confidence |
|---|---|---|---|
| (a) factor graph over document kind, word class, commodity meaning | Born et al. 2019 and 2022 (topic models and hidden Markov models on undeciphered proto-Elamite accounts: latent document kind and entry structure); Snyder, Barzilay & Knight 2010 (Bayesian generative model for decipherment); Zadworny & Gordin 2025 (account type of proto-cuneiform texts by classifier). By hand, not as a model: Schoep 2002, Hallager 1996, Englund 2004. | **Partly.** Latent-variable models over document type and sign function on an undeciphered accounting script exist (Born et al.). A single graph that couples document kind, word class and commodity meaning, and takes archaeological variables as factors, was not found. | Medium |
| (b) one currency = hit rate measured on the size-matched deciphered sister archive | The currency itself: Dawid & Skene 1979; Ratner et al. 2016, 2017 (data programming, Snorkel); forensic likelihood-ratio calibration (Ramos & Gonzalez-Rodriguez 2013). Deciphered script as known-answer control: Davis 2018, 2024, 2026 (Cypriot Syllabic treated as undeciphered, tested against Linear B and Linear A; control text of about the size of the target); Luo et al. 2021; Tamburini 2025; Sproat 2014; Lee et al. 2010. | **Partly, and the statistical idea is done before.** Weighting each noisy source by its estimated accuracy is Dawid-Skene and data programming. Validating a method on a deciphered Aegean script before applying it to an undeciphered one, with a size-matched control, is Davis. What was not found: per-clue hit rates measured on the deciphered archive and carried over as factor strengths, for archaeological and textual clues alike; and no application of weak supervision to any ancient script. | Medium |
| (c) admission gate on a held-out known-answer score; failed gates reported | Generic: wrapper feature selection (Kohavi & John 1997; Guyon & Elisseeff 2003). In this field: Sproat 2014 (tests published "is it language?" statistics on known corpora and reports that they fail); Davis 2026 (positive and negative control). | **Partly.** As machine learning this is forward feature selection on a validation set. In the undeciphered-script literature, known-answer testing of a statistic and publication of the failure is Sproat 2014. A per-clue gate that covers archaeological clues was not found. | Medium to high |
| (d) tempered likelihood, dependence parameter fitted on the deciphered archive | Composite likelihood (Varin, Reid & Firth 2011); power likelihood (Bissiri, Holmes & Walker 2016; Holmes & Walker 2017; Grunwald & van Ommen 2017); power prior with a discounting exponent for historical data (Ibrahim & Chen 2000). | **Done before as statistics; not found in epigraphy or decipherment.** Raising a likelihood to a power below one to correct for dependence or misspecification, and choosing the power from data, is established. Fitting the exponent on a second, labelled corpus and transferring it is closest to the power-prior and calibration literature. No use on inscriptions was found. | High (statistics); medium (absence in epigraphy) |
| (e) answerability map on the deciphered script cut to multiples of the undeciphered corpus size | Ravi & Knight 2008 (decipherment accuracy as a function of cipher length); Barber 1974 (how much text a decipherment needs; content second-hand, see below); Davis 2026 (size-matched control); Lee et al. 2010 (statistics designed for corpora of a few hundred symbols); Luo et al. 2021 and Hauer & Kondrak 2016 (language identification checked on known languages); Barjamovic et al. 2019 (geography recovered from tablets, checked against known cities). | **Partly.** Accuracy-against-text-length curves on known-answer data are standard for ciphers, and the question "is there enough text?" is old (Barber). A map across several kinds of question (word class, grammar type, family, polities), each scored by recovery rate on the sister script at multiples of the target size, was not found. | Medium |
| (f) replay: what one tablet is worth | Generic: case deletion and influence (Koh & Liang 2017), data valuation (Ghorbani & Zou 2019). In the field: none found. | **Partly.** Recomputing a model with one datum added or removed and reporting the change is leave-one-out influence; that is textbook. No application to inscriptions, and no value-of-information study of a new inscription, was found. This is the element with the thinnest search coverage. | Medium to low |

Plain statement for a reviewer. No single paper was found that does what the paper does. But four of the six
elements are known techniques under other names: (b) is Dawid-Skene / data programming with accuracies
estimated on a labelled source domain, (c) is wrapper feature selection, (d) is a power likelihood, (f) is
leave-one-out influence. The part that is specific to undeciphered scripts, checking a method on a deciphered
sister script of matched size before trusting it on the undeciphered one, was published by Davis (2018; 2024;
book and article 2026) for one linguistic statistic. The paper must not claim any of these as inventions.

---

## 2. Annotated list by literature

### 2.1 Computational decipherment

1. **Knight, K. & Yamada, K. (1999).** A Computational Approach to Deciphering Unknown Scripts. ACL Workshop on
   Unsupervised Learning in Natural Language Processing. https://aclanthology.org/W99-0906/ . Verified.
   Frames decipherment of an unfamiliar script as unsupervised learning when the language is known and only
   monolingual text is available. Overlap: none with (a)-(f) beyond the probabilistic framing; no context, no
   calibration on a control.

2. **Ravi, S. & Knight, K. (2008).** Attacking Decipherment Problems Optimally with Low-Order N-gram Models.
   EMNLP 2008, 812-819. https://aclanthology.org/D08-1085/ . Verified (abstract).
   Solves substitution ciphers exactly by integer programming and reports how accuracy changes with cipher
   length and language-model order. Overlap with (e): this is an accuracy-against-amount-of-text curve on
   known-answer data. Difference: ciphers of a known language, one question (the key), no archaeology.

3. **Snyder, B., Barzilay, R. & Knight, K. (2010).** A Statistical Model for Lost Language Decipherment. ACL
   2010, 1048-1057. https://aclanthology.org/P10-1107/ . Verified (record; method from general knowledge of the
   paper, not re-read today).
   A Bayesian generative model that maps Ugaritic signs and words to Hebrew cognates, tested where the answer
   is known. Overlap with (a): a probabilistic graphical model for decipherment. Difference: the latent
   variables are sign and cognate mappings to a known related language; there is no document kind, no word
   class, no archaeological factor, and no transfer of measured accuracies.

4. **Berg-Kirkpatrick, T. & Klein, D. (2011).** Simple Effective Decipherment via Combinatorial Optimization.
   EMNLP 2011, 313-321. https://aclanthology.org/D11-1029/ . Verified.
   Casts decipherment and cognate matching as one matching problem solved by coordinate descent, from word
   lists alone. Overlap: none specific; known-answer evaluation only.

5. **Luo, J., Cao, Y. & Barzilay, R. (2019).** Neural Decipherment via Minimum-Cost Flow: from Ugaritic to
   Linear B. ACL 2019, 3146-3155. DOI 10.18653/v1/P19-1303. https://aclanthology.org/P19-1303/ . Verified.
   Neural sequence model trained through a flow-based matching; first automatic cognate results on Linear B
   against Greek. Overlap: uses Linear B as a known-answer test. Difference: Linear B is the target, not a
   control for Linear A; no context, no calibration transfer.

6. **Luo, J., Hartmann, F., Santus, E., Barzilay, R. & Cao, Y. (2021).** Deciphering Undersegmented Ancient
   Scripts Using Phonetic Prior. TACL 9, 69-81. DOI 10.1162/tacl_a_00354. https://aclanthology.org/2021.tacl-1.5/ .
   Verified (abstract page read).
   Joint segmentation and cognate alignment; a language-closeness measure is validated on Gothic and Ugaritic
   and then applied to undeciphered Iberian, where it finds no support for Basque. Overlap with (b), (e): the
   design "validate on deciphered cases, then read the undeciphered one, and report a negative" is the same
   logic, for the language-family question. Difference: no size matching stated in the abstract, no per-clue
   hit rates, no archaeology.

7. **Hauer, B. & Kondrak, G. (2016).** Decoding Anagrammed Texts Written in an Unknown Language and Script.
   TACL 4, 75-86. https://aclanthology.org/Q16-1006/ . Verified.
   Identifies the language behind a cipher, with accuracy measured over 380 known languages, then applies the
   method to the Voynich manuscript. Overlap with (e): known-answer recovery rate for the "which language"
   question. Difference: one question, no size-matched sister corpus.

8. **Tamburini, F. (2025).** On automatic decipherment of lost ancient scripts relying on combinatorial
   optimisation and coupled simulated annealing. Frontiers in Artificial Intelligence 8:1581129.
   DOI 10.3389/frai.2025.1581129. Verified (full text read in part).
   Sign-mapping search evaluated on Ugaritic/Hebrew, Linear B/Greek, Cypriot/Greek, Phoenician/Ugaritic and
   Luvian/Hittite. It does not vary corpus size as a factor, does not use context, and leaves the undeciphered
   Aegean scripts to future work. Overlap: known-answer benchmarks including Linear B. Difference: everything
   in (a)-(f) beyond that.

9. **Braovic, M., Krstinic, D., Stula, M. & Ivanda, A. (2024).** A Systematic Review of Computational
   Approaches to Deciphering Bronze Age Aegean and Cypriot Scripts. Computational Linguistics 50(2), 725-779.
   DOI 10.1162/coli_a_00514. https://aclanthology.org/2024.cl-2.7/ . Verified (record); body not read (PDF only).
   The field survey. It must be read in full before submission: it is the place a reviewer will check for a
   Linear A precedent, and this search could not read it.

10. **Sommerschield, T., Assael, Y., Pavlopoulos, J., et al. (2023).** Machine Learning for Ancient Languages:
    A Survey. Computational Linguistics 49(3), 703-747. DOI 10.1162/coli_a_00481. Verified (record).
    Task taxonomy for machine learning on ancient texts, including decipherment and attribution. Same caveat
    as item 9.

11. **Corazza, M., Ferrara, S., Montecchi, B., Tamburini, F. & Valerio, M. (2021).** The mathematical values
    of fraction signs in the Linear A script: a computational, statistical and typological approach. Journal
    of Archaeological Science 125, 105214. DOI 10.1016/j.jas.2020.105214. Verified.
    Enumerates assignments of values to the Linear A fraction signs under arithmetic constraints, then narrows
    them with palaeography, typology and statistical tests. Overlap with (a), (b): it fuses constraint-based,
    palaeographic and comparative evidence about the meaning of Linear A signs, the nearest Linear A precedent
    for combining kinds of evidence. Difference: the evidence is combined by filtering, not by factors with
    measured strengths; no sister-archive calibration; fractions only.

12. **Corazza, M., Tamburini, F., Valerio, M. & Ferrara, S. (2022).** Unsupervised deep learning supports
    reclassification of Bronze Age Cypriot writing system. PLOS ONE 17(7), e0269544.
    DOI 10.1371/journal.pone.0269544. Verified.
    Sign-shape embeddings show that the three Cypro-Minoan subgroups differ mainly by writing support, so the
    script is one. Overlap: an archaeological variable (the kind of object) is shown quantitatively to explain
    variation in an undeciphered script. Difference: palaeography, not meaning; no calibration on a control.

13. **Nepal, A. & Perono Cacciafoco, F. (2024).** Minoan Cryptanalysis: Computational Approaches to
    Deciphering Linear A and Assessing Its Connections with Language Families from the Mediterranean and the
    Black Sea Areas. Information 15(2), 73. DOI 10.3390/info15020073. Verified.
    Compares Linear A words, read with Linear B values, against several language families by a similarity
    measure. Overlap: none with the method; relevant only as the kind of look-alike matching that (e) shows
    to be unanswerable at this corpus size.

14. **Born, L., Kelley, K., Kambhatla, N., Chen, C. & Sarkar, A. (2019).** Sign Clustering and Topic
    Extraction in Proto-Elamite. LaTeCH 2019, 122-132. https://aclanthology.org/W19-2516/ . Verified.
    Hierarchical clustering, n-gram counts and LDA topic models on the undeciphered proto-Elamite accounts;
    the results are checked against what specialists had worked out by hand. Overlap with (a): a latent
    variable per document that behaves like document kind, on an undeciphered accounting corpus. Overlap with
    (c): validation against known expert results. Difference: no archaeological factors, no deciphered sister
    corpus as ground truth, no calibrated strengths.

15. **Born, L., Monroe, M. W., Kelley, K. & Sarkar, A. (2022).** Sequence Models for Document Structure
    Identification in an Undeciphered Script. EMNLP 2022, 9111-9121. DOI 10.18653/v1/2022.emnlp-main.620.
    Verified.
    Unsupervised sequence models test whether proto-Elamite "header" signs are a real structural class and
    which document features predict them. Overlap with (a): word class from entry position in an undeciphered
    accounting script, by a probabilistic model. This is the nearest published analogue of "position in a list
    as a clue to what kind of word this is". Difference: one class, one script, no cross-script calibration,
    no archaeology.

16. **Born, L., Monroe, M. W., Kelley, K. & Sarkar, A. (2023).** Disambiguating Numeral Sequences to Decipher
    Ancient Accounting Corpora. CAWL 2023 (ACL workshop), 71-81. https://aclanthology.org/2023.cawl-1.9/ .
    Verified.
    Resolves which number system a proto-Elamite numeral belongs to, using document structure (sums and
    entries) and bootstrapped classifiers. Overlap with (a), (b): "sums that check" used as evidence about
    what is being counted. Difference: as above.

17. **Zadworny, P. & Gordin, S. (2025).** Assignment of account type to proto-cuneiform economic texts with
    Multi-Class Support Vector Machines. Second Workshop on Ancient Language Processing, 22-30.
    DOI 10.18653/v1/2025.alp-1.3. Verified (abstract page read).
    Classifies proto-cuneiform accounts by type from their transliterated content. Overlap with (a): document
    kind as a predicted variable on an archaic accounting corpus. Difference: supervised, text only, no
    context, not coupled to word classes.

18. **Rao, R. P. N., Yadav, N., Vahia, M. N., Joglekar, H., Adhikari, R. & Mahadevan, I. (2009).** A Markov
    model of the Indus script. PNAS 106(33), 13685-13690. DOI 10.1073/pnas.0906237106. Verified. And the same
    group's **Entropic evidence for linguistic structure in the Indus script**, Science 324, 1165 (2009):
    existence verified from the supplementary material on the author's page; DOI not opened.
    Sequence statistics of Indus signs compared with those of known linguistic and non-linguistic systems.
    Overlap with (b): known systems as the yardstick for an undeciphered one. Difference: one statistic, no
    size matching by design (see Sproat 2014), no context.

19. **Yadav, N., Joglekar, H., Rao, R. P. N., Vahia, M. N., Adhikari, R. & Mahadevan, I. (2010).** Statistical
    Analysis of the Indus Script Using n-Grams. PLoS ONE 5(3), e9506. DOI 10.1371/journal.pone.0009506. Verified.
    N-gram model of Indus texts with held-out evaluation and restoration of damaged signs. The authors state
    that findspot, stratigraphy and object type were left out to keep the sample large enough. Useful to cite
    as the explicit statement of the gap that (a)-(b) address.

20. **Desset, F., Tabibzadeh, K., Kervran, M., Basello, G. P. & Marchesi, G. (2022).** The Decipherment of
    Linear Elamite Writing. Zeitschrift fur Assyriologie 112(1), 11-60. DOI 10.1515/za-2022-0003. Verified.
    A philological decipherment from names in parallel cuneiform texts. No overlap with the method; relevant
    as the recent case where new inscribed objects (silver beakers) decided the matter, the situation (f)
    tries to quantify.

Searched and nothing relevant found: Rongorongo (statistical work by Pozdniakov and by Horley exists; the
2024 radiocarbon study in Scientific Reports is about dating), Cypro-Minoan beyond item 12.

### 2.2 Archaeological context as evidence for the function or meaning of inscriptions

21. **Schoep, I. (2002).** The Administration of Neopalatial Crete: A Critical Assessment of the Linear A
    Tablets and Their Role in the Administrative Process. Minos Supplement 17. Salamanca. Verified (catalogue
    and review in Minos 37); not read.
    Studies findspots, manufacture, epigraphy and structure of the Linear A tablets to reconstruct what they
    were for. Overlap with (a), (b): this is the paper's archaeological evidence base, used for the same
    inferences (document function, entry structure), by argument and tabulation. Difference: no probabilities,
    no test on Linear B of how often such inferences are right.

22. **Hallager, E. (1996).** The Minoan Roundel and Other Sealed Documents in the Neopalatial Linear A
    Administration. Aegaeum 14, 2 vols. Liege and Austin. Verified (catalogue); not read.
    Catalogue and functional analysis of roundels and nodules: which seals go with which inscriptions and
    what procedure that implies. Overlap with (b): seals as evidence for what an inscription records.
    Difference: qualitative; no calibration.

23. **Olivier, J.-P. (1967).** Les scribes de Cnossos. Incunabula Graeca 17. **Palaima, T. G. (1988).** The
    Scribes of Pylos. Incunabula Graeca 87. **Driessen, J. (2000).** The Scribes of the Room of the Chariot
    Tablets at Knossos. Minos Supplement 15. All verified through catalogue records and later citations; not read.
    Identification of scribal hands and their link to findspots and subject matter in the Linear B archives.
    These establish that hand and findspot predict subject in Linear B, which is the fact the paper measures.
    The paper's gain figures for hand and findspot on Linear B restate, as rates, what these works show by
    tabulation. Difference: none of them turns the association into a transferable hit rate.

24. **Bennet, J. (1985).** The Structure of the Linear B Administration at Knossos. American Journal of
    Archaeology 89(2), 231-249. Verified (bibliographic record); not read.
    Reconstructs administrative structure and geography from scribes, findspots and place-name groupings.
    Overlap with (e): the "political units" question asked of Linear B. Difference: no size-reduction test.

25. **Cherry, J. F. (1977).** Investigating the political geography of an early state by multidimensional
    scaling of Linear B tablet data. In J. Bintliff (ed.), Mycenaean Geography, 76-83. Verified only through a
    citation in the Annual of the British School at Athens; not read.
    Multidimensional scaling of place-name co-occurrence in the Knossos tablets to recover geography. Overlap
    with (e): a quantitative attempt at polities from tablet text on the deciphered script. The paper's claim
    that polities are out of reach for Linear A should cite it as the Linear B precedent.

26. **Nakassis, D. (2013).** Individuals and Society in Mycenaean Pylos. Mnemosyne Supplement 358. Brill.
    Verified (reviews in AJA, BMCR, Classical Review); not read.
    Decides when a repeated name is one person, from titles, places and tablet series. Overlap with (a):
    word-class and identity inference from context in the sister archive. Difference: reasoned criteria, not
    a probability model (per the reviews).

27. **Petrakis, V. (2017).** Reconstructing the matrix of the 'Mycenaean' literate administrations. In P. M.
    Steele (ed.), Understanding Relations Between Scripts: The Aegean Writing Systems, 69-92. Oxbow. Verified.
    Compares Linear B administrative practice with Linear A practice at Haghia Triada, Khania and Zakros.
    Relevant to whether Linear B is a fair control for Linear A, the assumption behind (b).

28. **Steele, P. M. & Meissner, T. (2017).** From Linear B to Linear A: the problem of the backward projection
    of sound values. Same volume, ch. 6. Verified (repository record).
    Argues that reading Linear A with Linear B values is legitimate as an approximation. Overlap with (b): the
    philological statement of "sister script as proxy". The paper extends the same move from sound values to
    clue reliabilities and should say so.

29. **Salgarella, E. (2020).** Aegean Linear Script(s): Rethinking the Relationship Between Linear A and
    Linear B. Cambridge University Press. DOI 10.1017/9781108783477. Verified. Also **Salgarella, E. (2025).**
    Writing in Bronze Age Crete: 'Minoan' Linear A. Cambridge Elements. Verified (record).
    Combines palaeographic, epigraphic, linguistic and archaeological evidence to argue that the two scripts
    are one tradition. Supports the sister-archive premise; no quantitative fusion.

30. **Davis, B. (2014).** Minoan Stone Vessels with Linear A Inscriptions. Aegaeum 36. Verified (catalogue,
    BMCR review). And **Davis, B. (2013 [2014]).** Syntax in Linear A: the word-order of the 'libation formula'.
    Kadmos 52, 35-52. Verified (Aegeus listing).
    Object type and findspot (peak sanctuaries, stone vessels) define the religious corpus; affixes and word
    order are argued from statistics over it. Overlap with (a): document kind from object type, then word
    function inside it. Difference: no calibration on a control.

31. **Englund, R. K. (2004).** The state of decipherment of proto-Elamite. In S. D. Houston (ed.), The First
    Writing, 100-149. Cambridge University Press. Verified. And **Nissen, H. J., Damerow, P. & Englund, R. K.
    (1993).** Archaic Bookkeeping. University of Chicago Press. Verified (CDLI listing).
    The Near Eastern model of what the paper attempts: meaning of signs in an undeciphered or barely
    deciphered accounting script worked out from numerical systems, sums, entry structure and comparison with
    the better-understood neighbour (proto-cuneiform). Overlap with (a), (b) in substance: sums that check,
    entry slots, and a sister corpus as guide. Difference: done by hand, without rates or gates. A reviewer
    from Assyriology will see the paper as a formalisation of this practice; cite it as such.

32. **Mukhopadhyay, B. A. (2019).** Interrogating Indus inscriptions to unravel their mechanisms of meaning
    conveyance. Palgrave Communications 5, 73. DOI 10.1057/s41599-019-0274-1. Verified.
    Sorts Indus signs into functional classes from their positions and co-occurrences and from the kinds of
    object and context that carry them, without sound values. Overlap with (a), (b): word (sign) class from
    position plus archaeological context on an undeciphered script. Difference: categorical argument, no
    probabilities, no known-answer control.

33. **Recchia, G. L. & Louwerse, M. M. (2016; online 2015).** Archaeology Through Computational Linguistics:
    Inscription Statistics Predict Excavation Sites of Indus Valley Artifacts. Cognitive Science.
    DOI 10.1111/cogs.12311. Verified (repository record).
    Sign co-occurrence statistics predict the relative locations of Indus sites; checked on objects of known
    findspot, then used to place four sealings of unknown provenance. Overlap with (b), (c): a quantitative
    link between text statistics and findspot on an undeciphered script, validated on known cases before use.
    Direction is the reverse of the paper's (text predicts place), and it is one clue, not a graph.

34. **Barjamovic, G., Chaney, T., Cosar, K. & Hortacsu, A. (2019).** Trade, Merchants, and the Lost Cities of
    the Bronze Age. Quarterly Journal of Economics 134(3), 1455-1503. DOI 10.1093/qje/qjz009. Verified (record
    and abstract; the NBER page refused the fetch).
    A gravity model fitted to city mentions in Old Assyrian tablets estimates where lost cities lay; estimates
    agree with historians' independent proposals. Overlap with (e): recovering political geography from tablet
    text, checked against known answers. Deciphered texts, thousands of tablets.

Unverified in this section (existence likely, page not found today): Tomas, H. (2010), Cretan Hieroglyphic and
Linear A, in E. H. Cline (ed.), The Oxford Handbook of the Bronze Age Aegean; Montecchi, B. (2019), Contare a
Haghia Triada, Incunabula Graeca; Englund, R. K. (1998), Texts from the Late Uruk Period, OBO 160/1; Dahl, J.
(2019), Tablettes et fragments proto-elamites, Textes cuneiformes du Louvre 32; Dahl, Hawkins & Kelley (2018),
Labor Administration in Proto-Elamite Iran (AOAT 440); Kelley, K., Proto-Elamite (Cambridge Elements; the
publication date shown could not be confirmed); Mahadevan et al. (1987), Archaeological Context of Indus
Texts at Mohenjodaro.

### 2.3 Calibration on a known-answer corpus; subsampling a known corpus to the size of an unknown one

35. **Davis, B. (2018).** The Phaistos Disk: A New Way of Viewing the Language Behind the Script. Oxford
    Journal of Archaeology 37(4), 373-410. DOI 10.1111/ojoa.12151. Verified (record; method from the 2026
    article's summary of it).
36. **Davis, B. (2024).** Investigations into the Language(s) Behind Cretan Hieroglyphic and Linear A. In M.
    Civitillo, S. Ferrara & T. Meissner (eds.), Cretan Hieroglyphic, 165-190. Cambridge University Press.
    DOI 10.1017/9781009490122.010 (open access). Verified (record; method from search extracts, body not read).
37. **Davis, B. (2026).** The Undeciphered Aegean Scripts: Linguistic Investigations into the Languages They
    Encode. Cambridge University Press. DOI 10.1017/9781009562331. Verified (contents page read).
38. **Davis, B. (2026).** Syllabotactic Investigation into the Text on the Phaistos Disk. Annual of the British
    School at Athens, First View, published online 2 Dec 2026. DOI 10.1017/S0068245426100446. Verified (HTML
    read in part).
    Items 35-38 are one method. Two scripts are compared by how often sign pairs inside words of one are
    attested in the other, for signs of like shape; significance comes from a million random rematchings. The
    method is checked first on deciphered material: Cypriot Syllabic is treated as if undeciphered and scored
    against Linear B (same language, should pass) and Linear A (different language, should fail), and the
    control text is chosen to be about as large as the undeciphered target. **This is the closest prior work to
    (b), (c) and (e) inside Aegean studies**: a known-answer control on a deciphered sister script, with a
    positive and a negative case, sized to the undeciphered text, before the method is trusted. It is twelve
    days old in its latest form and the paper does not cite it. Difference: one linguistic statistic and one
    question (same language or not); the control gives a pass or fail, not a hit rate that becomes a weight;
    no archaeological clues; no curve over corpus sizes; no replay. The project's own notes already record
    that Davis's 2026 chapter 4 has not been read; that gap must be closed.

39. **Sproat, R. (2014).** A statistical comparison of written language and nonlinguistic symbol systems.
    Language 90(2), 457-481. DOI 10.1353/lan.2014.0031. Verified.
    Runs the statistics proposed for the Indus and Pictish material over a larger set of known linguistic and
    non-linguistic corpora and finds that none separates the two as published; concludes that such claims need
    outside support such as archaeology. Overlap with (c): a published known-answer test of a field's
    statistics, with the failures reported. Also the standard reference for corpus-size effects on such
    measures. Difference: tests "is it writing?", not per-clue reliabilities.

40. **Lee, R., Jonathan, P. & Ziman, P. (2010).** Pictish symbols revealed as a written language through
    application of Shannon entropy. Proceedings of the Royal Society A 466(2121), 2545-2560.
    DOI 10.1098/rspa.2010.0041. Verified.
    Builds a classifier of symbol systems meant for corpora of a few hundred to a few thousand symbols,
    trained on known systems, with a correction for small samples. Overlap with (b), (e): calibration on known
    corpora with explicit attention to the small size of the unknown one. Difference: the method was shown
    unreliable by Sproat; no per-clue rates.

41. **Barber, E. J. W. (1974).** Archaeological Decipherment: A Handbook. Princeton University Press. Verified
    (catalogue). Content second-hand only: an account relayed on Language Log says the book gives a way to
    compute how much text a script needs before a decipherment can be proven or disproven. If that is right,
    it is the earliest statement of the question behind (e) and must be read and cited. Not read.

42. **Packard, D. W. (1974).** Minoan Linear A. University of California Press. Verified (catalogue). Content
    from a secondary description only: positional frequencies of signs in Linear A compared with Linear B. The
    recollection that Packard also compared the standard sign values against scrambled control assignments
    could **not** be confirmed today and is flagged unverified; if true, it is a 1974 precedent for a
    known-answer control between the two scripts and must be credited.

43. **Kessler, B. (2001).** The Significance of Word Lists. CSLI Publications. Verified (publisher page,
    review). And **Ringe, D. (1992).** On calculating the factor of chance in language comparison. Transactions
    of the American Philosophical Society 82(1). Verified (record).
    Permutation tests for whether two word lists show more correspondences than chance, tried on language
    pairs of known relationship. Overlap with (e) for the language-family question: known-answer calibration
    of a relatedness test on short lists.

44. **Wang, D. & Eisner, J. (2017).** Fine-Grained Prediction of Syntactic Typology: Discovering Latent
    Structure with Supervised Learning. TACL 5, 147-161. DOI 10.1162/tacl_a_00052. Verified.
    Learns, from many known and synthetic languages, to predict the word-order type of an unseen language from
    tag sequences alone. Overlap with (b), (e) for the grammar-type question: reliabilities learned where the
    answer is known and applied where it is not. Difference: needs tagged text; no corpus-size curve in the
    abstract.

45. **Kann, A. (2024).** Massively Multilingual Token-Based Typology Using the Parallel Bible Corpus.
    LREC-COLING 2024, 11070-11079. https://aclanthology.org/2024.lrec-main.965/ . Verified (abstract read).
    Checks how stable corpus-derived word-order statistics are across translations and against typological
    databases. No subsampling by size appears in the abstract.

Not found: any study that cuts Linear B (or another deciphered archive) down to the size of Linear A and
reports how often a method still gets the right answer. No "power analysis" for linguistic typology on
corpora of a few thousand tokens was found either; the search for it was three queries and is not exhaustive.

### 2.4 Probabilistic evidence fusion in archaeology and epigraphy

46. **Assael, Y., Sommerschield, T., Shillingford, B., et al. (2022).** Restoring and attributing ancient texts
    using deep neural networks. Nature 603, 280-283. DOI 10.1038/s41586-022-04448-z. Verified. The 2025
    successor for Latin (Aeneas, Nature) was confirmed only through the developers' and Oxford's announcements.
    One network restores Greek inscriptions and predicts their place and date. Overlap with (a): text joined
    to geography and chronology in one model. Difference: a known language with about 180,000 training
    inscriptions; place and date are outputs to predict, not evidence about meaning; no calibrated per-clue
    weights.

47. **Vos, D., Stafford, R., Jenkins, E. L. & Garrard, A. (2021).** A model based on Bayesian confirmation and
    machine learning algorithms to aid archaeological interpretation by integrating incompatible data. PLoS
    ONE 16(3), e0248261. DOI 10.1371/journal.pone.0248261. Verified (full text read in part).
    Combines soil chemistry and phytolith evidence about what a floor area was used for; **each line of
    evidence is weighted by the share of cases its classifier got right**. Overlap with (b): this is the "one
    currency = measured hit rate" idea, published in archaeology. Differences, which matter: the rates are
    measured on the study's own samples against the excavators' labels, not on an independent known-answer
    corpus; there is no validation site; the lines of evidence are treated as independent; no texts. A
    reviewer in archaeological science may name this paper for (b).

Background only: Bayesian predictive site modelling and Dempster-Shafer combination exist in archaeology
(conference papers seen in search results, not verified); a 2023 handbook chapter by Otarola-Castillo,
Torquato & Buck reviews Bayesian methods in archaeology (seen as an accepted manuscript, not verified).

Not found: a Bayesian network, factor graph or other probabilistic graphical model that fuses the text of an
inscription with its findspot, hand, seal or object type to classify the inscription or its words, for any
script, deciphered or not.

### 2.5 Weak supervision, noisy-label aggregation, power likelihoods

48. **Dawid, A. P. & Skene, A. M. (1979).** Maximum Likelihood Estimation of Observer Error-Rates Using the EM
    Algorithm. Applied Statistics (JRSS C) 28(1), 20-28. DOI 10.2307/2346806. Verified. Already cited.
    Estimates each rater's error rates and the true labels together. This is the origin of "weight a source by
    how often it is right".

49. **Ratner, A., De Sa, C., Wu, S., Selsam, D. & Re, C. (2016).** Data Programming: Creating Large Training
    Sets, Quickly. NeurIPS 29, 3567-3575. Verified. **Ratner, A., Bach, S. H., Ehrenberg, H., Fries, J., Wu, S.
    & Re, C. (2017).** Snorkel: Rapid Training Data Creation with Weak Supervision. PVLDB 11(3), 269-282.
    DOI 10.14778/3157794.3157797. Verified.
    Hand-written labelling rules that may abstain; a generative model learns each rule's accuracy (and, in
    later versions, correlations between rules) and combines them into probabilistic labels. **Answer to the
    question in the brief: yes, (b) is data programming in structure.** Each clue is a labelling function,
    its strength is its accuracy, and the factor graph is the label model. The one structural difference is
    where the accuracies come from: data programming estimates them without labels from agreement among rules
    on the target data; the paper measures them with labels on a different, deciphered corpus and transfers
    them. That is supervised estimation on a source domain, which is simpler, not newer. No application of
    data programming or Dawid-Skene to any ancient script was found (one query; absence is weakly supported).

50. **Ramos, D. & Gonzalez-Rodriguez, J. (2013).** Reliable support: Measuring calibration of likelihood
    ratios. Forensic Science International 230, 156-169. DOI 10.1016/j.forsciint.2013.04.014. Verified
    (bibliographic record through later papers). Related and seen in the same search: Hannig & Iyer (2022),
    JRSS A 185, 267-301, on testing calibration with ground-truth data (record seen, not opened).
    Forensic science reports the strength of a clue as a likelihood ratio and checks on cases of known truth
    that ratios of a given size are right as often as they claim. Overlap with (b): the same definition of
    strength, with the same known-answer check, in another evidence-weighing discipline.

51. **Kohavi, R. & John, G. H. (1997).** Wrappers for feature subset selection. Artificial Intelligence 97,
    273-324. Verified. **Guyon, I. & Elisseeff, A. (2003).** An Introduction to Variable and Feature Selection.
    JMLR 3, 1157-1182. Verified.
    A feature is kept only if it improves held-out performance of the model that will use it. This is (c).

52. **Varin, C., Reid, N. & Firth, D. (2011).** An overview of composite likelihood methods. Statistica Sinica
    21, 5-42. Verified.
    Products of marginal or conditional likelihoods over dependent observations, and the adjustments needed
    because the product overstates the information. This is the statistical home of (d).

53. **Bissiri, P. G., Holmes, C. C. & Walker, S. G. (2016).** A general framework for updating belief
    distributions. JRSS B 78(5), 1103-1130. Verified. Already cited. **Holmes, C. C. & Walker, S. G. (2017).**
    Assigning a value to a power likelihood in a general Bayesian model. Biometrika 104(2), 497-503. Verified.
    **Grunwald, P. & van Ommen, T. (2017).** Inconsistency of Bayesian inference for misspecified linear
    models, and a proposal for repairing it. Bayesian Analysis 12(4), 1069-1103. Verified. Already cited.
    Likelihood raised to a power, with data-driven choice of the power. Holmes & Walker is the specific
    precedent for choosing the exponent and is not yet cited.

54. **Ibrahim, J. G. & Chen, M.-H. (2000).** Power prior distributions for regression models. Statistical
    Science 15(1), 46-60. DOI 10.1214/ss/1009212673. Verified.
    The likelihood of an earlier data set is raised to a power between zero and one to set how much it
    informs the analysis of a new one. Overlap with (b), (d): a formal device for borrowing from a historical
    corpus at a discount. The paper's "shrink toward the anchors" and its fitted exponent sit close to this.

Unverified here (classic, page not opened today): Good, I. J. (1950), Probability and the Weighing of
Evidence; Taroni, Aitken, Garbolino & Biedermann, Bayesian Networks and Probabilistic Inference in Forensic
Science (Wiley).

### 2.6 Value of information; leave-one-out analyses of a single inscription

55. **Koh, P. W. & Liang, P. (2017).** Understanding Black-box Predictions via Influence Functions. ICML 2017,
    PMLR 70, 1885-1894. Verified.
    Estimates how a model's predictions would change if one training point were removed. This is (f) in
    general form.

56. **Ghorbani, A. & Zou, J. (2019).** Data Shapley: Equitable Valuation of Data for Machine Learning. ICML
    2019, PMLR 97, 2242-2251. Verified.
    Assigns each datum a value by its average marginal contribution to model performance. "What is one tablet
    worth" is a data-valuation question; this is the reference a machine-learning reviewer will name.

Not found: any leave-one-out, jackknife, influence or value-of-information analysis of single inscriptions in
decipherment, epigraphy or Aegean studies (two queries). Desset et al. 2022 (item 20) is the narrative case.
Unverified classic: Cook, R. D. (1977), Detection of influential observation in linear regression,
Technometrics.

### 2.7 Unreviewed, not citable as prior work

Listed so that they are not mistaken for peer-reviewed precedent, and so the overlap is known.

- Corazza, M. (2023). PhD thesis, University of Bologna (Linear A fractions by constraint programming;
  Cypro-Minoan). The reviewed versions are items 11 and 12.
- Born, L. (2023). Applications of Natural Language Processing to Archaeological Decipherment: A Survey of
  Proto-Elamite. PhD thesis, Simon Fraser University. Reviewed versions are items 14-16.
- Kelley, K. (2018). Gender, age, and labour organization in the earliest texts from Mesopotamia and Iran.
  DPhil thesis, Oxford.
- Manoj, P. & Perono Cacciafoco, F. (2024). Minoan and the Machines: Computational Approaches to the
  Decipherment of Linear A. A literature review in a Craiova university journal; review status not established.
- Ferrara, S. & Tamburini, F. (2022). Advanced techniques for the decipherment of ancient scripts. Lingue e
  linguaggio. Probably peer-reviewed, but no page for it was found today: unverified.
- Younger, J. G. Linear A texts and commentary (website). The source of many word-class labels in use;
  self-published.
- Caveney, G. (2022). A claimed Indo-Aryan reading of Linear A that mentions a "control group" test; seen on a
  journal-hosting page, not read; not a methods precedent.
- An arXiv preprint of 2026 on an Indus corpus across 52 sites (arXiv 2604.17828), and the arXiv revision of
  item 16 (arXiv 2502.00090).
- A non-academic web page reporting a preliminary "name detector" for Linear A lists checked against known
  names. Not citable; noted because it is the only thing found that classifies Linear A words by machine.

---

## 3. What the paper must cite and credit

Already cited and correct: Dawid & Skene 1979; Bissiri et al. 2016; Grunwald & van Ommen 2017; the factor
graph and constrained-model references.

Must add, with what each is credited for:

1. **Davis 2018; Davis 2024; Davis 2026 (book and ABSA article).** The known-answer control on a deciphered
   Aegean script, with positive and negative cases and a control text sized like the undeciphered one. The
   paper's calibration is an extension of this design from one statistic to many clues and from pass/fail to
   rates. Say so in the introduction, not only in related work.
2. **Ratner et al. 2016 (and 2017).** State that the "one currency" construction is the label model of data
   programming with accuracies measured on a labelled source corpus instead of inferred from agreement.
3. **Sproat 2014 (with Lee et al. 2010 and Rao et al. 2009 as the tested claims).** Known-answer testing of
   statistics for undeciphered systems, failures reported; corpus-size sensitivity.
4. **Born et al. 2019, 2022, 2023.** Probabilistic models of document type, entry structure and sign function
   on an undeciphered accounting corpus. The nearest computational neighbour of (a).
5. **Schoep 2002; Hallager 1996; Olivier 1967; Palaima 1988; Driessen 2000; Bennet 1985.** The archaeological
   and palaeographic work that established the associations the paper measures. The Linear B gains for hand
   and findspot are a quantification of their findings and should be worded that way.
6. **Englund 2004; Nissen, Damerow & Englund 1993.** The proto-cuneiform and proto-Elamite practice of reading
   meaning from sums, entry slots and a better-understood sister corpus.
7. **Corazza et al. 2021.** The Linear A precedent for fusing constraint, palaeographic and comparative
   evidence about sign meaning.
8. **Ravi & Knight 2008; Barber 1974 (after reading it).** Accuracy against amount of text; how much text a
   decipherment needs. Credit for the question behind (e).
9. **Luo et al. 2021; Hauer & Kondrak 2016; Kessler 2001.** Language-family tests validated on known languages,
   including a published negative for an undeciphered script (Iberian and Basque).
10. **Holmes & Walker 2017; Varin, Reid & Firth 2011; Ibrahim & Chen 2000.** The exponent in (d) and the
    borrowing-at-a-discount idea.
11. **Kohavi & John 1997 or Guyon & Elisseeff 2003.** The gate in (c) as wrapper selection.
12. **Koh & Liang 2017; Ghorbani & Zou 2019.** The replay tool in (f) as leave-one-out influence and data
    valuation.
13. **Vos et al. 2021.** Evidence lines weighted by classification success rate in archaeology.
14. **Steele & Meissner 2017; Salgarella 2020; Petrakis 2017.** The philological case for and limits of
    treating Linear B as a proxy for Linear A.
15. **Cherry 1977; Barjamovic et al. 2019.** Political geography from tablet text where the script is read.
16. **Assael et al. 2022; Braovic et al. 2024; Sommerschield et al. 2023.** Field context and surveys.
17. **Mukhopadhyay 2019; Recchia & Louwerse 2016; Yadav et al. 2010.** Context and sign function on the Indus
    material, including the explicit statement that context was left out for lack of data.

Wording to change in the paper. The abstract says the two kinds of evidence "are rarely combined, and when
they are, nobody can say how much the combination is worth". Schoep, Hallager, Englund and Mukhopadhyay
combine them as a matter of course; what is missing in that literature is a measured rate. The sentence
should claim only the second half.

---

## 4. What remains new, stated as narrowly as the evidence allows

Subject to the limits in section 5 (surveys and several books not read in full), the search found no prior
work that does the following. Each line is the narrowest defensible form.

1. **Transfer of measured per-clue reliabilities across a script pair.** For a list of clues about an
   undeciphered accounting script, measuring on the deciphered sister archive, cut to the undeciphered
   archive's size, how often each clue is right, and using those rates as the factor strengths. Davis sizes a
   control and tests one statistic; data programming weights rules by accuracy; nobody was found doing both
   together for a script.
2. **Archaeological clues put through the same known-answer test as textual ones.** Findspot, hand, seal,
   object type and neighbouring finds scored for how much each improves recovery of a known answer in Linear
   B, on the same scale as list position and checked sums. The associations are known (Olivier, Palaima,
   Driessen, Hallager); their rates as predictors, and a side-by-side comparison with textual clues, were not
   found.
3. **Reported failures of specific clue transfers** between the two scripts (the gate results), as opposed to
   failures of "is it language?" statistics (Sproat).
4. **A dependence exponent fitted on the deciphered archive and applied to the undeciphered one.** The
   technique is standard; this placement of the fit was not found.
5. **An answerability map across several kinds of question** for one undeciphered script, each cell a
   recovery rate on the sister script at multiples of the target size. Single curves and single controls
   exist; the map does not appear to.
6. **A leave-one-object replay for an epigraphic corpus**, with the measured size of the change on held-out
   tablets. Standard as a technique; not found applied to inscriptions.

What is not new and should not be claimed: the factor graph formalism; weighting sources by accuracy;
tempered likelihoods; feature gating on held-out data; leave-one-out influence; using a deciphered script as
a check on a method for an undeciphered one; the facts that Linear B hands and findspots predict subject
matter; the idea that corpus size limits what can be decided.

The safest one-sentence claim: the paper assembles known statistical parts into a calibrated procedure, and
its contribution is the calibration source (a size-matched deciphered sister archive), its extension to
archaeological clues, and the resulting list of what does and does not pass.

---

## 5. Search log (all on 14 Dec 2026)

Tools: a general web search (US results only) and page fetches of HTML landing pages. No personal or
project-identifying terms were used in any query.

### Queries run, in order

1. Luo Cao Barzilay 2019 "Neural Decipherment via Minimum-Cost Flow: from Ugaritic to Linear B" ACL Anthology
2. Bayesian network archaeological context inscription function classification findspot probabilistic model epigraphy
3. weak supervision data programming labeling functions ancient script cuneiform OR hieroglyph OR "Linear B" Snorkel
4. decipherment "known script" control subsample corpus size "how much text" needed undeciphered script statistical test deciphered script benchmark
5. Luo Hartmann Santus Barzilay Cao 2021 "Deciphering Undersegmented Ancient Scripts Using Phonetic Prior" TACL
6. Born Kelley Monroe Sarkar Proto-Elamite computational sign clustering "Disambiguating Numeral Sequences" OR "Sign clustering and topic extraction in Proto-Elamite"
7. Corazza Tamburini Valerio Ferrara "Unsupervised deep learning supports reclassification of Bronze age cypriot writing system" PLOS ONE
8. Corazza Ferrara Montecchi Tamburini Valerio "The mathematical values of fraction signs in the Linear A script" Journal of Archaeological Science
9. Braovic Krstinic Stula Ivanda "A Systematic Review of Computational Approaches to Deciphering Bronze Age Aegean and Cypriot Scripts" Computational Linguistics 2024
10. "Minoan and the Machines" computational approaches decipherment Linear A
11. Born Monroe Kelley Sarkar EMNLP 2022 proto-Elamite header signs document structure; "Disambiguating Numeral Sequences to Decipher Ancient Accounting Corpora"
12. Assael Sommerschield Shillingford et al. 2022 "Restoring and attributing ancient texts using deep neural networks" Nature Ithaca; 2025 "Aeneas" Nature contextualizing inscriptions
13. Rao Yadav Vahia Joglekar Adhikari Mahadevan 2009 "Entropic evidence for linguistic structure in the Indus script" Science; "A Markov model of the Indus script" PNAS
14. Indus script inscriptions archaeological context statistical analysis findspot object type sign distribution Mohenjo-daro quantitative "context" seals tablets function
15. Recchia Louwerse "Archaeology Through Computational Linguistics: Inscription Statistics Predict Excavation Sites of Indus Valley Artifacts" Cognitive Science
16. Lee Jonathan Ziman 2010 "Pictish symbols revealed as a written language through application of Shannon entropy" Proceedings Royal Society A small corpus size
17. Sproat 2014 "A statistical comparison of written language and nonlinguistic symbol systems" Language 90
18. Packard 1974 "Minoan Linear A" University of California Press Linear B control test phonetic values random decipherments
19. Steele Meissner 2017 "From Linear B to Linear A: The problem of the backward projection of sound values" Understanding Relations Between Scripts Oxbow
20. Tamburini 2025 "On automatic decipherment of lost ancient scripts relying on combinatorial optimisation and coupled simulated annealing" Frontiers in Artificial Intelligence
21. Cherry 1977 "Investigating the political geography of an early state by multidimensional scaling of Linear B tablet data" Mycenaean Geography
22. Barjamovic Chaney Cosar Hortacsu 2019 "Trade, Merchants, and the Lost Cities of the Bronze Age" Quarterly Journal of Economics
23. Packard "Minoan Linear A" 1974 review "control" deciphered randomly assigned values test homomorphic signs Linear B names Linear A statistical
24. Davis Brent 2014 "Minoan Stone Vessels with Linear A Inscriptions" Aegaeum 36 word order libation formula statistical
25. Davis "Syllabotactic analysis" Linear A Cretan Hieroglyphic Phaistos Disc same language statistical Kadmos OR "Oxford Journal of Archaeology"
26. Schoep 2002 "The Administration of Neopalatial Crete: A Critical Assessment of the Linear A Tablets and Their Role in the Administrative Process" Minos Supplement 17
27. Nakassis 2013 "Individuals and Society in Mycenaean Pylos" Brill prosopography probability identification same name
28. Bennet 1985 "The Structure of the Linear B Administration at Knossos" American Journal of Archaeology 89 scribes findspots place-names
29. Born Monroe Kelley Sarkar "Sequence Models for Document Structure Identification in an Undeciphered Script" EMNLP 2022
30. Kelley Born Monroe Sarkar proto-Elamite "On newly proposed" OR "Image-aware" sign values computational journal article Dahl proto-Elamite tablet context
31. Davis "Investigations into the Languages behind Cretan Hieroglyphic and Linear A" Cambridge University Press chapter 8 Cypriot Syllabic treated as undeciphered control
32. Caveney 2022 Linear A "control group" Linear B phonetic values test
33. Davis 2018 "The Phaistos Disk: A New Way of Viewing the Language Behind the Script" Oxford Journal of Archaeology 37 DOI
34. Barber 1974 "Archaeological Decipherment: A Handbook" Princeton University Press amount of text needed decipherment
35. unicity distance undeciphered script "amount of text" required decipherment Shannon Mackay 1965 "On the Type-Fount of the Phaistos Disc" sign count estimate corpus size
36. Bayesian network OR "Dempster-Shafer" archaeology evidence fusion interpretation function of artefact OR building OR inscription classification peer-reviewed Journal of Archaeological Science
37. "Linear A" machine learning classify words personal names toponyms transaction terms tablet context probabilistic model
38. cuneiform tablets machine learning provenance metadata genre classification archival context probabilistic "Old Babylonian" OR "Ur III" findspot text classification
39. "value of information" OR "leave-one-out" new inscription contribution decipherment OR epigraphy "one more" tablet how much would new text change inference
40. how much corpus needed to infer word order typology "corpus size" subsampling reliability basic word order small corpus languages study
41. Desset Tabibzadeh Kervran Basello Marchesi 2022 "The Decipherment of Linear Elamite Writing" Zeitschrift fur Assyriologie
42. Ferrara Tamburini 2022 "Advanced techniques for the decipherment of ancient scripts" Lingue e linguaggio; Sommerschield et al. 2023 "Machine Learning for Ancient Languages: A Survey" Computational Linguistics
43. Snyder Barzilay Knight 2010 "A Statistical Model for Lost Language Decipherment" ACL P10-1107; Berg-Kirkpatrick Klein 2011 "Simple Effective Decipherment via Combinatorial Optimization" EMNLP D11-1029
44. Knight Yamada 1999 "A Computational Approach to Deciphering Unknown Scripts" ACL workshop; Knight Megyesi Schaefer 2011 "The Copiale Cipher"; Ravi Knight 2011 "Deciphering Foreign Language" ACL
45. "Linear B" corpus downsampled OR subsampled OR "reduced to the size" "Linear A" comparison same size statistical test would method work
46. Ratner De Sa Wu Selsam Re 2016 "Data Programming: Creating Large Training Sets, Quickly" NeurIPS; Dawid Skene 1979 "Maximum likelihood estimation of observer error-rates using the EM algorithm" Applied Statistics
47. Varin Reid Firth 2011 "An overview of composite likelihood methods" Statistica Sinica; Holmes Walker 2017 "Assigning a value to a power likelihood in a general Bayesian model" Biometrika
48. Bissiri Holmes Walker 2016 "A general framework for updating belief distributions" JRSS B; Grunwald van Ommen 2017 "Inconsistency of Bayesian inference for misspecified linear models" Bayesian Analysis SafeBayes
49. Koh Liang 2017 "Understanding Black-box Predictions via Influence Functions" ICML; Ghorbani Zou 2019 "Data Shapley: Equitable Valuation of Data for Machine Learning" ICML PMLR
50. Taroni Aitken Garbolino Biedermann "Bayesian Networks and Probabilistic Inference in Forensic Science" Wiley; Good 1950 "Probability and the Weighing of Evidence" weight of evidence likelihood ratio combining items
51. Hallager 1996 "The Minoan Roundel and Other Sealed Documents in the Neopalatial Linear A Administration" Aegaeum 14
52. Palaima 1988 "The Scribes of Pylos" Incunabula Graeca 87; Olivier 1967 "Les scribes de Cnossos" Incunabula Graeca 17; Driessen 2000 "The Scribes of the Room of the Chariot Tablets at Knossos" Minos Supplement 15
53. "Linear A" Bayesian OR "graphical model" OR "factor graph" OR "probabilistic model" sign values OR word classes undeciphered Minoan peer-reviewed 2022..2026
54. Hauer Kondrak 2016 "Decoding Anagrammed Texts Written in an Unknown Language and Script" TACL Voynich language identification tested known languages
55. Ravi Knight 2008 "Attacking Decipherment Problems Optimally with Low-Order N-gram Models" EMNLP accuracy versus cipher length
56. forensic likelihood ratio calibration reference database known ground truth Ramos Gonzalez-Rodriguez 2013 "Reliable support: Measuring calibration of likelihood ratios" Forensic Science International
57. Kessler 2001 "The Significance of Word Lists" CSLI permutation test language relatedness; Ringe 1992 "On calculating the factor of chance in language comparison"
58. Salgarella 2020 "Aegean Linear Script(s): Rethinking the Relationship Between Linear A and Linear B" Cambridge University Press DOI; Tomas 2010 "Cretan Hieroglyphic and Linear A" Oxford Handbook of the Bronze Age Aegean
59. Englund 1998 "Texts from the Late Uruk Period" OBO 160/1; Nissen Damerow Englund 1993 "Archaic Bookkeeping" University of Chicago Press; Dahl 2019 "Tablettes et fragments proto-elamites" Louvre
60. Davis 2026 "Syllabotactic investigation into the text on the Phaistos Disk" Annual of the British School at Athens DOI
61. Cambridge Elements 9781009520041 Linear A Minoan; Cambridge 9781009562348 Minoan language morphology statistics-based analysis author title
62. Dawid Skene 1979 "Maximum Likelihood Estimation of Observer Error-Rates Using the EM Algorithm" Journal of the Royal Statistical Society Series C 28 20-28 doi 10.2307/2346806
63. Ghorbani Zou "Data Shapley: Equitable Valuation of Data for Machine Learning" proceedings.mlr.press v97; Cook 1977 "Detection of influential observation in linear regression" Technometrics
64. Mukhopadhyay 2019 "Interrogating Indus inscriptions to unravel their mechanisms of meaning conveyance" Palgrave Communications; Yadav et al. 2010 "Statistical Analysis of the Indus Script Using n-Grams" PLoS ONE; Rao et al. 2009 "A Markov model of the Indus script" PNAS 106
65. Petrakis 2017 "Reconstructing the matrix of the 'Mycenaean' literate administrations"; Montecchi 2019 "Contare a Haghia Triada" Incunabula Graeca
66. Bayesian network archaeology interpretation "Bayesian belief network" OR "Bayesian network" artefact function OR site function inference multiple lines of evidence journal article
67. Tomas "Cretan Hieroglyphic and Linear A" Oxford Handbook of the Bronze Age Aegean Cline 2010 pages 340-355
68. rongorongo statistical analysis corpus Pozdniakov; Ferrara et al. 2024 rongorongo radiocarbon Scientific Reports
69. Kelley Kathryn proto-Elamite "administrative" tablets context households labour peer-reviewed article OR book 2018..2025; Englund 2004 "The state of decipherment of proto-Elamite" The First Writing Cambridge
70. typological feature inference from small text sample minimum corpus size accuracy "low-resource" word order OR morphological type prediction learning curve number of sentences
71. Englund "The state of decipherment of proto-Elamite" in Houston "The First Writing: Script Invention as History and Process" Cambridge 2004 pp. 100-149
72. Mukhopadhyay "Interrogating Indus inscriptions to unravel their mechanisms of meaning conveyance" Palgrave Communications 5, 73 (2019)
73. Helena Tomas "Cretan Hieroglyphic and Linear A" chapter 25 Oxford Handbook of the Bronze Age Aegean
74. Wang Eisner 2017 "Fine-Grained Prediction of Syntactic Typology: Discovering Latent Structure with Supervised Learning" TACL 5 147-161
75. jackknife OR "leave-one-out" inscriptions sensitivity "single inscription" OR "single tablet" influence statistical conclusion undeciphered script OR epigraphy corpus analysis
76. Kohavi John 1997 "Wrappers for feature subset selection" Artificial Intelligence 97; Guyon Elisseeff 2003 "An Introduction to Variable and Feature Selection" JMLR 3
77. Ibrahim Chen 2000 "Power prior distributions for regression models" Statistical Science 15 46-60 historical data discounting parameter
78. Ratner Bach Ehrenberg Fries Wu Re 2017 "Snorkel: Rapid Training Data Creation with Weak Supervision" PVLDB 11(3) 269-282
79. aclanthology 2020.lrec-1.311 Linear B OR "Linear A" dataset title authors
80. Nepal Perono Cacciafoco 2024 "Minoan Cryptanalysis ..." Information 15(2) 73

### Pages fetched

- Wikipedia, Linear A (first 100,000 characters; the reference list was not reached).
- ACL Anthology pages for Luo et al. 2021, Zadworny & Gordin 2025, Kann 2024.
- Frontiers full text of Tamburini 2025 (first 100,000 characters).
- Cambridge Core: book page of Cretan Hieroglyphic (2024); chapter 8 landing page (no HTML body); book page
  of Davis, The Undeciphered Aegean Scripts (2026); HTML of Davis's 2026 ABSA article (first 100,000 of about
  249,000 characters, so the later sections were not read).
- PubMed Central full text of Vos et al. 2021 (first 100,000 characters).
- University of Texas scripts blog entry on Davis 2018 (no method detail).

### What could not be searched or read

- **Full texts in PDF.** By instruction no PDFs were opened. This leaves unread: the Braovic et al. 2024 and
  Sommerschield et al. 2023 surveys; Davis's 2024 chapter and 2018 article; all ACL papers beyond their
  abstract pages; Corazza et al. 2021. Descriptions of these rest on abstracts and search extracts.
- **One accidental file save.** The first fetch of the Braovic et al. survey was sent to a PDF address; the
  fetch tool returned nothing readable and stored the PDF in its own session cache
  (/Users/ncorrell/.claude/projects/-Users-ncorrell-Downloads/06757490-6832-4fd1-ac84-636369089c4d/tool-results/webfetch-1797268449938-z0euh4.pdf).
  It was not opened and no PDF address was fetched afterwards. It can be deleted.
- **Books not online:** Packard 1974, Barber 1974, Schoep 2002, Hallager 1996, Olivier 1967, Palaima 1988,
  Driessen 2000, Nakassis 2013, Davis 2014, Kessler 2001, Cherry 1977. Existence checked through catalogues
  and reviews; contents not read. Packard and Barber matter most: each may hold an early version of (b) or (e).
- **Blocked:** the NBER page for Barjamovic et al. returned 403. The QJE article is behind a paywall.
- **Not queried at all:** Google Scholar, JSTOR, Scopus, Web of Science, L'Annee philologique, the Nestor
  bibliography of Aegean prehistory, and the tables of contents of Minos, Kadmos, SMEA and Pasiphae. A
  librarian-grade search of Nestor for "statistical" and "quantitative" work on Linear A is still owed.
- **Languages.** Queries were in English. French, Italian, German, Greek and Spanish work on Linear A
  administration (Godart, Montecchi, Del Freo, Duhoux, Perna, Militello) is under-represented.
- **Thin coverage.** Literature 6 (value of information) had two targeted queries; literature 3's typology
  "power analysis" had three; weak supervision applied to ancient scripts had one. "Not found" in those rows
  means "not found in a short search".
- **Search engine limits.** Results were US-only and each query returned about ten links.

### Follow-ups owed before submission

1. Read Davis 2018 and Davis 2026 (book chapters 4 and 6-7; ABSA article in full) and state the difference
   from (b) and (e) in the paper's own words.
2. Read the Linear A section of Braovic et al. 2024.
3. Check Packard 1974 for a scrambled-values control and Barber 1974 for the text-quantity criterion.
4. Search the Nestor bibliography and Google Scholar for "Linear A" with "Bayesian", "probabilistic",
   "cross-validation", "control", "Linear B" plus "sample size".
5. Verify the items marked unverified, or drop them.
