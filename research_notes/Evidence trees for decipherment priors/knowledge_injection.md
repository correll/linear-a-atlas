# Injecting domain knowledge and noisy expert statements into latent-label models, and learning how much to trust each source

Scope: frameworks for constraining a probabilistic model of hidden labels (here: meanings of unknown signs/words) with expert statements of varying reliability and granularity; how each is fitted; guarantees; pitfalls; and a recommendation for Linear A-style "lore" (e.g. "oil was traded; oil is measured in liquid units; oil was stored in pithoi found in certain rooms").

Source note: the main texts were read in full (PDF text extracted) for Ganchev et al. 2010, Mann & McCallum 2010, Ratner et al. 2016, Ratner et al. 2017 (PVLDB), and Chang, Ratinov & Roth 2012. Ratner et al. 2019 (AAAI) was read from a full-text mirror of the published paper. Dawid & Skene 1979, Quadrianto et al. 2009, Bach et al. 2017, Liang et al. 2009 and O'Hagan et al. 2006 were checked against abstracts and bibliographic records only. All are peer-reviewed or book sources.

Full citations used below:
- Ganchev, K., Graça, J., Gillenwater, J., & Taskar, B. (2010). Posterior regularization for structured latent variable models. *JMLR* 11(67): 2001–2049. https://www.jmlr.org/papers/v11/ganchev10a.html
- Mann, G. S., & McCallum, A. (2010). Generalized expectation criteria for semi-supervised learning with weakly labeled data. *JMLR* 11(32): 955–984. https://www.jmlr.org/papers/v11/mann10a.html
- Quadrianto, N., Smola, A. J., Caetano, T. S., & Le, Q. V. (2009). Estimating labels from label proportions. *JMLR* 10(82): 2349–2374. https://www.jmlr.org/papers/v10/quadrianto09a.html
- Liang, P., Jordan, M. I., & Klein, D. (2009). Learning from measurements in exponential families. *Proc. 26th ICML*, pp. 641–648, ACM. doi:10.1145/1553374.1553457. https://mlanthology.org/icml/2009/liang2009icml-learning
- Chang, M.-W., Ratinov, L., & Roth, D. (2007). Guiding semi-supervision with constraint-driven learning. *Proc. 45th ACL*, pp. 280–287. https://aclanthology.org/P07-1036/
- Chang, M.-W., Ratinov, L., & Roth, D. (2012). Structured learning with constrained conditional models. *Machine Learning* 88: 399–431. doi:10.1007/s10994-012-5296-5. https://cogcomp.seas.upenn.edu/papers/ChangRaRo12.pdf
- Ratner, A. J., De Sa, C. M., Wu, S., Selsam, D., & Ré, C. (2016). Data programming: Creating large training sets, quickly. *NIPS 29*. https://proceedings.neurips.cc/paper/2016/hash/6709e8d64a5f47269ed5cea9f625f7ab-Abstract.html
- Ratner, A., Bach, S. H., Ehrenberg, H., Fries, J., Wu, S., & Ré, C. (2017). Snorkel: Rapid training data creation with weak supervision. *PVLDB* 11(3): 269–282. http://www.vldb.org/pvldb/vol11/p269-ratner.pdf (also extended in *The VLDB Journal* 29 (2020): 709–730; not re-read here)
- Bach, S. H., He, B., Ratner, A., & Ré, C. (2017). Learning the structure of generative models without labeled data. *Proc. 34th ICML*, PMLR 70: 273–282. https://proceedings.mlr.press/v70/bach17a.html
- Ratner, A., Hancock, B., Dunnmon, J., Sala, F., Pandey, S., & Ré, C. (2019). Training complex models with multi-task weak supervision. *Proc. AAAI* 33(01): 4763–4771. doi:10.1609/aaai.v33i01.33014763. https://ojs.aaai.org/index.php/AAAI/article/view/4403
- Dawid, A. P., & Skene, A. M. (1979). Maximum likelihood estimation of observer error-rates using the EM algorithm. *Applied Statistics (JRSS Series C)* 28(1): 20–28. doi:10.2307/2346806. https://ideas.repec.org/a/bla/jorssc/v28y1979i1p20-28.html
- O'Hagan, A., Buck, C. E., Daneshkhah, A., Eiser, J. R., Garthwaite, P. H., Jenkinson, D. J., Oakley, J. E., & Rakow, T. (2006). *Uncertain Judgements: Eliciting Experts' Probabilities*. Wiley (Statistics in Practice), Chichester. ISBN 9780470029992; doi:10.1002/0470033312. https://pureportal.coventry.ac.uk/en/publications/uncertain-judgements-eliciting-experts-probabilities/

---

## Posterior regularization (Ganchev, Graça, Gillenwater & Taskar 2010): constraints on posterior expectations and the link to EM

### Takeaway
Posterior regularization (PR) states knowledge as linear inequalities on *expected* constraint features under the posterior over hidden labels, `E_q[φ(X,Y)] ≤ b`, with optional slack. It fits the model by a modified EM whose E-step is a KL projection of the posterior onto that constraint set, solved in a dual with one variable per constraint. It is the cleanest general tool for "in aggregate" or coarse expert statements. It does not learn how much to trust a constraint: the strength (slack bound ε or penalty σ) is a hyperparameter.

