# Computational decipherment that combines linguistic statistics with prior knowledge: how each method encodes its priors and constraints

Scope note: All sources below are peer-reviewed. That covers ACL/EMNLP/COLING main conference and workshop proceedings, TACL, Computational Linguistics, and Journal of Archaeological Science. The one exception is Englund (2004), a chapter in an edited academic volume (Cambridge UP). Numbers are taken directly from the PDFs (text extracted locally from the ACL Anthology, JAS and CDLI copies). An arXiv v2 of Born et al. (2023) exists; it is not used here except to note that it exists.

Full citations (used throughout):
- [KY99] Knight, K. & Yamada, K. (1999). A computational approach to deciphering unknown scripts. *Proc. ACL Workshop on Unsupervised Learning in Natural Language Processing*, pp. 37ff. https://aclanthology.org/W99-0906/
- [KNRY06] Knight, K., Nair, A., Rathod, N. & Yamada, K. (2006). Unsupervised analysis for decipherment problems. *Proc. COLING/ACL 2006 Main Conference Poster Sessions*, pp. 499–506. https://aclanthology.org/P06-2065/
- [RK08] Ravi, S. & Knight, K. (2008). Attacking decipherment problems optimally with low-order n-gram models. *Proc. EMNLP 2008*, pp. 812–819. https://aclanthology.org/D08-1085/
- [SBK10] Snyder, B., Barzilay, R. & Knight, K. (2010). A statistical model for lost language decipherment. *Proc. ACL 2010*, pp. 1048–1057. https://aclanthology.org/P10-1107/
- [BKK11] Berg-Kirkpatrick, T. & Klein, D. (2011). Simple effective decipherment via combinatorial optimization. *Proc. EMNLP 2011*, pp. 313–321. https://aclanthology.org/D11-1029/
- [RK11] Ravi, S. & Knight, K. (2011). Bayesian inference for Zodiac and other homophonic ciphers. *Proc. ACL 2011*, pp. 239–247. https://aclanthology.org/P11-1025/
- [KMS11] Knight, K., Megyesi, B. & Schaefer, C. (2011). The Copiale cipher. *Proc. 4th Workshop on Building and Using Comparable Corpora (BUCC), ACL*, pp. 2–9. https://aclanthology.org/W11-1202/
- [LCB19] Luo, J., Cao, Y. & Barzilay, R. (2019). Neural decipherment via minimum-cost flow: from Ugaritic to Linear B. *Proc. ACL 2019*, pp. 3146–3155. https://aclanthology.org/P19-1303/
- [LHSBC21] Luo, J., Hartmann, F., Santus, E., Barzilay, R. & Cao, Y. (2021). Deciphering undersegmented ancient scripts using phonetic prior. *TACL* 9: 69–81. doi:10.1162/tacl_a_00354. https://aclanthology.org/2021.tacl-1.5/
- [BKKCS19] Born, L., Kelley, K., Kambhatla, N., Chen, C. & Sarkar, A. (2019). Sign clustering and topic extraction in Proto-Elamite. *Proc. 3rd Joint SIGHUM Workshop (LaTeCH-CLfL), ACL*, pp. 122–132. https://aclanthology.org/W19-2516/
- [BMKS23] Born, L., Monroe, M. W., Kelley, K. & Sarkar, A. (2023). Disambiguating numeral sequences to decipher ancient accounting corpora. *Proc. Workshop on Computation and Written Language (CAWL 2023), ACL*, pp. 71–81. https://aclanthology.org/2023.cawl-1.9/
- [CFMTV21] Corazza, M., Ferrara, S., Montecchi, B., Tamburini, F. & Valério, M. (2021). The mathematical values of fraction signs in the Linear A script: a computational, statistical and typological approach. *Journal of Archaeological Science* 125: 105214. https://doi.org/10.1016/j.jas.2020.105214
- [E04] Englund, R. K. (2004). The state of decipherment of proto-Elamite. In S. D. Houston (ed.), *The First Writing: Script Invention as History and Process*, Cambridge University Press, pp. 100–149. https://cdli.earth/files-up/publications/englund2004c.pdf
- [BKSI24] Braović, M., Krstinić, D., Štula, M. & Ivanda, A. (2024). A systematic review of computational approaches to deciphering Bronze Age Aegean and Cypriot scripts. *Computational Linguistics* 50(2): 725–779. doi:10.1162/coli_a_00514. https://aclanthology.org/2024.cl-2.7/

---

## Q1. Knight & Yamada (1999) and Knight, Nair, Rathod & Yamada (2006): the noisy-channel / EM foundation

### Takeaway
Decipherment is framed as a noisy channel. A source model P(p) is trained on the *known* language: sounds or letters, n-grams, and in some experiments syllable structure. A channel model P(c|p) maps the known language to the unknown script and is the only part learned by EM. Prior knowledge enters as the choice and quality of the source model plus structural assumptions about the channel. EM is fragile: weighting the channel more heavily ("cubing"), smoothing, early stopping and better source models all matter, and accuracy falls off sharply below a few dozen sentences.

