# Combining many pieces of evidence into one posterior over a hidden label: theory for correctness and calibration

Scope: the statistical results that decide whether a log-linear sum of evidence (several "layers", each contributing a log-likelihood ratio, LLR) gives a correct and calibrated posterior over a hidden label (here: a sign's value). It covers what happens when layers overlap, when one item has many repeated observations (sign uses), how to learn layer weights from a small known-answer corpus, how to check calibration, and how to score under assignment constraints.

Verification status. Sources marked (V) had their bibliographic record and the stated result checked against the abstract or full text during this session. Sources marked (K) are standard peer-reviewed references cited from domain knowledge with DOI or URL. Their content was not re-fetched this session, so a writer should spot-check them before quoting exact numbers. No arXiv-only work is cited. Where an arXiv copy was used to read a paper's content, the citation is to the journal version.

Notation used below: posterior log-odds = prior log-odds + sum_k w_k * LLR_k, where k indexes evidence layers (or individual observations) and w_k are weights or powers. Plain Bayes with conditional independence (CI) is w_k = 1 for all k.

---

## 1. Conditional independence, naive Bayes, and double counting when layers overlap

### Takeaway
Summing LLRs is exact Bayes only if the layers are conditionally independent given the label. When layers share information, the sum counts that information more than once, so the posterior log-odds are inflated and probabilities pile up near 0 and 1. The argmax label can still be right: naive Bayes is often optimal under 0-1 loss even with strong dependence. So **classification accuracy is not evidence that the posteriors are calibrated**, and the method must validate the two separately.

### Cited Findings
- **Domingos & Pazzani (1997)** (V). P. Domingos and M. Pazzani, "On the optimality of the simple Bayesian classifier under zero-one loss," *Machine Learning* 29:103–130, doi:10.1023/A:1007413511361. The simple Bayesian (naive Bayes) classifier can be optimal under zero-one loss even when attribute independence is badly violated. The region where it is optimal under quadratic loss, i.e. where its probability estimates are correct, is only a tiny fraction of the region where it is optimal under 0-1 loss. Conjunctions and disjunctions violate independence yet are learned optimally. Practical implication: naive Bayes only needs the true class to keep the largest score. The probabilities themselves can be far off. — [doi](https://dx.doi.org/10.1023/A:1007413511361); [dblp](https://dblp.uni-trier.de/rec/journals/ml/DomingosP97.html); [PDF](https://home.engineering.iastate.edu/julied/classes/ee547/Handouts/domingos97optimality.pdf)
- **Hand & Yu (2001)** (V, abstract only). D. J. Hand and K. Yu, "Idiot's Bayes—not so stupid after all?", *International Statistical Review* 69(3):385–398, doi:10.2307/1403452. A review of the empirical record and the theoretical explanations for why the independence classifier works well despite its false assumption. The explanations include that the decision boundary can be right when the probabilities are wrong, and that dependence partly cancels across classes. — [RePEc](https://ideas.repec.org/a/bla/istatr/v69y2001i3p385-398.html); [CiNii](https://cir.nii.ac.jp/crid/1363107369202432256?lang=en)
- **Niculescu-Mizil & Caruana (2005)** (V). "Predicting good probabilities with supervised learning," *Proc. ICML 2005*, pp. 625–632, doi:10.1145/1102351.1102430. Naive Bayes and models with similarly unrealistic independence assumptions push predicted probabilities toward 0 and 1. Platt scaling or isotonic regression fixes much of this after the fact. This is the empirical signature of double counting. — [mlanthology](https://mlanthology.org/icml/2005/niculescumizil2005icml-predicting); [scikit-learn docs citing it](https://scikit-learn.org/0.22/modules/calibration.html)
- **Zaidi, Cerquides, Carman & Webb (2013)** (V). "Alleviating naive Bayes attribute independence assumption by attribute weighting," *JMLR* 14:1947–1988. The paper frames attribute weights in naive Bayes, i.e. a weight per log-conditional term (exactly a per-layer w_k), as a way to correct for violated CI rather than to emphasize predictive attributes. WANBIA learns the weights by minimizing negative conditional log-likelihood or MSE and is competitive with logistic regression, random forests and A1DE. — [JMLR](https://jmlr.org/papers/v14/zaidi13a.html); [PDF](https://jmlr2020.csail.mit.edu/papers/volume14/zaidi13a/zaidi13a.pdf)
- **Clemen & Winkler (1985)** (V, abstract). "Limits for the precision and value of information from dependent sources," *Operations Research* 33(2):427–442, doi:10.1287/opre.33.2.427. A set of dependent sources carries the same total information as a *smaller* number of independent sources. Positive dependence lowers both precision and value of information, and the upper bounds are "remarkably low". The value of each additional source can level off quickly, so the limit can fall far short of the expected value of perfect information. They study the multivariate-normal error case in detail. — [RePEc](https://ideas.repec.org/a/inm/oropre/v33y1985i2p427-442.html); [INFORMS](https://pubsonline.informs.org/doi/fpi/10.1287/opre.33.2.427)
- **Winkler (1981)** (K). "Combining probability distributions from dependent information sources," *Management Science* 27(4):479–488, doi:10.1287/mnsc.27.4.479. Models dependence among sources through the covariance of their errors. The combination weights come from the inverse covariance matrix, so highly correlated sources receive less total weight, and the weights can be negative. — [doi](https://doi.org/10.1287/mnsc.27.4.479)
- **Structured relaxations of CI** (K). These are the alternatives to reweighting for when the overlap structure is known:
  - Tree-augmented naive Bayes (TAN): Friedman, Geiger & Goldszmidt (1997), "Bayesian network classifiers," *Machine Learning* 29:131–163, doi:10.1023/A:1007465528199. — [doi](https://doi.org/10.1023/A:1007465528199)
  - AODE: Webb, Boughton & Wang (2005), "Not so naive Bayes: aggregating one-dependence estimators," *Machine Learning* 58:5–24, doi:10.1007/s10994-005-4258-6. — [doi](https://doi.org/10.1007/s10994-005-4258-6)
- **Naive Bayes with discriminatively fitted parameters is logistic regression** (K). Roos, Wettig, Grünwald, Myllymäki & Tirri (2005), "On discriminative Bayesian network classifiers and logistic regression," *Machine Learning* 59:267–296, doi:10.1007/s10994-005-0471-6. If you fit naive Bayes by maximizing conditional likelihood instead of joint likelihood, you get logistic regression on the LLR features. This is the formal bridge between "sum of LLRs" and "learned weights per layer". — [doi](https://doi.org/10.1007/s10994-005-0471-6)
- **Redundancy weighting in data fusion: the tau model** (K). Journel (2002), "Combining knowledge from diverse sources: an alternative to traditional data independence hypotheses," *Mathematical Geology* 34(5):573–596, doi:10.1023/A:1016047012594. It writes the fused log-odds-ratio as the prior plus a sum of tau-weighted per-source log-ratios. Tau = 1 recovers CI. Tau < 1 discounts a source that is redundant with sources already counted. The weights depend on the *order* in which sources are added and on the data values, so constant weights are an approximation. — [doi](https://doi.org/10.1023/A:1016047012594)

### Inferences
- **Size of double counting.** Suppose two layers are near-copies of the same signal. CI-Bayes adds the same LLR twice, which doubles the log-odds, so a calibrated 0.8 becomes about 0.94. In general the inflation factor on log-odds is roughly (sum of all pairwise covariances among layer LLRs) / (sum of layer variances). This follows from the equivalent-independent-sources idea in Clemen & Winkler (1985) and the inverse-covariance weights in Winkler (1981).
- **Overlap is a property of pairs of layers, not of single layers.** One scalar weight per layer can absorb overlap only approximately (Journel's tau also depends on order). With a few layers and a known-answer corpus, a full logistic regression on the layer LLRs is the principled fix. It can learn w < 1 for redundant layers (Roos et al. 2005; Zaidi et al. 2013).
- **Accuracy and calibration must be reported separately.** By Domingos & Pazzani, an LLR sum can have high top-1 accuracy and badly overconfident posteriors at the same time.

### Gaps
- No peer-reviewed closed-form result was found that gives the correct weights for *partially* overlapping LLR layers beyond the Gaussian case (Winkler 1981; Clemen & Winkler 1985). Outside the Gaussian case the weights have to be estimated.
- The full text of Hand & Yu (2001) was not retrieved. The specific mechanisms they list beyond the abstract are not verified here.

---

## 2. Tempered and power likelihoods, generalized Bayes, and choosing the power (the sum vs. average question for repeated sign uses)

### Takeaway
Raising the likelihood to a power eta (0 < eta <= 1) is a coherent, decision-theoretically justified update (Bissiri, Holmes & Walker 2016). Theory says **eta = 1 is right when the model is correct and the observations really are conditionally independent**. **eta < 1 is right when the model is misspecified**: over-dispersion or dependence between observations. Plain averaging (eta = 1/n per item) assumes the n uses are perfectly redundant. That is too conservative on large archives, where evidence should accumulate, and close to right on small, noisy ones. The theoretically motivated middle ground is a power that shrinks with n but more slowly than 1/n. The coarsened posterior uses zeta_n = alpha/(alpha + n). Alternatively the power can be learned from data (SafeBayes, Holmes–Walker information matching, or calibration of credible-set coverage).

### Cited Findings
- **Bissiri, Holmes & Walker (2016)** (V). "A general framework for updating belief distributions," *JRSS B* 78(5):1103–1130, doi:10.1111/rssb.12158.
  - Parameters can be linked to data through a loss function instead of a full likelihood. The coherent update is pi(theta | x) ∝ exp{−w · loss(theta, x)} pi(theta).
  - It coincides with Bayes when the true likelihood is known and the loss is the negative log-likelihood with w = 1.
  - The weight w on the loss (the "learning rate", i.e. the power on the likelihood) is not fixed by coherence. It has to be set separately.
  - Sources: [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC5082587); [ORA](https://ora.ox.ac.uk/objects/uuid:dabf30b7-9576-47e4-a6cc-a6b0e7e51257)
- **Holmes & Walker (2017)** (V, full text read). "Assigning a value to a power likelihood in a general Bayesian model," *Biometrika* 104(2):497–503, doi:10.1093/biomet/asx010.
  - **The rule.** Choose w so that the prior-expected Fisher information gained from one observation under the power likelihood equals what it would be if the model were true.
  - **Formula:** w² = ∫ f(x;θ₀) Δ(x) dx / ∫ f₀(x) Δ(x) dx, where Δ(x) = ∫ p(θ) [∇ log f(x;θ)]² dθ and θ₀ is the KL-minimizing parameter.
  - **Estimate:** replace f₀ with the empirical distribution and θ₀ with the MLE. For exponential families: ŵ² = [b''(θ̂) + ∫(X̄ − b'(θ))² p(θ) dθ] / [S² + ∫(X̄ − b'(θ))² p(θ) dθ].
  - **Behaviour:** if the model is correct, w = 1 and ŵ → 1 in probability. Over-dispersion (sample variance above the model variance) gives w < 1. Under-dispersion gives w > 1.
  - Sources: [RePEc](https://ideas.repec.org/a/oup/biomet/v104y2017i2p497-503..html); content read from the author preprint of the same paper ([ar5iv](https://ar5iv.labs.arxiv.org/html/1701.08515)).
- **Grünwald & van Ommen (2017)** (V). "Inconsistency of Bayesian inference for misspecified linear models, and a proposal for repairing it," *Bayesian Analysis* 12(4):1069–1103, doi:10.1214/17-BA1085.
  - Under mild misspecification (homoskedastic model, heteroskedastic data, no outliers), standard Bayes (eta = 1) can be *inconsistent*. As data grow, the posterior concentrates on overly complex models that predict poorly ("hypercompression").
  - **SafeBayes** chooses the learning rate eta from the data by a sequential, prequential predictive criterion. It picks small eta whenever the standard posterior is not concentrating cumulatively, and this repairs the inconsistency.
  - Sources: [Project Euclid](https://projecteuclid.org/euclid.ba/1510974325); [CWI repository](https://ir.cwi.nl/pub/27108)
- **Miller & Dunson (2019)** (V, full text read). "Robust Bayesian inference via coarsening," *JASA* 114(527):1113–1125, doi:10.1080/01621459.2018.1469995.
  - **The c-posterior** conditions on the event that the model generates data *close to* the observed data (in KL), not on an exact match. The discrepancy R gets an Exp(α) prior.
  - **Power approximation:** the c-posterior ≈ prior × likelihood^ζ_n, with **ζ_n = α/(α + n)** = (1/n)/(1/n + 1/α).
  - **Limits:** ζ_n ≈ 1 when n ≪ α (full Bayes) and ζ_n ≈ α/n when n ≫ α (an average scaled by α). The effective sample size n·ζ_n levels off at α, so the c-posterior deliberately does *not* concentrate as n → ∞.
  - **Choosing α:** (i) from a prior tolerance, e.g. α = 1/(2ε²) for a tolerated mean shift ε in the Bernoulli case; (ii) a calibration curve of fit against complexity, choosing α near the cusp; (iii) maximizing held-out task performance on a training set.
  - Sources: [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC6961963); [RePEc](https://econpapers.repec.org/RePEc:taf:jnlasa:v:114:y:2019:i:527:p:1113-1125)
- **Wu & Martin (2023)** (V). "A comparison of learning rate selection methods in generalized Bayesian inference," *Bayesian Analysis* 18:105–132. A head-to-head comparison of SafeBayes, two information-matching rules (including Holmes–Walker) and generalized posterior calibration (GPC; Syring & Martin 2019) under misspecified linear and binary regression. **GPC was the most stable at reaching nominal credible-set coverage** across sample sizes and degrees of misspecification. Some methods could not reach nominal coverage under severe misspecification. — record found via [arXiv abstract page of the published paper](https://arxiv.org/abs/2012.11349v1)
- **Syring & Martin (2019)** (K). "Calibrating general posterior credible regions," *Biometrika* 106(2):479–486, doi:10.1093/biomet/asy054. Chooses the learning rate by bootstrap so that the generalized posterior's 100(1−α)% credible sets reach nominal frequentist coverage. — [doi](https://doi.org/10.1093/biomet/asy054)
- **Lyddon, Holmes & Walker (2019)** (K). "General Bayesian updating and the loss-likelihood bootstrap," *Biometrika* 106(2):465–478, doi:10.1093/biomet/asz006. Gives a learning-rate choice that matches the asymptotic posterior covariance to the sandwich covariance. — [doi](https://doi.org/10.1093/biomet/asz006)
- **Kleijn & van der Vaart (2012)** (K). "The Bernstein–von Mises theorem under misspecification," *Electronic Journal of Statistics* 6:354–381, doi:10.1214/12-EJS675. Under misspecification the posterior concentrates at the KL-minimizing parameter. Its asymptotic covariance is the inverse Hessian V⁻¹, not the sandwich V⁻¹ΣV⁻¹ that governs the actual sampling variability. So credible sets are miscalibrated unless the likelihood is rescaled. — [doi](https://doi.org/10.1214/12-EJS675)
- **Composite likelihood, the closest formal analogue to "sum log terms over dependent uses"** (V/K):
  - **Ribatet, Cooley & Davison (2012)** (V). "Bayesian inference from composite likelihoods, with an application to spatial extremes," *Statistica Sinica* 22(2):813–845, doi:10.5705/ss.2009.248. Putting a composite likelihood (a sum of log-terms that ignores dependence) into Bayes' formula gives a proper posterior that can differ considerably from the full-likelihood posterior. They propose two adjustments based on asymptotics for misspecified models: magnitude (a power) and curvature. With the adjustments, credible intervals have appropriate empirical coverage. — [Statistica Sinica](https://www3.stat.sinica.edu.tw/statistica/j22n2/J22N217/J22N217.html); [EPFL](https://infoscience.epfl.ch/record/173427)
  - **Varin, Reid & Firth (2011)** (K). "An overview of composite likelihood methods," *Statistica Sinica* 21(1):5–42. The variance of composite-likelihood estimators is the Godambe (sandwich) information H⁻¹JH⁻¹, not H⁻¹. — [journal](https://www3.stat.sinica.edu.tw/statistica/j21n1/J21N11/J21N11.html)
- **Fractional posteriors** (K). Bhattacharya, Pati & Yang (2019), "Bayesian fractional posteriors," *Annals of Statistics* 47(1):39–66, doi:10.1214/18-AOS1712. Posteriors with power α < 1 concentrate under weaker conditions than the usual posterior: they need only prior mass near the truth, not entropy or testing conditions. They give oracle inequalities for this case, which is a robustness justification for mild tempering. — [doi](https://doi.org/10.1214/18-AOS1712)
- **Walker & Hjort (2001)** (K). "On Bayesian consistency," *JRSS B* 63(4):811–821, doi:10.1111/1467-9868.00314. Early result that a power posterior with α < 1 is consistent under weak conditions. — [doi](https://doi.org/10.1111/1467-9868.00314)
- **Power priors, a different object** (K). Ibrahim & Chen (2000), "Power prior distributions for regression models," *Statistical Science* 15(1):46–60, doi:10.1214/ss/1009212673. Raises the likelihood of *historical* data to a power a₀ ∈ [0,1] to discount it relative to current data. a₀ can be fixed or given a prior. — [doi](https://doi.org/10.1214/ss/1009212673)
- **Name clash** (K). Friel & Pettitt (2008), "Marginal likelihood estimation via power posteriors," *JRSS B* 70(3):589–607, doi:10.1111/j.1467-9868.2007.00650.x. Here "power posteriors" are a computational device (thermodynamic integration over t ∈ [0,1]) for marginal likelihoods, not a robustness method. — [doi](https://doi.org/10.1111/j.1467-9868.2007.00650.x)

### Inferences
These map the theory onto the sum-vs-average question for n uses of one sign. They are derived here, not quoted.
- **Sum (η = 1).** Correct when the n uses are conditionally independent given the sign's value *and* the per-use likelihood is right. Then the posterior is calibrated, and evidence grows linearly in n.
- **Average (η = 1/n).** Equivalent to treating the n uses as perfectly redundant (one effective observation). It cannot let evidence accumulate, so on a large archive it under-uses real evidence: under-confident posteriors, and the label stays undetermined. This matches the observation that averaging works worse on large archives.
- **Why averaging wins on small archives.** There, model misspecification dominates. Per-use likelihoods are over-dispersed relative to the model, and uses cluster in formulaic contexts, the same document, the same scribe. That is the regime where Holmes–Walker, SafeBayes and Kleijn–van der Vaart all say η < 1 is needed.
- **Exchangeable correlation gives a power between the two.** If the n per-use LLRs have exchangeable correlation ρ, the sum's variance is n(1 + (n−1)ρ)σ² rather than nσ². The variance-matching ("magnitude adjustment") power is about **η(n) = 1/(1 + (n−1)ρ)**. This interpolates between η = 1 (ρ = 0) and η = 1/n (ρ = 1). It has the same shape as Miller–Dunson ζ_n = α/(α+n), with α ≈ 1/ρ: effective uses saturate at about 1/ρ.
- **Recommended parameterization.** Learn one parameter (ρ or α) from the known-answer corpus, rather than choosing between sum and average. Concretely, per item: evidence = η(n_i) · Σ_j LLR_ij, with η(n) = α/(α + n) or 1/(1 + (n−1)ρ). Fit α by held-out log score, or check credible-set coverage by bootstrap (GPC style).
- **Make the effective count honest.** Uses that share a document or formula should be collapsed or down-weighted *before* counting n. This is the composite-likelihood lesson: the dependence structure determines the correct scaling.

### Gaps
- No peer-reviewed result was found that addresses *per-item* learning rates when items have very different numbers of observations n_i in a classification setting. Existing theory sets one global η. The η(n) parameterization above is an inference, not a published theorem.
- How SafeBayes behaves with tiny samples (a few dozen known-answer items) was not established from the sources read.

---

## 3. Combining expert probability distributions: linear vs logarithmic pooling, and dependence

### Takeaway
Summing LLRs is a **logarithmic (geometric) opinion pool**. It is the only standard pool that is "externally Bayesian", i.e. it commutes with Bayesian updating, and it is what Bayes gives under conditional independence. **Linear pooling** (averaging probabilities) is the only pool that is consistent under marginalization. But any non-trivial linear pool of calibrated forecasts is *necessarily uncalibrated and under-confident*, so it needs recalibration. **Dependence among sources reduces the effective number of sources, and no pool fixes that without estimating the dependence.**

### Cited Findings
- **Genest & Zidek (1986)** (K). "Combining probability distributions: a critique and an annotated bibliography," *Statistical Science* 1(1):114–135 (with discussion to p.148), doi:10.1214/ss/1177013825. The axiomatic results:
  - The linear opinion pool is characterized by the marginalization property (McConway).
  - The logarithmic pool, p ∝ Π p_i^{w_i}, is externally Bayesian: pooling then updating on shared data gives the same result as updating then pooling.
  - No pool satisfies all desirable properties at once.
  - Source: [doi](https://doi.org/10.1214/ss/1177013825)
- **Clemen & Winkler (1999)** (V, abstract). "Combining probability distributions from experts in risk analysis," *Risk Analysis* 19(2):187–203, doi:10.1111/j.1539-6924.1999.tb00399.x. Reviews mathematical aggregation (axiomatic pools, Bayesian models) and behavioural approaches, and concludes no single method is best everywhere. Mathematical methods need inputs about the quality of the experts' probabilities *and the dependence among them*. In practice dependence is estimated from "seed" questions with known answers, or elicited directly. — [Duke record](https://fds.duke.edu/db/aas/stat/faculty/bob.winkler/publications/278482); [RePEc](https://ideas.repec.org/a/wly/riskan/v19y1999i2p187-203.html)
- **Ranjan & Gneiting (2010)** (V). "Combining probability forecasts," *JRSS B* 72(1):71–91, doi:10.1111/j.1467-9868.2009.00726.x. **Any non-trivial weighted average of two or more distinct calibrated probability forecasts is necessarily uncalibrated and lacks sharpness.** Their fix is the beta-transformed linear pool (BLP): a beta CDF applied to the linear pool, fitted by maximum likelihood. It nests the linear pool at α = β = 1. — [RePEc](https://econpapers.repec.org/RePEc:bla:jorssb:v:72:y:2010:i:1:p:71-91)
- **Gneiting & Ranjan (2013)** (V, abstract). "Combining predictive distributions," *Electronic Journal of Statistics* 7:1747–1782, doi:10.1214/13-EJS823. The linear pool is not "flexibly dispersive". The BLP is. — [Project Euclid PDF](https://projecteuclid.org/journals/electronic-journal-of-statistics/volume-7/issue-none/Combining-predictive-distributions/10.1214/13-EJS823.pdf)
- **Baron, Mellers, Tetlock, Stone & Ungar (2014)** (V, abstract). "Two reasons to make aggregated probability forecasts more extreme," *Decision Analysis* 11(2):133–145, doi:10.1287/deca.2014.0293. Averaged probabilities match outcomes better after being pushed toward 0 or 1 ("extremizing"). One reason: random error compressed at the ends of the scale pulls the mean toward 0.5. — [RePEc](https://ideas.repec.org/a/inm/ordeca/v11y2014i2p133-145.html); [author PDF](https://faculty.wharton.upenn.edu/wp-content/uploads/2015/07/2015---two-reasons-to-make-aggregated-probability-forecasts_1.pdf)
- **Satopää, Baron, Foster, Mellers, Tetlock & Ungar (2014)** (K). "Combining multiple probability predictions using a simple logit model," *International Journal of Forecasting* 30(2):344–356, doi:10.1016/j.ijforecast.2013.09.009. Aggregates in log-odds space with a learned extremizing factor a: pooled log-odds = a × mean log-odds. With independent-ish information a > 1 is typical. This is the mirror image of the double-counting problem: averaging log-odds under-counts independent evidence, summing over-counts shared evidence. — [doi](https://doi.org/10.1016/j.ijforecast.2013.09.009)
- **Bordley (1982)** (K). "A multiplicative formula for aggregating probability assessments," *Management Science* 28(10):1137–1148, doi:10.1287/mnsc.28.10.1137. Derives the weighted multiplicative (log-odds) pool, posterior odds = prior odds × Π (expert odds / prior odds)^{w_i}, with weights that need *not* sum to 1. Sum > 1 means complementary information; sum < 1 means redundancy. This is exactly the per-layer-weighted LLR sum. — [doi](https://doi.org/10.1287/mnsc.28.10.1137)

### Inferences
- **The method is a weighted log pool à la Bordley.** The weights should be free (not forced to sum to 1). The learned sum of weights directly diagnoses redundancy (< number of layers) or under-counting (> number of layers).
- **Do not switch to linear pooling to "fix" overconfidence.** Ranjan & Gneiting show linear pooling swaps overconfidence for under-confidence. If probabilities must be pooled linearly, recalibrate (BLP).
- **Seed questions are the dependence-estimation device.** The expert-elicitation literature's use of known-answer seed questions (Clemen & Winkler 1999) maps directly onto the known-answer corpus (bilingual or securely read signs). Use it to estimate both layer quality and layer dependence.

### Gaps
- The exact equivalent-number-of-independent-sources formula in Clemen & Winkler (1985) was not retrieved (paywalled). The exchangeable-ρ formula in Section 2 is a standard variance identity, not a quotation from that paper.

---

## 4. Learning layer weights from a known-answer corpus without overfitting

### Takeaway
The right objective is **discriminative**: maximize conditional log-likelihood (log score) of the true label given the layer LLRs, i.e. logistic or multinomial regression on the LLR features. Fit it on **out-of-fold** layer outputs (stacking), with regularization or constraints (non-negative weights, shrinkage toward 1). With few known answers, use very few free parameters: one weight per layer plus a temperature or ρ. Generative (CI) estimates converge faster but to a worse limit, and discriminative weights beat them once there are enough labels.

### Cited Findings
- **Wolpert (1992)** (K). "Stacked generalization," *Neural Networks* 5(2):241–259, doi:10.1016/S0893-6080(05)80023-1. Train the combiner (level-1 model) on the base models' *cross-validated* (out-of-sample) predictions, never on in-sample fits. — [doi](https://doi.org/10.1016/S0893-6080(05)80023-1)
- **Breiman (1996)** (K). "Stacked regressions," *Machine Learning* 24(1):49–64, doi:10.1007/BF00117832. Stacking with unconstrained least squares overfits and is unstable when base predictors are highly correlated. **Non-negativity constraints on the combination weights are essential.** Use cross-validated level-one data. — [doi](https://doi.org/10.1007/BF00117832)
- **Yao, Vehtari, Simpson & Gelman (2018)** (K). "Using stacking to average Bayesian predictive distributions," *Bayesian Analysis* 13(3):917–1007, doi:10.1214/17-BA1091.
  - Stack predictive distributions by maximizing the leave-one-out **log score** over simplex weights.
  - Under misspecification (M-open) this beats Bayesian model averaging. BMA asymptotically puts all weight on one model even when a combination predicts better.
  - Source: [doi](https://doi.org/10.1214/17-BA1091)
- **Ng & Jordan (2002)** (K). "On discriminative vs. generative classifiers: a comparison of logistic regression and naive Bayes," *Advances in NIPS 14*, pp. 841–848.
  - Naive Bayes (generative) reaches its asymptotic error with about O(log d) training examples (d = number of features). Logistic regression (discriminative) needs about O(d) but has lower asymptotic error.
  - So there are two regimes: with very few labels, CI/generative estimates can win; with more labels, discriminative weighting wins.
  - Source: [NeurIPS proceedings](https://papers.nips.cc/paper/2020-on-discriminative-vs-generative-classifiers-a-comparison-of-logistic-regression-and-naive-bayes)
- **Zaidi et al. (2013)** (V). Weights for naive-Bayes log terms learned by minimizing negative conditional log-likelihood (WANBIA-CLL) are competitive with full logistic regression while keeping the generative LLR structure. — [JMLR](https://jmlr.org/papers/v14/zaidi13a.html)
- **Cox (1958)** (K). "Two further applications of a model for binary regression," *Biometrika* 45(3/4):562–565, doi:10.1093/biomet/45.3-4.562. Regress outcomes on the logit of the predicted probability. The **calibration slope** b (b < 1 means overconfident, b > 1 under-confident) and intercept a form a two-parameter recalibration. A global layer-weight scale is exactly Cox's slope. — [doi](https://doi.org/10.1093/biomet/45.3-4.562)
- **Sample size for the known-answer set** (K):
  - Peduzzi et al. (1996), *Journal of Clinical Epidemiology* 49(12):1373–1379, doi:10.1016/S0895-4356(96)00236-3. The classic heuristic of about 10 events per estimated parameter for logistic regression. — [doi](https://doi.org/10.1016/S0895-4356(96)00236-3)
  - van Smeden et al. (2019), *Statistical Methods in Medical Research* 28(8):2455–2474, doi:10.1177/0962280218784726. Show events-per-variable alone is a poor criterion; shrinkage and the expected optimism matter more. — [doi](https://doi.org/10.1177/0962280218784726)
  - Riley et al. (2019), *Statistics in Medicine* 38(7):1276–1296, doi:10.1002/sim.7992. Give minimum-sample-size criteria that target expected shrinkage ≥ 0.9 and small optimism in apparent R². — [doi](https://doi.org/10.1002/sim.7992)
- **Generalized-Bayes calibration of a single learning rate** (Syring & Martin 2019; Wu & Martin 2023, see Section 2). One scalar power can be chosen for coverage by bootstrap even on modest samples. GPC was the most stable of the methods compared.

### Inferences
- **Minimal-parameter design for a small known-answer set:**
  1. Compute each layer's LLR out-of-fold. Any layer parameters estimated from the corpus must be refit without the held-out item.
  2. Fit log-odds = Σ_k w_k · LLR_k with w_k ≥ 0, using an L2 penalty toward w_k = 1 (the CI default) rather than toward 0.
  3. Add a single per-use dependence parameter (α or ρ, Section 2).
  4. Select penalty strength by nested CV on log score.

  With K layers that is K + 1 parameters. By the ~10–20 events-per-parameter heuristics (to be checked against Riley et al.'s shrinkage criterion), a few dozen to a hundred known-answer items supports a handful of layers. Below that, fix w_k = 1 and fit only a global Cox slope or temperature (1–2 parameters).
- **Shrink toward 1, not 0.** By Ng & Jordan, the generative CI weights are a sensible prior when labels are few. The discriminative fit should move away from them only as far as the data warrant.
- **Multi-class labels.** With many candidate values per sign, fit the weights with a multinomial (softmax) conditional likelihood over candidates. The LLR features are shared across classes, so the parameter count stays K + 1.

### Gaps
- No peer-reviewed result was found that gives a minimum known-answer size specifically for stacking LLR layers. The clinical-prediction sample-size literature is the nearest analogue.
- Leakage specific to decipherment is not addressed in the statistical literature. Example: a known-answer sign whose value also informs a layer's parameters (e.g. a phonotactic model trained on the same readings). It must be handled by design (out-of-fold layer fitting).

---

## 5. Validating calibration: proper scoring rules, Brier decomposition, reliability diagrams, temperature scaling

### Takeaway
Score posteriors with a **strictly proper scoring rule**: log score, or Brier score for robustness to occasional zero probabilities. Decompose the Brier score into reliability, resolution and uncertainty to separate miscalibration from lack of discrimination. Show reliability diagrams with consistency bands or the CORP method, because the archive is small. **Temperature scaling** (one parameter dividing the log-odds) is the minimal post-hoc fix. It leaves argmax accuracy unchanged and is the natural diagnostic for double counting (fitted T > 1 means overconfidence).

### Cited Findings
- **Brier (1950)** (K). "Verification of forecasts expressed in terms of probability," *Monthly Weather Review* 78(1):1–3, doi:10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2. The mean squared difference between forecast probability vectors and one-hot outcomes. — [doi](https://doi.org/10.1175/1520-0493(1950)078%3C0001:VOFEIT%3E2.0.CO;2)
- **Murphy (1973)** (K). "A new vector partition of the probability score," *Journal of Applied Meteorology* 12(4):595–600, doi:10.1175/1520-0450(1973)012<0595:ANVPOT>2.0.CO;2. Brier score = reliability − resolution + uncertainty. Reliability measures calibration (lower is better), resolution measures discrimination (higher is better), and uncertainty depends only on the base rates. — [doi](https://doi.org/10.1175/1520-0450(1973)012%3C0595:ANVPOT%3E2.0.CO;2)
- **Gneiting & Raftery (2007)** (K). "Strictly proper scoring rules, prediction, and estimation," *JASA* 102(477):359–378, doi:10.1198/016214506000001437.
  - A scoring rule is strictly proper if the forecaster's expected score is uniquely optimized by reporting their true belief.
  - The log score and the Brier (quadratic) score are strictly proper. Accuracy (0-1) is not.
  - The log score is the unique local strictly proper rule (up to affine transformation, for more than two outcomes). It is unbounded, so it heavily penalizes confident errors, which makes it the most sensitive detector of double counting.
  - Minimizing a proper score is a valid estimation criterion ("optimum score estimation").
  - Source: [doi](https://doi.org/10.1198/016214506000001437)
- **Guo, Pleiss, Sun & Weinberger (2017)** (K). "On calibration of modern neural networks," *Proc. ICML*, PMLR 70:1321–1330.
  - **Temperature scaling** divides logits by one scalar T, fitted by minimizing NLL on a validation set. It does not change the argmax, so accuracy is untouched.
  - It was the most effective of the calibration methods compared, despite having one parameter.
  - They define expected calibration error (ECE) from binned reliability diagrams.
  - Source: [PMLR](https://proceedings.mlr.press/v70/guo17a.html)
- **Niculescu-Mizil & Caruana (2005)** (V). Platt (sigmoid) scaling suits the sigmoid-shaped distortion of max-margin and naive-Bayes-like models. Isotonic regression is more flexible but overfits with small calibration sets. — [mlanthology](https://mlanthology.org/icml/2005/niculescumizil2005icml-predicting)
- **Dawid (1982)** (K). "The well-calibrated Bayesian," *JASA* 77(379):605–610, doi:10.1080/01621459.1982.10477856. A coherent Bayesian expects to be calibrated. Under misspecification, empirical calibration can fail, which is the motivation for checking it. — [doi](https://doi.org/10.1080/01621459.1982.10477856)
- **DeGroot & Fienberg (1983)** (K). "The comparison and evaluation of forecasters," *Journal of the Royal Statistical Society Series D (The Statistician)* 32(1/2):12–22, doi:10.2307/2987588. Splits forecast quality into calibration and refinement (sharpness). Among well-calibrated forecasters, prefer the sharper. — [doi](https://doi.org/10.2307/2987588)
- **Small-sample reliability diagrams** (K):
  - Bröcker & Smith (2007), "Increasing the reliability of reliability diagrams," *Weather and Forecasting* 22(3):651–661, doi:10.1175/WAF993.1. Consistency bars: resampling under the hypothesis of perfect calibration shows how much scatter in the diagram is expected by chance. — [doi](https://doi.org/10.1175/WAF993.1)
  - Dimitriadis, Gneiting & Jordan (2021), "Stable reliability diagrams for probabilistic classifiers," *PNAS* 118(8):e2016191118, doi:10.1073/pnas.2016191118. The CORP approach uses isotonic regression (PAV) instead of ad hoc binning. It gives stable diagrams and a CORP Brier/score decomposition into miscalibration, discrimination and uncertainty. — [doi](https://doi.org/10.1073/pnas.2016191118)
- **Calibration slope and intercept** (Cox 1958, Section 4) (K). With a small validation set, fit logit(P(correct)) = a + b·(model log-odds). b < 1 signals overconfidence (double counting), and a ≠ 0 signals systematic bias. This needs far fewer data than a binned reliability diagram. — [doi](https://doi.org/10.1093/biomet/45.3-4.562)

### Inferences
- **Validation protocol for a small archive:**
  1. Report log score and Brier score (with the Murphy or CORP decomposition) on held-out known-answer items.
  2. Report Cox calibration slope and intercept with bootstrap CIs.
  3. Show a CORP reliability diagram with consistency bands.
  4. Report top-1 accuracy separately. Per Domingos & Pazzani it says nothing about calibration.
- **Temperature T and layer weights are not interchangeable.** T is a single global rescaling of all evidence. If T alone restores calibration, the problem is uniform over-counting. If calibration differs by layer or by number of uses n, per-layer weights or η(n) are needed. A diagnostic: plot the calibration slope stratified by n_i (number of uses). A slope that falls as n grows means the per-use evidence is dependent (Section 2).
- **Multiclass ECE.** For many candidate labels, use "confidence ECE" (top-label) as Guo et al. do, but treat it as descriptive only: binned ECE is biased with small samples. The log score is the primary criterion.

### Gaps
- No source was retrieved on calibration assessment when the "known-answer" labels themselves are uncertain (soft ground truth). This may matter if some reference readings are disputed.

---

## 6. Evaluation under assignment constraints: MAP vs marginal accuracy

### Takeaway
When labels are inferred jointly under constraints, the Bayes-optimal output depends on the loss. Joint MAP is optimal only for all-or-nothing (0-1 over the whole assignment) loss. For expected *number* of correctly labelled items (Hamming loss), the optimal estimator picks each item's **maximum posterior marginal** (the "centroid" or MPM estimator). In high dimensions the joint MAP can be a low-probability, unrepresentative point. Evaluation should state which loss it targets and report both.

### Cited Findings
- **Carvalho & Lawrence (2008)** (V, full text read). "Centroid estimation in discrete high-dimensional spaces with applications in biology," *PNAS* 105(9):3209–3214, doi:10.1073/pnas.0712329105.
  - **Theorem 1:** the centroid estimator minimizes posterior expected Hamming loss and is obtained by maximizing the marginal posterior probabilities of the components.
  - **When MAP misleads:** ML/MAP corresponds to 0-1 loss. In high dimensions the MAP point often has small posterior probability and can sit outside the main mass. In their RNA example, the most likely structure was not in the largest cluster for 55 of 100 mRNAs.
  - **Under exclusivity constraints** (Σθ_i ≤ 1 over index sets, as in one-to-one alignments; Theorem 2), the consensus estimate remains feasible. In practice, select the alternative with marginal > 0.5 per constraint, else abstain. If no marginal exceeds 0.5, the centroid estimate is empty, signalling that the data do not support a call.
  - **When they agree:** with independent dimensions, the centroid and MAP coincide.
  - Source: [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC2265131)
- **Marroquin, Mitter & Poggio (1987)** (K). "Probabilistic solution of ill-posed problems in computational vision," *JASA* 82(397):76–89, doi:10.1080/01621459.1987.10478393. Introduced the maximizer of posterior marginals (MPM) as the Bayes estimator under a per-site (Hamming-type) loss, in contrast with MAP under global 0-1 loss. — [doi](https://doi.org/10.1080/01621459.1987.10478393)

### Inferences
- **For a sign-to-value assignment with constraints** (e.g. each value used by at most one sign):
  - The joint MAP is the right report only if a single fully correct grid is the goal.
  - For "how many signs we got right", report per-sign marginal accuracy, using marginals computed *under the constraint* (e.g. by sampling assignments).
  - The constrained marginal-argmax with the > 0.5 rule (Carvalho & Lawrence) gives a feasible partial assignment with principled abstentions.
- **Score calibration on marginals.** Calibration (Section 5) should be assessed on the *marginal* posteriors. A joint MAP has no per-item probability attached.
- **Constraints can mask overconfidence.** A constraint propagates information across items, so overconfident per-item evidence (double counting) spreads into the joint solution. If calibration is good before applying the constraint and poor after, that points to the constraint model rather than to the layers. Check calibration both ways.

### Gaps
- No peer-reviewed treatment was found of calibration assessment for marginals of constrained (permutation or matching) posteriors specifically. The approach above combines Carvalho & Lawrence with standard calibration tools.