### Cited Findings
- **Objective.** PR maximizes `J_Q(θ) = L(θ) − KL(Q ‖ p_θ(Y|X))`, where L is the marginal log-likelihood (plus an optional log-prior on θ) and the KL is the minimum KL from any q in the constraint set Q to the model posterior. The paper describes this as trading off likelihood against distance to the desired posterior subspace "(modulo getting stuck in local maxima)". [Ganchev et al. 2010, §2](https://www.jmlr.org/papers/v11/ganchev10a.html)
- **Constraint set with slack.** `Q = {q(Y) : ∃ξ, E_q[φ(X,Y)] − b ≤ ξ; ‖ξ‖_β ≤ ε}`. Setting ε = 0 gives hard inequality constraints in expectation. [Ganchev et al. 2010, Eq. 1](https://www.jmlr.org/papers/v11/ganchev10a.html)
- **Expectation, not certainty.** Constraints hold only in expectation: "there might be a labeling with nonzero probability that does not contain a verb". Enforcing a constraint on every labeling would require changing the model itself. [Ganchev et al. 2010, §2.1](https://www.jmlr.org/papers/v11/ganchev10a.html)
- **Why posteriors rather than parameter priors.** The authors argue that knowledge is easier to state about posteriors than as parameter priors or added model structure. The model "remains simple and tractable", and the constraints steer its parameters during learning. [Ganchev et al. 2010, §2.2](https://www.jmlr.org/papers/v11/ganchev10a.html)
- **Penalized slack.** Q must be non-empty, and with many or instance-specific constraints "it might not be easy to choose constraint values b and slack ε that lead to satisfiable constraints". The alternative is to penalize slack, `+ σ‖ξ‖_β`. The constrained and penalized forms "follow the same regularization path": for every ε there is a σ that gives identical θ. Any convex penalty works if the minimizing q is easy to compute. [Ganchev et al. 2010, §2.3](https://www.jmlr.org/papers/v11/ganchev10a.html)
- **EM relation.** Standard EM sets `q = p_θ(Y|X)` in the E-step. PR replaces it with `E′: q^{t+1} = argmin_{q∈Q} KL(q(Y) ‖ p_θt(Y|X))`. The M-step is unchanged, and the scheme is a minorization-maximization "akin to EM". [Ganchev et al. 2010, §2.6](https://www.jmlr.org/papers/v11/ganchev10a.html)
- **The projection is solved in the dual.** The primal solution is unique because KL is strictly convex, and it has the form `q*(Y) ∝ p_θ(Y|X) exp{−λ*·φ(X,Y)}`. The dual is tractable because it has one variable per expectation constraint, whereas the primal has one per labeling Y. It is solved by projected gradient, sentence by sentence or online. [Ganchev et al. 2010, §2.4 and Prop. 2.1](https://www.jmlr.org/papers/v11/ganchev10a.html)
- **Computational precondition.** Constraint features must be linear in expectation and decompose over the model's factorization; the paper calls linearity "computationally important". [Ganchev et al. 2010, §2.2](https://www.jmlr.org/papers/v11/ganchev10a.html)
- **Pitfall: constraints can be satisfied regardless of the data.** For a discriminative model with no labeled data and no parameter prior, the objective "is optimized (equal to zero) for any p_θ(Y|X) ∈ Q". Constraints then decide the answer, with no data likelihood to push back. [Ganchev et al. 2010, §2.8](https://www.jmlr.org/papers/v11/ganchev10a.html)
- **Decoding.** Decoding from the projected posterior `argmin_{q∈Q} KL(q‖p_θ)` instead of `p_θ(Y|X)` "tends to improve performance" when the constraint inputs are available at test time. [Ganchev et al. 2010, §3](https://www.jmlr.org/papers/v11/ganchev10a.html)
- **Unification.** PR relates the other frameworks:
  - CoDL approximates slack-penalized PR, with q restricted to point masses (hard EM).
  - GE's variational approximation (Bellare et al. 2009, "alternating projections") "is identical to the slack-penalized version of PR".
  - Liang et al.'s Bayesian measurements are intractable for almost any noise model. A variational approximation plus Jensen's inequality gives PR; moving the expectation inside the noise model gives GE, and Gaussian noise corresponds to squared-L2 GE.
  [Ganchev et al. 2010, §4 and Fig. 3](https://www.jmlr.org/papers/v11/ganchev10a.html)
- **Example constraints from the paper's applications:** bijectivity (each hidden state used at most once in expectation), symmetry or agreement between two models, group sparsity of posterior moments, cross-lingual projection, and "at least one verb per sentence in expectation". [Ganchev et al. 2010, abstract and §§5–8](https://www.jmlr.org/papers/v11/ganchev10a.html)

### Inferences
- PR handles coarse statements naturally. A statement about a *group* of labels becomes a constraint feature that sums indicator functions over that group. For example, "signs co-occurring with liquid-measure fractions denote liquids" can be written as `E_q[Σ_{s∈LiquidCtx} 1(meaning(s) ∉ LIQUIDS)] ≤ ε`.
- Abstention is implicit in PR: a statement that is silent about a sign contributes no constraint feature for it.
- PR has no built-in estimate of source reliability. Each statement's slack ε (or penalty σ) acts as a hand-set trust level. Trust has to be learned outside PR, for example by fitting σ on held-out anchors or by putting a hierarchical prior on it.
- The "zero objective for any p in Q" result is a warning for decipherment, where little or no labeled data exists. If the likelihood term is weak, as with a small corpus, the constraints can settle the answer on their own. The fitted output would then show only what the lore asserted, not what the corpus supports. Report prior-only and data-only fits next to the joint fit.

### Gaps
- PR provides no learning-theoretic guarantee: no consistency or sample-complexity result under misspecified constraints. Only monotone improvement of the objective (a property of EM) and non-convexity caveats were found.
- No peer-reviewed source was found that estimates per-constraint slack or reliability within PR without labeled data.

---

## Generalized expectation (GE) criteria (Mann & McCallum 2008/2010), label proportions, and expectation constraints

### Takeaway
GE adds to the training objective a score, usually a KL divergence, between a human-supplied target expectation and the model's expectation over unlabeled data. Typical targets are label proportions ("label regularization") or labeled features (p(label | feature)). Mann & McCallum report that it tolerates fairly large errors in the targets. Learning from label proportions (Quadrianto et al. 2009) is the closely related case where several bags with known proportions are given, and it has consistency guarantees.

### Cited Findings
- **Definition.** A GE criterion is an objective term that scores values of a model expectation: `G(θ;U) = S(E_U[E_{p(y|x;θ)}[G(x,y)]])`. The paper uses the KL form `D(g̃ ‖ E_U[p(y|x;θ) G(x,y)])` combined with the log-likelihood, `O = L(θ;D) + G(θ;U)`. GE can also be the sole criterion. [Mann & McCallum 2010, §3](https://www.jmlr.org/papers/v11/mann10a.html)
- **What GE can encode.**
  - Expectations over global properties, such as label marginals.
  - Constraints on individual instances.
  - Expectations "more expressive than the base model can model directly", such as a three-label sequence in a first-order CRF.
  - Targets drawn from "human intuition" or from other data sources rather than training counts.
  - Preferences on only a subset of features, leaving the rest unconstrained.
  [Mann & McCallum 2010, §3](https://www.jmlr.org/papers/v11/mann10a.html)
- **Label regularization.** With G = 1(y) and target p̃(y), GE "does not force the conditional label distribution for each instance to conform… but rather… in aggregate over all instances". [Mann & McCallum 2010, §3](https://www.jmlr.org/papers/v11/mann10a.html)
- **Robustness to noisy targets.** The authors smoothed true class proportions toward uniform. When the majority-class probability dropped from 84% to 80% there was "almost no loss", and at 61% "only a slight loss". They conclude that "relatively large changes (of 20% absolute, 27% relative) can be tolerated without major losses in accuracy". [Mann & McCallum 2010, §5.3](https://www.jmlr.org/papers/v11/mann10a.html)
- **Hyperparameter sensitivity.** λ (the GE weight) and temperature "have a wide plateau over which their performance is stable", but "at some extreme values… performance degrades, and can drop below supervised performance". [Mann & McCallum 2010, §5.4](https://www.jmlr.org/papers/v11/mann10a.html)
- **Reported results.** Label regularization outperformed entropy regularization, naive Bayes EM, a graph-based method and a cluster-kernel SVM in their maxent experiments. CRFs gained 1–8% over supervised-only training. GE runs in linear time in the number of unlabeled examples. [Mann & McCallum 2010, §7](https://www.jmlr.org/papers/v11/mann10a.html)
- **Cost on structured models.** The GE gradient needs the covariance between model features and constraint features. This "usually squares the running time of the dynamic program". Bellare et al.'s variational form, which is equivalent to slack-penalized PR, avoids that cost. [Ganchev et al. 2010, §4.2](https://www.jmlr.org/papers/v11/ganchev10a.html); Mann & McCallum also note that the CRF gradient "requires the use of a specialized dynamic program" [Mann & McCallum 2010, §7](https://www.jmlr.org/papers/v11/mann10a.html)
- **Learning from label proportions.** Given several sets of unlabeled observations with known label proportions, Quadrianto et al. give estimators that are consistent and "recover the correct labels with high probability, in a uniform convergence sense". [Quadrianto et al. 2009](https://www.jmlr.org/papers/v10/quadrianto09a.html) Ganchev et al. describe this as GE with constraint values b taken from empirical estimates. [Ganchev et al. 2010, §4.2](https://www.jmlr.org/papers/v11/ganchev10a.html)
- **Bayesian measurements.** Liang, Jordan & Klein (2009) treat constraint values as noisy "measurements" in a Bayesian decision-theoretic framework, fitted by variational inference that exploits exponential-family duality. [Liang et al. 2009](https://mlanthology.org/icml/2009/liang2009icml-learning) In this view the noise model on the measurement *is* the trust level: Gaussian noise gives squared-L2 GE. [Ganchev et al. 2010, §4.3](https://www.jmlr.org/papers/v11/ganchev10a.html)

### Inferences
- GE fits "expected proportions and frequencies" type lore. For example: "most commodity logograms on pithos-room tablets are liquids", or "about X% of HT tablets record grain". Each is a target distribution over a group of labels, possibly computed only on the subset of documents the statement covers.
- The measurement view (Liang et al.) is the principled place for *uncertain* lore. Give each statement an explicit noise variance that encodes trust, and put a hyperprior on that variance so trust can be learned. This is not a packaged method; it is an extension the noise-model formulation allows.
- The robustness result (20% absolute error tolerated) comes from text and POS tasks with thousands of examples. It does not transfer automatically to a tiny corpus where constraints dominate.

### Gaps
- The full text of Quadrianto et al. was not read, so its precise assumptions are unverified here (e.g. requirements on the number of bags and their proportions, and conditional independence of features and bag given label).
- No source was found that learns GE target reliabilities jointly from data without labels.

---

## Constraint-driven learning (CoDL) and constrained conditional models (CCMs) (Chang, Ratinov & Roth 2007, 2012)

### Takeaway
CCMs add declarative constraints, each with a non-negative penalty ρ_k, to a linear model. Hard constraints (ρ = ∞) restrict the feasible set; soft constraints are penalized by a violation distance. Inference is a constrained argmax, often solved by integer linear programming (ILP) or A*. CoDL is the semi-supervised fitting procedure: hard EM that labels unlabeled data with constrained inference, then interpolates the result with the supervised model. Penalties can be set by hand, set to ∞, or estimated from violation rates in labeled data. CoDL has no mechanism for learning them without labels.

### Cited Findings
- **Objective.** `f(x,y) = Σ_i w_i φ_i(x,y) − Σ_k ρ_k d_{C_k}(x,y)`, with prediction `y* = argmax_{y∈Y(x)} f`. Constraints split into hard H, which restrict the feasible set `Ȳ(x) = {u : C_k(x,u)=0 ∀C_k∈H}`, and soft S, which are penalized. [Chang et al. 2012, §2, Eqs. 3–4](https://cogcomp.seas.upenn.edu/papers/ChangRaRo12.pdf)
- **Penalties.** Because constraints are expected to hold most of the time, the authors fix penalties or treat them separately from feature weights; when the knowledge is certain, ρ is set to ∞. Penalties must be positive, which yields an admissible A* heuristic for exact inference with non-local constraints. [Chang et al. 2012, §2](https://cogcomp.seas.upenn.edu/papers/ChangRaRo12.pdf)
- **Estimating penalties.** In the HMM-CCM variant, penalties are estimated from labeled data as log-odds of constraint satisfaction, `ρ_k = −log [P(C_k=1)/P(C_k=0)]`, i.e. from how often each constraint is violated in the data. [Chang et al. 2012, §3, Eq. 11 and Alg. 1](https://cogcomp.seas.upenn.edu/papers/ChangRaRo12.pdf)
- **Inference.** Constrained inference is formulated as an ILP (citing Roth & Yih 2004–2007 among others). "Although ILP can be intractable", it is practical in many NLP settings. A* with the penalty-based admissible heuristic is the exact alternative. [Chang et al. 2012, §2.2.1](https://cogcomp.seas.upenn.edu/papers/ChangRaRo12.pdf)
- **CoDL algorithm.** The model is initialized from labeled data L, then repeated: label each unlabeled x with `argmax_y wᵀΦ(x,y) − Σ ρ_k d_{C_k}(x,y)`, retrain, and set `(w,ρ) = γ(w₀,ρ₀) + (1−γ) learn(T)`. "In the absence of constraints, CoDL reduces to 'hard-EM'." [Chang et al. 2012, §3.3, Alg. 2](https://cogcomp.seas.upenn.edu/papers/ChangRaRo12.pdf); originally [Chang et al. 2007](https://aclanthology.org/P07-1036/)
- **Hard-constraint pitfall.** Using ρ = ∞ removes the need to learn penalties, but the model "always enforces the constraints, which can in fact be violated in the gold data". [Chang et al. 2012, §3.4](https://cogcomp.seas.upenn.edu/papers/ChangRaRo12.pdf)
- **When constraints help most.** Prior knowledge "is especially important when the number of labeled instances is small". [Chang et al. 2012, §2](https://cogcomp.seas.upenn.edu/papers/ChangRaRo12.pdf)
- **Relation to PR.** Ganchev et al. show CoDL approximates slack-penalized PR with q restricted to single labelings, i.e. a hard-EM version of PR. [Ganchev et al. 2010, §4.1](https://www.jmlr.org/papers/v11/ganchev10a.html)

### Inferences
- CCMs suit *logical* lore that holds per instance: "a sign followed by a liquid-measure fraction denotes a liquid", or "the same sign cannot be both a numeral and a commodity". An ILP over sign-to-meaning assignments can enforce one-to-one or at-most-k mappings, and exclusivity.
- Hard-EM (CoDL) commits to a single labeling per iteration. With very few examples, that can lock in early mistakes. Soft PR is safer when the posterior is genuinely multimodal, as it will be for undeciphered signs.
- Estimating ρ from violation rates needs labeled data. In decipherment the only "labels" are the small set of signs with secure readings (Linear B-shared phonetic values, pictographic logograms, numerals and fractions). Those could serve as a calibration set, but they are not a random sample of signs.

### Gaps
- No peer-reviewed treatment was found of learning CCM penalties purely from unlabeled data.

---

## Weak supervision and data programming (Ratner et al. 2016; Snorkel 2017/2020; Bach et al. 2017; multi-task 2019): combining noisy sources with unknown accuracies and correlations

### Takeaway
Data programming treats each heuristic (labeling function, LF) as a noisy voter that may abstain. A generative model of LF agreements and disagreements on *unlabeled* data estimates each source's accuracy, and optionally its correlations, with no ground truth. The resulting probabilistic labels then train a noise-aware end model. This is the closest analog to "each lore statement is a source whose trust must be learned".

Its guarantees assume many sources (m ≥ 2000 in the simplified theorem), many unlabeled items, overlap between sources, and a correctly specified dependency structure. Correlated sources that are not modeled can grossly distort the estimated accuracies. Multi-task weak supervision (2019) explicitly supports sources that label coarse groups of classes.

### Cited Findings
- **Independent model.** Each LF λ_i outputs Λ_i ∈ {−1, 0, 1}, where 0 = abstain. It labels with probability β_i (coverage) and is correct with probability α_i: `μ_{α,β}(Λ,Y) = ½ Π_i [β_iα_i 1{Λ_i=Y} + β_i(1−α_i) 1{Λ_i=−Y} + (1−β_i) 1{Λ_i=0}]`. Parameters are fit by maximum marginal likelihood over unlabeled data using SGD. [Ratner et al. 2016, §3](https://proceedings.neurips.cc/paper/2016/hash/6709e8d64a5f47269ed5cea9f625f7ab-Abstract.html)
- **Guarantee and its conditions.** Theorem 1 requires three things: (4) the true distribution lies in the model family; (5) `y ⊥ f(x) | λ(x)`, i.e. the LFs carry all label information; and (6) bounded generalization risk of the end model. The simplified statement also assumes m ≥ 2000 LFs and fixes 0.3 ≤ β_i ≤ 0.5 and 0.8 ≤ α_i ≤ 0.9 ("roughly consistent with our applied experience"). Under these, O(1) labeling functions and Õ(ε⁻²) unlabeled examples suffice, the same asymptotic scaling as supervised learning. The authors contrast this with crowdsourcing, where "the number of workers m tends to infinity". [Ratner et al. 2016, §3, Thm 1](https://proceedings.neurips.cc/paper/2016/hash/6709e8d64a5f47269ed5cea9f625f7ab-Abstract.html)
- **User-specified dependencies.** Users can supply an LF dependency graph with types *similar*, *fixing* (λ2 labels only when λ1 does, disagrees, and is right), *reinforcing* and *exclusive*. These are fit by SGD with Gibbs sampling, and Theorem 2 gives the same Õ(ε⁻²) scaling. [Ratner et al. 2016, §4](https://proceedings.neurips.cc/paper/2016/hash/6709e8d64a5f47269ed5cea9f625f7ab-Abstract.html)
- **Correlation pitfall (worked example).** Take 10 LFs: 5 perfectly correlated with 50% accuracy, and 5 conditionally independent with 99% accuracy. Under the independent model, the maximum-likelihood estimates are α̂ = 100% for the correlated LFs and β̂ = 50% for the good ones, which is fully inverted. Snorkel calls the failure mode "double counting". [Ratner et al. 2017 (PVLDB), §3.2, Example 3.1](http://www.vldb.org/pvldb/vol11/p269-ratner.pdf)
- **Where correlations come from.** Observed sources of correlated LFs include "variations of each other", "correlated inputs", and "correlated sources of knowledge, such as distant supervision from overlapping knowledge bases". [Ratner et al. 2017, §3.2](http://www.vldb.org/pvldb/vol11/p269-ratner.pdf)
- **Structure learning.** Bach et al. maximize ℓ1-regularized marginal pseudolikelihood to choose dependencies without labels. The unlabeled data needed "scales sublinearly in the number of possible dependencies". The method is about 100× faster than maximum likelihood, picks about ¼ as many extraneous dependencies, and gave +1.5 F1 on average in applications. [Bach et al. 2017](https://proceedings.mlr.press/v70/bach17a.html) In Snorkel it depends on a selection threshold ε that trades accuracy against compute. [Ratner et al. 2017, §3.2](http://www.vldb.org/pvldb/vol11/p269-ratner.pdf)
- **When modeling accuracies beats majority vote.** It depends on label density (non-abstaining votes per item). In the low-density regime, where few items get more than one non-abstaining vote, even an optimal weighted vote rarely differs from majority vote, because disagreements are rare. At high density, unweighted majority vote converges exponentially to optimal. The benefit is greatest at medium density. Snorkel's optimizer predicted the generative-model advantage to within 2.16 accuracy points. [Ratner et al. 2017, §3.1](http://www.vldb.org/pvldb/vol11/p269-ratner.pdf)
- **Coarse and fine sources (multi-task weak supervision).** The user supplies a task graph whose logical relations (e.g. subsumption PERSON → DOCTOR) define a *feasible set* of label vectors. Each source has a coverage set of tasks it labels, and abstention is the all-zeros vector. Because "sources often label multiple tasks implicitly due to the constraints of the task structure", a coarse source also gives signal about fine tasks. Accuracies are recovered by matrix completion on the inverse covariance of source outputs, exploiting zeros where the source dependency graph has no edge. Estimation error scales as n^(−1/2) in unlabeled points. Identifiability is checkable from the graph and needs symmetry-breaking: either assume sources are non-adversarial, or have one source conditionally independent of all others. Reported results: +20.2 points over supervised, +6.8 over majority vote, and +4.1 over single-task data programming. [Ratner et al. 2019, AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/4403)
- **Practitioner experience.** In a user study, subject-matter experts built models 2.8× faster with Snorkel. Specifying dependency structures by hand proved impractical because users found them hard to state and they changed as LFs were edited. [Ratner et al. 2017, abstract and §3.2](http://www.vldb.org/pvldb/vol11/p269-ratner.pdf)

### Inferences
- **Mapping to lore.** Each expert statement becomes an LF over (sign or word, candidate meaning class) pairs. The statement votes for a meaning class where it applies and abstains elsewhere. Coarse statements, such as "this sign is some liquid commodity", map onto the multi-task feasible-set machinery: a fine meaning (OIL) implies the coarse class (LIQUID).
- **Hard regime for Linear A lore.** There are few statements (tens, not thousands), and each covers a small subset of signs, so label density is low. Theory says that in this regime learned accuracies barely differ from majority vote. Trust estimates will be weak and possibly unidentifiable unless sources overlap substantially.
- **Correlated lore.** Lore statements often share an upstream origin: Linear B analogies, one excavation report, one scholar's reading. Such statements are correlated sources. Under an independence model they will be double-counted and their accuracies over-estimated, exactly as in Example 3.1. Record each statement's provenance (which publication or inference chain it came from) and model shared-origin statements as dependent, or collapse them into one source.

### Gaps
- No peer-reviewed result was found that gives guarantees for data programming with very few sources (m around 10–50) and very small n. The m ≥ 2000 simplification in Theorem 1 is not justified for that regime. The full-theorem scaling in m is in the 2016 appendix, which was not checked.
- The 2020 *VLDB Journal* extension of Snorkel (vol. 29, pp. 709–730) was not re-read here.

---

## Dawid & Skene (1979): combining noisy annotators, conditional independence, and correlated sources

### Takeaway
Dawid & Skene is the original latent-class model for combining raters without ground truth. Each rater has a full confusion matrix (per-class error rates), the true class is latent, and EM yields maximum-likelihood estimates. Its core assumption is that raters err independently given the true class. Data programming's independent model is a simplified, symmetric-accuracy relative with explicit abstention. When raters are correlated, the same double-counting failure demonstrated for Snorkel applies.

### Cited Findings
- **Model and fitting.** The paper addresses errors in patient records. It estimates "individual error-rates" for polytomous categories "even when the patient's 'true' response is not available". EM is "a slow but sure way" to the maximum-likelihood estimates, and the paper describes the method's limitations. [Dawid & Skene 1979, abstract (via RePEc)](https://ideas.repec.org/a/bla/jorssc/v28y1979i1p20-28.html)
- **Relation to data programming.** Ratner et al. place their independent LF model alongside crowdsourcing work on modeling expert accuracies, noting they are "considered equivalent in the independent case". The difference is the regime: crowdsourcing theory lets the number of workers m → ∞, while data programming holds m fixed as the dataset grows. [Ratner et al. 2016, §§2–3](https://proceedings.neurips.cc/paper/2016/hash/6709e8d64a5f47269ed5cea9f625f7ab-Abstract.html)
- **What happens under correlation.** Under an independence (Dawid & Skene-style) model, perfectly correlated poor sources are estimated as near-perfect and good independent sources as coin-flips. [Ratner et al. 2017, Example 3.1](http://www.vldb.org/pvldb/vol11/p269-ratner.pdf) Explicit dependency modeling [Ratner et al. 2016, §4](https://proceedings.neurips.cc/paper/2016/hash/6709e8d64a5f47269ed5cea9f625f7ab-Abstract.html) or learned structure [Bach et al. 2017](https://proceedings.mlr.press/v70/bach17a.html) is the remedy.

### Inferences
- A Dawid & Skene confusion matrix per source is more expressive than a single accuracy α. It can capture "this scholar systematically reads wine where it is oil". That expressiveness costs many more parameters, which a few hundred tablets cannot support. Use the single-accuracy or class-symmetric version, or a hierarchical prior on confusion matrices.
- EM for these models is non-convex and has label-switching symmetry. It needs either a non-adversarial assumption (accuracy > chance) or anchors to fix the labeling, consistent with the symmetry-breaking condition in Ratner et al. 2019.

### Gaps
- The full text of Dawid & Skene 1979 was not read. Details of their identifiability discussion and stated limitations are unverified here.
- Spectral or provably consistent Dawid & Skene estimators (e.g. Zhang, Chen, Zhou & Jordan, *JMLR* 2016) and Bayesian classifier combination with correlated workers were not retrieved, so they are not cited.

---

## Bayesian priors from expert knowledge and prior elicitation (O'Hagan et al. 2006)

### Takeaway
Formal elicitation (O'Hagan et al. 2006) is the established route for turning expert judgements into probability distributions. In this setting it fits best for (a) per-source reliability priors (e.g. a Beta prior on each statement's accuracy) and (b) class-proportion priors. PR and GE argue that knowledge about *outputs* (posterior expectations) is easier for experts to state than priors on model *parameters*. Liang et al. (2009) reconcile the two by treating constraint values as noisy Bayesian measurements.

### Cited Findings
- **Bibliographic record.** *Uncertain Judgements: Eliciting Experts' Probabilities* (Wiley, 2006, Statistics in Practice) covers turning expert knowledge into probability distributions. It is aimed at statisticians, psychologists and risk analysts. [O'Hagan et al. 2006 (Coventry record)](https://pureportal.coventry.ac.uk/en/publications/uncertain-judgements-eliciting-experts-probabilities/); [Wiley TOC](https://gov.wiley.com/WileyCDA/WileyTitle/productCd-0470029994,descCd-tableOfContents.html)
- **Posteriors versus parameter priors.** Ganchev et al. argue that prior knowledge is "much more difficult to specify as priors on model parameters". PR "incorporates data-dependent constraints that" are hard to encode as Bayesian parameter priors. [Ganchev et al. 2010, §§1–2](https://www.jmlr.org/papers/v11/ganchev10a.html)
- **Bayesian measurements.** Liang et al. (2009) treat parameters and measured constraint values b as random variables, use a measurement noise model `p_N(b | φ(X,Y))`, and take the posterior mode. Exact inference is intractable for almost all noise models, so approximations lead back to PR or GE. [Ganchev et al. 2010, §4.3](https://www.jmlr.org/papers/v11/ganchev10a.html); [Liang et al. 2009](https://mlanthology.org/icml/2009/liang2009icml-learning)

### Inferences
- Use elicitation for the *trust* layer, not for meanings directly. Ask each expert, or derive from each statement's evidential basis, a prior on that statement's reliability. That prior can be a Beta distribution on α_i, or a prior on the PR slack or the GE noise variance. The weak-supervision model then updates it from agreement patterns.
- Under low label density, little updating will happen. The elicited reliability prior will largely determine the result, so it must be documented and sensitivity-tested.

### Gaps
- The book's contents were not read here: its specific protocols (e.g. quantile or bisection elicitation, the SHELF-style group procedure) and its findings on expert over-confidence. A report writer should not attribute specific procedures to it without checking.
- No peer-reviewed decipherment paper was verified that uses formally elicited priors. Snyder, Barzilay & Knight 2010, "A statistical model for lost language decipherment", *Proc. 48th ACL*, pp. 1048–1057 ([ACL Anthology](https://aclanthology.org/P10-1107/)), is the canonical Bayesian decipherment reference. Its prior structure was **not** verified in this pass.

---

## Coarse statements, abstention, and a recommendation for expert lore constraining unknown sign meanings

### Takeaway
No single framework covers everything. Hard logical facts become feasible-set constraints, as in CCMs or the multi-task task graph. Aggregate and proportional statements become PR or GE expectation constraints with slack. Each lore statement, as a fallible source with abstention, becomes a weak-supervision source whose reliability is learned where sources overlap and otherwise comes from an elicited prior. Correlated provenance must be modeled explicitly, and the fit validated against held-out secure anchors.

### Cited Findings: how each framework handles coarse statements and abstention
- **PR.** Arbitrary linear constraint features over posterior expectations. A coarse statement is a sum over the label group, and a source that says nothing contributes no feature. Satisfaction is only in expectation. [Ganchev et al. 2010, §2](https://www.jmlr.org/papers/v11/ganchev10a.html)
- **GE.** Constraints can be on a subset of features, "leave others unconstrained", or on "marginal distributions larger than model factors", so coarse targets are native. [Mann & McCallum 2010, §3](https://www.jmlr.org/papers/v11/mann10a.html)
- **CCM.** Hard constraints define a feasible set and soft ones carry penalties ρ ≥ 0. Abstention means the constraint does not fire (d_C = 0). [Chang et al. 2012, §2](https://cogcomp.seas.upenn.edu/papers/ChangRaRo12.pdf)
- **Data programming and Snorkel.** Explicit abstain value 0 with coverage parameter β_i. [Ratner et al. 2016, Eq. 1](https://proceedings.neurips.cc/paper/2016/hash/6709e8d64a5f47269ed5cea9f625f7ab-Abstract.html)
- **Multi-task weak supervision.** Coarse sources label a coarse task, and the task graph's feasible set transfers their signal to fine tasks. Abstention is the all-zero vector. [Ratner et al. 2019](https://ojs.aaai.org/index.php/AAAI/article/view/4403)
- **Low coverage limits trust estimation.** When few items receive more than one non-abstaining vote, learned weighting cannot beat majority vote. [Ratner et al. 2017, §3.1](http://www.vldb.org/pvldb/vol11/p269-ratner.pdf)

### Inferences: recommended replicable method (synthesis, not drawn from a single source)

**1. Encode each statement in the weakest form it supports.**
- **Hard (feasible-set) constraints:** only for definitional or structural facts the team treats as certain. Examples: numerals and fraction signs are not commodity words; a sign directly followed by a liquid-measure fraction belongs to the measured-commodity class. Implement them as the CCM feasible set, or as the multi-task task graph (OIL ⊂ LIQUID ⊂ COMMODITY) [Chang et al. 2012](https://cogcomp.seas.upenn.edu/papers/ChangRaRo12.pdf); [Ratner et al. 2019](https://ojs.aaai.org/index.php/AAAI/article/view/4403). Keep this set minimal, because hard constraints cannot be overruled by data [Chang et al. 2012, §3.4](https://cogcomp.seas.upenn.edu/papers/ChangRaRo12.pdf).
- **Expectation constraints with slack (PR or GE):** for aggregate claims. Examples: "oil was traded", meaning some sign in trade or commodity contexts denotes oil, so the expected number of OIL assignments among commodity signs is ≥ 1. "Pithos rooms store liquids", meaning that on tablets from rooms with pithoi the expected share of liquid-class commodity signs is ≥ b, with slack ε. Treat ε or σ as that statement's trust parameter.
- **Labeling-function sources with abstention:** for claims that vote per instance. Example: the pithos-room LF votes LIQUID for commodity signs on tablets from those rooms and abstains elsewhere. These have learnable accuracies where they overlap with other sources.

**2. Model provenance.** Tag every statement with its evidential root: a Linear B analogy, an archaeological find context, iconography, or a specific scholar. Add dependency edges, or merge sources, for shared roots. This avoids the double-counting inversion in [Ratner et al. 2017, Example 3.1](http://www.vldb.org/pvldb/vol11/p269-ratner.pdf).

**3. Set trust priors explicitly.**
- Elicit a reliability prior per statement, such as a Beta distribution on accuracy or a scale for slack, following formal elicitation practice [O'Hagan et al. 2006](https://pureportal.coventry.ac.uk/en/publications/uncertain-judgements-eliciting-experts-probabilities/).
- Learn reliabilities only where label density (overlap) supports it. Otherwise report them as prior-dominated [Ratner et al. 2017, §3.1](http://www.vldb.org/pvldb/vol11/p269-ratner.pdf).
- Break label-switching symmetry with a non-adversarial assumption or anchors [Ratner et al. 2019](https://ojs.aaai.org/index.php/AAAI/article/view/4403).

**4. Fit.** Use PR-EM: the E-step projects the sign-meaning posterior onto the lore constraint set via the dual, and the M-step updates the corpus model [Ganchev et al. 2010, §2.6](https://www.jmlr.org/papers/v11/ganchev10a.html). Prefer soft EM to CoDL-style hard EM, so that multiple candidate meanings stay alive.

**5. Validate.**
- **Held-out anchors:** hold out signs with secure values (pictographic logograms, shared Linear B phonetic values, numerals) and test whether the lore-plus-corpus model recovers them.
- **Leave-one-source-out ablation:** remove each statement and report how the posterior for each target sign moves. This is the per-statement "influence" an evidence tree needs.
- **Strength sweep:** sweep slack or strength and check for the stable plateau that Mann & McCallum observed [Mann & McCallum 2010, §5.4](https://www.jmlr.org/papers/v11/mann10a.html). A result that exists only at one strength setting is fragile.
- **Prior-only versus data-only versus joint fits:** given the PR result that constraints alone can fully determine the solution [Ganchev et al. 2010, §2.8](https://www.jmlr.org/papers/v11/ganchev10a.html), any reading that appears only in the prior-only and joint fits, and not in the data-only fit, is asserted by the lore, not discovered.

**Open risks to flag rather than default:**
- No framework here gives guarantees for tens of sources over a corpus of a few hundred short documents.
- Hand-chosen slack and penalty values are unavoidable.
- Elicited reliabilities may be over-confident.

### Gaps
- No peer-reviewed study was found that applies weak supervision, PR, or GE specifically to decipherment of an unknown script with archaeological-context constraints. The recommendation is a synthesis.
- Probabilistic Soft Logic and hinge-loss MRFs (Bach, Broecheler, Huang & Getoor, *JMLR* 2017) and Markov Logic Networks (Richardson & Domingos, *Machine Learning* 2006) are relevant weighted-rule frameworks with learnable rule weights, but they were not retrieved or verified in this pass. A report writer should not cite their specifics from these notes.