### Cited Findings
- KY99 targets the case "an unfamiliar script encodes a known language". They treat it as text-to-speech, not translation ("make the text speak"), with monolingual inscriptions as the only input. They name Linear B and Maya as the historical exemplars — [KY99](https://aclanthology.org/W99-0906/)
- Model: spoken-language sound-triple frequencies give P(s1…sn). A sound-to-character spelling model P(c|s) is learned by EM from the ciphertext alone. Viterbi then decodes — [KY99](https://aclanthology.org/W99-0906/)
- Known-answer test on Spanish: the system was applied to written Spanish (Don Quixote), with a phonetic gold standard obtained by reverse-engineering Spanish spelling. It correctly identified 96% of sounds. Errors are attributed to the naive one-for-one model (e.g., "ch" = /tS/), not to the algorithm or corpus size — [KY99](https://aclanthology.org/W99-0906/)
- The best decoding maximises P(s)·P(c|s)^3, i.e. it weights the learned spelling model above the sound model. Using sound pairs instead of triples dropped accuracy from 96% to 92% — [KY99](https://aclanthology.org/W99-0906/)
- Data-size curve (Spanish): 100 sentences gave 97.5%, 50 gave 96.2%, 20 gave 82.2%, 5 gave 48.5% phoneme accuracy — [KY99](https://aclanthology.org/W99-0906/)
- Japanese kana (syllabic): 200 sentences gave 99% phoneme accuracy. Chinese ("logographic") gave only 22% syllable accuracy, against a 3.2% baseline — [KY99](https://aclanthology.org/W99-0906/)
- KNRY06 generalises this to letter-substitution ciphers, character-code conversion, phonetic decipherment and word ciphers. It states that "straightforward unsupervised learning techniques most often fail on the first try" — [KNRY06](https://aclanthology.org/P06-2065/)
- On a 417-letter substitution cipher, plain EM/Viterbi with a bigram model made 68 errors. More source data took this to 64, smoothing to 62, and cubing the channel to 42. Trigrams plus cubing gave 15, and source smoothing gave 10 (2.4%). The authors deliberately did *not* impose the one-to-one ("exclusive") key constraint, because "most natural decipherment problems do not have this feature" — [KNRY06](https://aclanthology.org/P06-2065/)
- EM pathology: error rate can rise with more iterations. "EM initially locks onto the correct theory" but then over-fits the expected n-gram frequencies, so early stopping helps with weak source models — [KNRY06](https://aclanthology.org/P06-2065/)
- Universal linguistic priors: KNRY06 adds a syllable-theory source model (choose the number of syllables, then syllable types, then spell out) for unsupervised consonant/vowel and phonetic decipherment. This structural prior is offered as a way to exploit language-universal knowledge — [KNRY06](https://aclanthology.org/P06-2065/)

### Inferences
- The key "prior" in this family is the known-language source model. Its success hinges on the unknown script encoding a language that is closely modelled, which does not hold for Linear A or Proto-Elamite.
- Cubing the channel is an ad-hoc fix for a mismatch between source n-grams and the true decipherment. It is an early sign that likelihood alone mis-specifies the objective.

### Gaps
- KY99's exact final page number could not be confirmed from the scanned PDF (it starts at p. 37).

---

## Q2. Snyder, Barzilay & Knight (2010): Bayesian Ugaritic decipherment with morphology and sparsity priors

### Takeaway
SBK10 is the canonical "linguistic knowledge as a Bayesian prior" model. Ugaritic words are generated as prefix-stem-suffix morpheme pairs with latent Hebrew counterparts, drawn from Dirichlet processes over a shared character-edit base distribution. A "spike-and-slab"-style structural sparsity prior favours each Ugaritic letter mapping to few Hebrew letters. Inference is Gibbs sampling. It maps 29/30 letters correctly and translates 60.4% of cognates, against 28.8% for the EM baseline. The sparsity prior alone is worth about 14 points of cognate accuracy.

### Cited Findings
- Input: a non-parallel corpus in the lost language plus one in a related known language. Output: alphabet mapping plus cognate translations. The method is explicitly motivated by human decipherers' use of character frequency, morphology and lexical frequency — [SBK10](https://aclanthology.org/P10-1107/)
- Generative structure: the model draws a base distribution G0 over character edits (substitution/insertion/deletion) under a Dirichlet prior with hyperparameters v. Morpheme-pair distributions (stem, prefix, suffix) are drawn from Dirichlet processes sharing G0. Prefix/suffix distributions are conditioned on the stem's part of speech. Each word has a cognate indicator c_i with prior P(c_i); if c_i = 0 the word is generated by a character-level LM — [SBK10](https://aclanthology.org/P10-1107/)
- Encoded priors:
  - (i) Sparse character mapping. Binary indicators λ_e for each character pair, with a joint prior that discourages any character mapping to more than one other character ("spike and slab" adapted to Dirichlet-multinomial).
  - (ii) A typological prior that Hebrew insertions are a priori likely and Ugaritic deletions unlikely. Ugaritic writes no vowels, and Hebrew words are on average two letters longer.
  - (iii) Known Hebrew morphology: POS-specific allowable affix sets from the annotated Hebrew Bible, and a Hebrew lexicon compiled into finite-state acceptors.
  
  — [SBK10](https://aclanthology.org/P10-1107/)
- Inference: Gibbs sampling over segmentations, Hebrew counterparts, sparsity indicators and cognate indicators, plus blocked "high-level" moves for faster mixing. The model is initialised from the HMM baseline, and substitutions with baseline probability < 0.05 are ruled out. That pruning is a hard prior inherited from a simpler model — [SBK10](https://aclanthology.org/P10-1107/)
- Data: 7,386 unique Ugaritic word types (electronic transcription). Known side: the Hebrew Bible. Gold standard: 2,155 Ugaritic word forms with Hebrew cognates from the standard dictionary (about 1/3 of the vocabulary), plus a standard Ugaritic–Hebrew alphabet correspondence — [SBK10](https://aclanthology.org/P10-1107/)
- The gold alphabet mapping is "not one-to-one but is generally quite sparse". Of 30 Ugaritic symbols, 28 map mainly to one Hebrew letter. Hebrew has 22 letters; six correspond to two Ugaritic letters and two correspond to three — [SBK10](https://aclanthology.org/P10-1107/)
- Results: alphabet mapping was 29/30 correct (96.67%), against 22/30 (73.3%) for the Knight et al. 2006 HMM baseline. Cognate translation was 60.42% by type and 66.71% by token, against 28.82% and 46.00% for the baseline. Morpheme accuracy was 75.07% by type and 81.25% by token. **Without the sparsity prior:** 46.08% by type for words. Morphological segmentation F1 was 88.53%, against 76.71% for Morfessor — [SBK10](https://aclanthology.org/P10-1107/)

### Inferences
- The structural sparsity prior is a soft version of a one-to-one constraint. Removing it costs about 14 points of word accuracy, the clearest quantified evidence in this literature that mapping-sparsity priors matter.
- The approach needs a known, closely related language *with known morphology*. Neither applies to Linear A.

### Gaps
- Exact hyperparameter values and the analytic form of the joint sparsity prior g(Zλ) were not transcribed here.

---

## Q3. Berg-Kirkpatrick & Klein (2011): combinatorial optimisation with matching constraints

### Takeaway
BKK11 drops the probabilistic generative model. It optimises a single objective: total edit distance between matched word pairs, under explicit matching constraints. The alphabet mapping is "restricted many-to-many": each character joins at most 2 mappings, with max(I,J) mappings in total. The lexicon mapping must be τ-one-to-one. Optimisation is block coordinate descent: the Hungarian algorithm (or greedy competitive linking) for the lexicon, an LP with integral solutions for the alphabet, and random restarts. Given cognate-only lexicons, it gets 90.4% Ugaritic cognate accuracy and 28/33 alphabet entries. **Correction to the brief:** the paper does not use ILP or Lagrangian relaxation; it uses coordinate descent with exact matching/LP sub-steps.

### Cited Findings
- The objective scores a matching between alphabets and a matching between lexicons jointly. Input is "only a list of words in both languages" — [BKK11](https://aclanthology.org/D11-1029/)
- The authors say constraints are mandatory: the objective "can always be driven to zero by either mapping all characters to all characters, or matching none of the words". Alphabet constraints: Σ_j x_ij ≤ 2, Σ_i x_ij ≤ 2, ΣΣ x_ij = max(I,J). Lexicon: y is an at-most-one-to-one matching covering proportion τ of the smaller lexicon — [BKK11](https://aclanthology.org/D11-1029/)
- Inference: with x fixed, optimise edit alignments and the τ-one-to-one lexicon matching (Hungarian, O(max(U,V)^3); greedy competitive linking on large sets). With y and z fixed, solve an LP for x that is guaranteed to have integer solutions (GLPK). Coordinate descent "can get stuck at poor local optima", so random restarts pick the best objective — [BKK11](https://aclanthology.org/D11-1029/)
- No phonetic prior: unlike Hall & Klein (2010), the model "is unaware of any prior correspondence between alphabets" (no identity prior) — [BKK11](https://aclanthology.org/D11-1029/)
- Results:
  - ROMANCE cognates: 90.1% average accuracy, against 90.3% for the phylogenetic model of Hall & Klein 2010.
  - PARTIAL ROMANCE: τ trades precision for recall (99.7% precision at τ = 0.25; F1 79.5 at τ = 0.75, against 73.6).
  - UGARITIC: 90.4% lexicon accuracy and 28/33 alphabet entries, against SBK10's 60.4% and 29/33.
  
  — [BKK11](https://aclanthology.org/D11-1029/)
- Caveat stated by the authors: the Ugaritic task is easier than SBK10's. MATCHER "assumes the inventories of cognates in both Hebrew and Ugaritic are known" (2,214 Ugaritic words, each with a Hebrew cognate), whereas SBK10 reconstructs cognates from the full 7,386-word set — [BKK11](https://aclanthology.org/D11-1029/)

### Inferences
- Hard global matching constraints can substitute for an elaborate generative model, but only when the candidate pools are clean (cognate-only). The high Ugaritic number is not comparable to SBK10's noisy setting.

### Gaps
- None material for the brief.

---

## Q4. Ravi & Knight (2008, 2011) and Knight et al. (2011, Copiale): exact search, Bayesian sampling, and contextual priors on the plaintext language

### Takeaway
RK08 encodes the one-to-one key as hard integer-programming constraints and solves it exactly, which separates search error from model error and gives empirical unicity distances. RK11 replaces EM with Bayesian (Dirichlet/CRP-style) priors plus type-sampled Gibbs inference and a word dictionary, solving the homophonic Zodiac-408. The Copiale cipher shows a hybrid: automatic clustering and homophonic attacks, with the plaintext language chosen partly from non-linguistic context (where the book was found, a German spelling on the book).

### Cited Findings
- RK08: integer program with key constraints "every plaintext letter must map to exactly one ciphertext letter, and every ciphertext letter must map to exactly one plaintext letter". Exact, so "decipherment error is not due to search error" — [RK08](https://aclanthology.org/D08-1085/)
- RK08: on a 52-letter textbook cipher with a 2-gram LM, IP gave 21% error against 85% for EM. With 3-grams, decipherment "works well on ciphers of length 64 or more" — [RK08](https://aclanthology.org/D08-1085/)
- RK08: Shannon unicity distance U = H(K)/(A − B) gives U = 173 (1-gram), 74 (2-gram) and 50 (3-gram). Shannon's estimate for a human-level LM is about 25. The authors call these predictions "a bit too rosy" relative to empirical equivocation — [RK08](https://aclanthology.org/D08-1085/)
- RK11: a Bayesian generative story with base distributions P0 encoding prior knowledge and Dirichlet hyperparameters favouring sparse channel distributions. The plaintext prior mixes a letter n-gram LM with a 9,881-word English dictionary. Gibbs sampling uses "type sampling" (resampling all tokens of a cipher type jointly) and annealing — [RK11](https://aclanthology.org/P11-1025/)
- RK11 results:
  - 414-letter simple substitution: EM 2-gram 83.6%, EM 3-gram 99.3%; Bayesian 100%.
  - 414-letter homophonic: EM about 31–33%; Bayesian 3-gram 95.2%, word+3-gram 100%.
  - Zodiac-408: EM 0.3% (28.8% with 100 restarts); Bayesian 3-gram 23.0%; Bayesian word+3-gram 97.8%.
  
  — [RK11](https://aclanthology.org/P11-1025/)
- Copiale: a 105-page enciphered book of about 75,000 characters and about 90 cipher letters. The authors clustered cipher letters automatically by contextual similarity, hypothesised NULLs and a homophonic cipher, and chose German as the plaintext language for three reasons: (1) the book is located in Germany, (2) the computer homophonic attack gave "a very slight preference to German", (3) the "Philipp 1866" inscription uses a German double-p spelling. Decipherment then proceeded semi-manually — [KMS11](https://aclanthology.org/W11-1202/)

### Inferences
- In RK11, the word dictionary (a lexical prior) is what makes the very hard case work (Zodiac 23.0% to 97.8%). Lexical knowledge of the target language is far more informative than character n-grams on short texts.
- Copiale is a documented case where archaeological/provenance context sets the prior over plaintext languages. It is the cipher-world analogue of using findspot or administrative context for undeciphered scripts.

### Gaps
- The Copiale paper gives no quantitative contribution for the context-based language choice versus the statistical signal.

---

## Q5. Luo, Cao & Barzilay (2019) and Luo et al. (2021): neural decipherment with flow constraints and phonetic priors (Ugaritic, Linear B, Gothic, Iberian)

### Takeaway
LCB19 builds four historical-linguistics principles into a character seq2seq model:
1. Distributional similarity, via a shared universal character embedding.
2. Monotonic alignment, via a regularisation term.
3. Structural sparsity, with one-to-one cognate matching enforced as a minimum-cost flow with capacity-1 edges.
4. Significant cognate overlap, via flow demand/coverage.

Training is EM-like, alternating between the neural model and the flow. Removing monotonicity or the residual connection drops Ugaritic accuracy to 0%, and removing the flow drops it to 8.6%. LHSBC21 adds an IPA-feature phonetic prior, a coverage constraint and a "no sound loss" regulariser so that unsegmented scripts and an unknown relative can be handled. For Iberian it finds no strong evidence for Basque.

### Cited Findings
- LCB19 states its principles: distributional similarity of matching characters; monotonic character mapping within cognates; structural sparsity of cognate mapping ("mostly one-to-one"); significant cognate overlap — [LCB19](https://aclanthology.org/P19-1303/)
- Flow formulation: source → lost word x_i → known word y_j → sink. "Each edge has a capacity of 1, effectively enforcing the one-to-one constraint". Edge costs come from the model's expected edit distance, and a demand constraint fixes how many cognate pairs are found. Training alternates MLE training of the seq2seq on the current flow with re-solving the flow (OR-Tools). Fixes were needed: flow decay (interpolating the new flow with the old because raw flows are sparse and mislead training), norm control on the residual, and periodic reset. For Ugaritic, relaxing the sink capacity to 3 helped because one Ugaritic word may have several cognates — [LCB19](https://aclanthology.org/P19-1303/)
- Linear B specifics: the alignment regulariser was modified because one Linear B syllabogram usually corresponds to two Greek letters. Data: 919 Linear B–Greek cognate pairs (70 vs 28 symbols) compiled from a Linear B lexicon. "Linear B/names" keeps only Greek place names, god names and personal names (455), leaving about 50% of Linear B words unpaired. That variant simulates the historical use of toponyms — [LCB19](https://aclanthology.org/P19-1303/)
- Results:
  - Ugaritic cognate identification: noiseless 93.5% (Matcher 90.4%); noisy 65.9% (Bayesian SBK10 60.4%), achieved without Hebrew morphology.
  - Linear B: 84.7% (all cognates) and 67.3% (Linear B/names).
  - Romance: 91.6% against 90.1%.
  - Ablations (Ugaritic noisy): −monotonic 0.0%, −residual 0.0%, −flow 8.6%.
  - The authors cite this as showing "the utmost importance of injecting prior linguistic knowledge".
  
  — [LCB19](https://aclanthology.org/P19-1303/)
- LHSBC21 targets two harder conditions: (1) scripts not fully segmented into words; (2) closest known language undetermined. Each known-language IPA character is embedded as a combination of learned phonological-feature embeddings; lost characters are weighted sums of IPA embeddings. Character alignment is monotonic and edit-distance-based. A coverage penalty Ω_cov applies if the expected fraction of matched characters falls below r_cov (motivated by Neogrammarian regularity). A "preservation of sounds" regulariser Ω_loss pushes each lost character to map to exactly one known IPA symbol; the authors report that looser "at least one" constraints gave worse results — [LHSBC21](https://aclanthology.org/2021.tacl-1.5/)
- Partial knowledge as a prior: base (no known sound values), partial (known values for Gothic k, l, m, n, p, s, t, which resemble Latin/Greek letters) and full (all mappings known) — [LHSBC21](https://aclanthology.org/2021.tacl-1.5/)
- Results (A@10):
  - Gothic averaged over whitespace ratios and known languages: base/partial/full = 0.419/0.522/0.661. With Proto-Germanic as the known language, base reaches 0.771, falling to 0.338 (Old Norse) and 0.148 (Old English). "Choosing a close known language is vital".
  - Ugaritic A@1: 0.778, against 0.659 for NeuroCipher and 0.604 for Bayesian.
  - IPA embeddings add +12.8% in the base setting (Gothic–Old Norse). Without Ω_loss the base model collapses to 0.000.
  
  — [LHSBC21](https://aclanthology.org/2021.tacl-1.5/)
- Iberian: known vocabulary is Iberian personal names recorded in Latin (the Ascoli Bronze). Base model reaches 60% P@10 and full 75%. A language-closeness plot (coverage against confidence across Basque, Latin, Hebrew-family, Hungarian, Turkish, etc.) shows no language with a pronounced advantage. The method "does not show strong evidence supporting Basque as a related language" — [LHSBC21](https://aclanthology.org/2021.tacl-1.5/)

### Inferences
- In LCB19 the Linear B "known answer" set is a curated cognate list. Even the "names" variant assumes paired Greek proper names, which is much easier than an actual blind Linear B decipherment from raw tablets.
- Across SBK10, BKK11, LCB19 and LHSBC21, the ingredient common to every success is a hard or near-hard sparsity/one-to-one constraint (sparsity prior, τ-one-to-one matching, capacity-1 flow, exactly-one Ω_loss). Ablating it is catastrophic.

### Gaps
- LHSBC21 notes that for true isolates, "whether the predicted segmentations are reliable despite the lack of cognates" is beyond its scope. There is no validated method for a lost language with no cognate-bearing relative, which is the Linear A situation.

---

## Q6. Inferring meanings from archaeological, economic or contextual (non-linguistic) knowledge in administrative scripts

### Takeaway
For accounting scripts, the strongest constraints are arithmetical and structural, not phonetic:
- Totals on a tablet's reverse must equal the sum of its entries.
- Numerical systems are commodity-specific.
- Fixed ratios recur (e.g., 2.5 sexagesimal units per capacity unit for plow-linked grain).
- Sign shapes have typological and paleographic parallels.

Proto-cuneiform and proto-Elamite numerical systems were worked out this way by hand (Friberg; Damerow & Englund). Born et al. automated parts of it: subset-sum checks on totals, bootstrapped classifiers seeded with unambiguous notations, and clustering/topic models validated against Dahl's manual results. Corazza et al. encoded Linear A fraction values as a constraint-satisfaction problem with epigraphic and typological constraints. The hard constraints alone left millions of solutions; optimality metrics and paleography were needed to pick one.

### Cited Findings
**Proto-cuneiform / proto-Elamite numerical systems (manual, context-driven)**
- The proto-cuneiform corpus exceeds 6,000 tablets and fragments with more than 38,000 lines. Its contents are partly understood thanks to paleographic continuity into Early Dynastic times and to the lexical-list tradition. Even so, "no definitive evidence" identifies the scribes' language — [E04](https://cdli.earth/files-up/publications/englund2004c.pdf)
- Proto-Elamite numerical signs show the same "arithmetical ambiguity" as proto-cuneiform: a sign's value depends on its context of application. Relationships inferred by analogy with proto-cuneiform "stood in exact conformity" with them when checked against summations in the texts — [E04](https://cdli.earth/files-up/publications/englund2004c.pdf)
- Englund says analysis of proto-cuneiform numerical systems determined "ideograms which indicate ... the objects of the bookkeeping activities", confirming that numerical systems had distinct areas of application (commodity-specific). A comparable analysis for proto-Elamite "has not yet been undertaken" because the semantics of the signs are hard to identify. A probability analysis of numerical notations (Damerow & Englund 1987) applied to proto-Elamite lets one "reject confidently" any unknown numerical system — [E04](https://cdli.earth/files-up/publications/englund2004c.pdf)
- Proto-Elamite has sexagesimal, bisexagesimal (barley rations and cereal products) and grain-capacity systems shared with proto-cuneiform, plus a strictly decimal system with essentially no proto-cuneiform parallel. Entries in derived systems for grain products were converted into grain-capacity totals on the reverse — [E04](https://cdli.earth/files-up/publications/englund2004c.pdf)
- Limits: Meriggi's sign list is of "limited value" (mirror-imaged signs, incorrect identifications, "defectively organized" numerical systems). No later writing tradition reflects back on proto-Elamite, and Linear Elamite shows "no obvious semantic connection" — [E04](https://cdli.earth/files-up/publications/englund2004c.pdf)

**Proto-Elamite, computational (Born, Kelley, Sarkar et al.)**
- BKKCS19 corpus: 1,399 texts (CDLI transliterations, after removing unreadable/numeric-only tablets). The mean text has 27 readable signs, only 10 of them non-numeric. The sign inventory has 49 numeric signs and 1,623 non-numeric signs, of which 287 are basic — [BKKCS19](https://aclanthology.org/W19-2516/)
- Methods: three independent sign clusterings (neighbour-based context counts, a 10-state HMM's emissions, generalised Brown clustering). Only "stable clusters" that recur across all three are trusted, which reduces noise "given the small size of the PE corpus". Also n-grams and a 10-topic LDA — [BKKCS19](https://aclanthology.org/W19-2516/)
- Validation against manual decipherment:
  - Topics 4 and 7 reproduce Dahl's (2005) livestock-husbandry genres. Dahl identified sheep/goat signs partly by graphic comparison with proto-cuneiform UDU; the top signs are M346 "ewe" and M367 "billy-goat".
  - Topic 10 recovers the "labor administration" genre with worker-category signs.
  - A stable cluster of "stick" signs matches worker categories.
  - The paper describes itself as an aid to manual decipherment, not a decipherment.
  
  — [BKKCS19](https://aclanthology.org/W19-2516/)
- BMKS23: PE numerals can have up to four readings (decimal D, sexagesimal S, bisexagesimal B, capacity C; all mixed-radix, from Friberg 1978, Damerow & Englund 1989 and Dahl). Of 8,011 intact numerals, 7,954 have at least one valid reading. Only 1,919 are unambiguous; 5,389 are ambiguous among all four. 57 have no valid reading, and most of those violate bundling rules, flagging scribal or transliteration errors — [BMKS23](https://aclanthology.org/2023.cawl-1.9/)
- Disambiguation via structure: a subset-sum search tests whether any combination of obverse readings equals any reverse (total) reading; an accurate summation with one unambiguous term disambiguates the whole text. Via bootstrapping: a Yarowsky-style decision-list classifier seeded with unambiguous numerals, with features such as the counted object (preceding sign), implicit object, header sign, and bag of signs on the entry and tablet. A modified "cautious" rule selection gave F1 0.88 against a 0.60 baseline, and 0.90 against 0.69 in a second setting, on an expert-verified test set — [BMKS23](https://aclanthology.org/2023.cawl-1.9/)
- Economic-context findings: tablets mixing systems almost always pair C (capacity) with one integer system, suggesting rations or capacities issued to counted entities. Texts pairing S-counted M056~f ("plow"?) with C-counted M288 ("grain container") show exactly 2.5 N01^S per N01^C, a ratio noted earlier by Damerow & Englund (1989) and Englund (2004). A deviation from this ratio exposed a transliteration error. A new ratio in P008212: M288 amounts are always exactly 4× adjacent M376 entries and 2× adjacent M367~i entries, across 44 entries. Average magnitudes by sign suggest M263 is a smaller container than M288 — [BMKS23](https://aclanthology.org/2023.cawl-1.9/)

**Linear A fractions (constraint programming + typology + paleography)**
- Linear A has 17 fraction signs (A, B, D, E, F, H, J, K, L, L2, L3, L4, L6, W, X, Y, Ω). Values are anchored by context. On tablet HT 104 a sum and its total (45 + J + 20 J + 29 = 95) imply J = 1/2, and Bennett's E = 1/4 and F = 1/8 are supported by other texts — [CFMTV21](https://doi.org/10.1016/j.jas.2020.105214)
- Epigraphic constraints encoded:
  - (1) J, E, F = 1/2, 1/4, 1/8.
  - (2) Combinations are additive.
  - (3) Economy: no value is written by two signs, or by both a sign and a combination.
  - (4) Any fraction or sum of fractions in a numeral phrase is < 1.
  - (5–6) Ordering/relationships within the L series.
  
  Candidate domain from a typological survey of world fraction notations: 1/2…1/320 plus 5/6, 3/4, 2/3, and base-10/base-60 divisors. Solved in MiniZinc — [CFMTV21](https://doi.org/10.1016/j.jas.2020.105214)
- Underdetermination: even with Constraints 1–6 and W, X, Y, Ω and L excluded, Simulation 2 "still yielded 3,794,740 solutions". Solutions were then ranked by frequency/common-divisor tests and a composite G_Optimal metric (ability to represent values with minimal redundancy) — [CFMTV21](https://doi.org/10.1016/j.jas.2020.105214)
- Proposed system (decimal-sexagesimal): K = 1/10, L2 = 1/20, L3 = 1/30, L4 = 1/40, L6 = 1/60, B = 1/5, D = 1/6 (DD = 1/3), plus J, E, F as above. B = 1/5, D = 1/6 appeared in 86 of the 100 solutions with that L series and in all 28 with the best G_Optimal. Cross-script support: Linear A DD = 1/3 matches Linear B *117/M (1/3 of the largest wool weight unit); K = 1/10 matches Linear B *112/T (1/10 of the largest dry measure); X (≈ AA = 1/12) matches *116/N; the L series resembles *111/V (1/60 dry measure) — [CFMTV21](https://doi.org/10.1016/j.jas.2020.105214)
- Survey context: BKSI24 reviews computational approaches to Archanes, Phaistos Disk, Cretan Hieroglyphic, Linear A, Linear B, Cypro-Minoan and Cypriot. It defines 15 major challenges for computational decipherment and outlines a model meant to simulate traditional paleography/epigraphy-based decipherment — [BKSI24](https://aclanthology.org/2024.cl-2.7/)

### Inferences
- For administrative corpora, the analogue of the "one-to-one mapping" constraint is arithmetic closure. Totals, ratios and bundling rules are hard, checkable constraints that do not depend on knowing the language. They also double as error detectors for transliterations.
- Commodity-specific numerical systems turn the numeral into a soft semantic label for the adjacent logogram. Born et al. use exactly this coupling, in both directions, in their features.
- The Linear A fraction study shows hard epigraphic constraints alone leave a vast solution set (about 3.8M). Soft priors (typology, efficiency metrics, Linear B paleographic descendants) do the final selection, so conclusions depend on those soft priors, and the authors note scholarly disagreement continues.

### Gaps
- I did not obtain peer-reviewed computational work that infers Linear B *logogram* meanings from context. The historical identification of Linear B commodity ideograms (Ventris/Chadwick, Bennett) was not fetched; CFMTV21 discusses Linear B metrical logograms only as comparanda.
- I did not obtain Dahl's own primary publications (e.g., Dahl 2005 on proto-Elamite animal husbandry; Dahl 2019) or Nissen, Damerow & Englund (1993) *Archaic Bookkeeping*. They are cited here only via BKKCS19, BMKS23 and E04.
- Born et al. (2021, Findings of ACL) on compositionality of complex proto-Elamite graphemes was not checked.
- Linear A computational studies beyond the fractions paper (e.g., Packard 1974; later Bologna/INSCRIBE work) were not reviewed in detail; BKSI24 is the pointer.

---

## Q7. Lessons: small corpora, the role of hard one-to-one constraints, and known failure modes

### Takeaway
Every successful system pairs a weak likelihood with strong structural constraints: one-to-one or sparse mappings, monotonic alignment, coverage. Ablating those constraints destroys performance. All published "known-answer" successes rely on a close, well-documented relative language and often on curated cognate lists. Small corpora sharply lower accuracy (Spanish drops to 48.5% at 5 sentences; ciphers below about 50–75 characters are underdetermined). None of the methods has been validated on a script whose language has no known relative.

### Cited Findings
- Data size: Spanish phonetic decipherment falls from 97.5% (100 sentences) to 48.5% (5 sentences) — [KY99](https://aclanthology.org/W99-0906/). Substitution ciphers need about 64+ letters with a 3-gram LM — [RK08](https://aclanthology.org/D08-1085/)
- Proto-Elamite texts average 27 readable signs (10 non-numeric). The authors combine three clusterings specifically because the corpus is small — [BKKCS19](https://aclanthology.org/W19-2516/)
- One-to-one / sparsity:
  - Removing SBK10's sparsity prior drops Ugaritic word accuracy from 60.4% to 46.1% — [SBK10](https://aclanthology.org/P10-1107/)
  - Removing the flow in LCB19 drops accuracy from 65.9% to 8.6% — [LCB19](https://aclanthology.org/P19-1303/)
  - Removing Ω_loss (exactly-one mapping) collapses LHSBC21's base model to 0.000, and "at least one" variants did worse — [LHSBC21](https://aclanthology.org/2021.tacl-1.5/)
  - Without constraints the BKK11 objective is trivially zero — [BKK11](https://aclanthology.org/D11-1029/)
- But true mappings are not strictly one-to-one: Ugaritic–Hebrew is sparse many-to-one — [SBK10](https://aclanthology.org/P10-1107/). Linear B syllabograms map to letter pairs — [LCB19](https://aclanthology.org/P19-1303/). KNRY06 deliberately avoided the exclusive-key constraint for this reason — [KNRY06](https://aclanthology.org/P06-2065/). BKK11 allows up to two mappings per character — [BKK11](https://aclanthology.org/D11-1029/)
- Failure modes:
  - EM over-fitting after initially finding the right answer — [KNRY06](https://aclanthology.org/P06-2065/)
  - Local optima, which need random restarts — [BKK11](https://aclanthology.org/D11-1029/), [LCB19](https://aclanthology.org/P19-1303/)
  - Sparse flow solutions misleading neural training — [LCB19](https://aclanthology.org/P19-1303/)
  - EM essentially failing on Zodiac-408 (0.3%) — [RK11](https://aclanthology.org/P11-1025/)
  - Performance strongly tied to known-language proximity (Gothic base A@10: 0.771 with Proto-Germanic against 0.148 with Old English) — [LHSBC21](https://aclanthology.org/2021.tacl-1.5/)
- Evaluation inflation: BKK11's Ugaritic 90.4% uses cognate-only lexicons, which the authors say makes the task easier than SBK10's — [BKK11](https://aclanthology.org/D11-1029/). LCB19's Linear B data are compiled cognate pairs — [LCB19](https://aclanthology.org/P19-1303/)
- Unicity estimates from Shannon's formula are "a bit too rosy" relative to empirical equivocation — [RK08](https://aclanthology.org/D08-1085/)
- In accounting scripts, notational ambiguity is pervasive (5,389 of 7,954 PE numerals are four-ways ambiguous), and scribal non-standardisation produces "illegal" notations — [BMKS23](https://aclanthology.org/2023.cawl-1.9/)

### Inferences
- For Linear A, the known-answer regimes in this literature (Ugaritic–Hebrew, Linear B–Greek, Gothic–Germanic) do not transfer, because the decisive prior (a close relative with a lexicon) is missing. LHSBC21's Iberian result shows what to expect for an isolate: no language stands out.
- The most defensible priors for Linear A are therefore non-phonetic and checkable: arithmetic closure on tablets, commodity-specific notation, transaction structure, and paleographic descent into Linear B. Phonetic values inherited from Linear B are a separate, softer prior.
- Hard one-to-one constraints help when the true mapping is near-bijective and hurt otherwise. The record favours soft sparsity priors, or capped many-to-many constraints, over strict bijection.

### Gaps
- No peer-reviewed study was found that quantitatively combines arithmetic/contextual constraints with phonetic decipherment in one model. The BMKS23 and CFMTV21 approaches stay separate from the LCB19/LHSBC21 line.
- Sproat's critiques of statistical "is it language?" claims (Computational Linguistics, 2010; Language, 2014) and the Sommerschield et al. (2023) survey were not fetched and are not cited here.
