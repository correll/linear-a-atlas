# Z147 work queue: the lore-prior corpus model (owner, 11 Dec 2026)

Big picture: a method paper. A probabilistic model of the Linear A corpus with global optimisation, lore and
geography as priors, tested on held-out lore. Linear B not used; preprints not sources. One step per 5-minute
wake-up; tick a step when done (with commit hash); pre-register in CLAUDE.md before any test runs.

## Queue
- [x] Q1 Curated lore statements (data/lore_statements.json, 28) - 5c2f77f
- [x] Q2 Site-level lore and iconography (data/lore_site_statements.json, data/lore_iconography.json) - ba17d22
- [x] Q3 (done 11 Dec 06:2xZ: L24-L57 from Kanta et al. 2024, Del Freo et al. 2022, Perna 2014, Schoep 2002 via Nikoloudis, Del Freo 2024, Salgarella 2025; P02 Hallager working paper excluded; statements based on Linear B comparison carry basis=linear_b_comparison so the model can leave them out) More lore from local peer-reviewed texts not yet mined: Del Freo rapports, Kanta et al. (Anetaki), Kerameja (birth of administration), the Schoep 2002 review, the CUP chapter, Hallager (sealings without seals). Statements tied to documents or recurring words, with page or section.
- [x] Q4 (done 11 Dec: L11 Marinatos 1986 + sarcophagus (late); L12 Wall et al. 1986 BSA 81 + Anemospilia dispute; L13 Eller 2012 JMA; L14 Schoep/Nikoloudis + Christakis 2011 AJA; L35 Schoep. Open: sanctuary faunal reports for L11) Verify the unverified switches (human sacrifice, goddess, palace economy, bull sacrifice) against peer-reviewed sources available locally or by web search; record what each source says, paraphrased, with the reference.
- [~] Q5 (in progress: T1 hold-out units fixed in data/z147_bindings.json and CLAUDE.md before any model code; concepts total/assessment/balance added; analysis/co/z147_data.py written: 151 recurring types, 528 occurrences, bound words per unit (8 testable secure units); next: compile the lore factors (statement -> (word, concept) score terms incl. geography G01-G04 and the scribe/roundel couplings L15, L36) into the same file) Data assembly (analysis/co/z147_data.py): recurring words (2+ documents), every occurrence's observables (slot, number, goods sign, object class, find-context class, site, scribe), concept candidates per word by register, the lore factors compiled into (word, concept) score terms with their statement ids.
- [ ] Q6 Model (analysis/co/z147_model.py): score = emission through kinds (Z145) + lore factors (1 log-unit each, fixed) + geography (G01, G02, G04); Gibbs marginals; MAP by CP-SAT (cloud, OR-Tools).
- [ ] Q7 T1 held-out lore (pre-registered in Z147).
- [ ] Q8 T2 scenario evidence ratios for the three switches.
- [ ] Q9 T3 sensitivity of the readings to each switch and to the unverified site lore.
- [ ] Q10 T4 update demonstration (remove and re-add documents).
- [ ] Q11 Methods write-up for the paper (a doc), with the held-out-lore results as the main table.
