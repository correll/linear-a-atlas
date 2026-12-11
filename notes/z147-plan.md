# Z147 work queue: the lore-prior corpus model (owner, 11 Dec 2026)

Big picture: a method paper. A probabilistic model of the Linear A corpus with global optimisation, lore and
geography as priors, tested on held-out lore. Linear B not used; preprints not sources. One step per 5-minute
wake-up; tick a step when done (with commit hash); pre-register in CLAUDE.md before any test runs.

## Queue
- [x] Q1 Curated lore statements (data/lore_statements.json, 28) - 5c2f77f
- [x] Q2 Site-level lore and iconography (data/lore_site_statements.json, data/lore_iconography.json) - ba17d22
- [~] Q3 (in progress: Kanta et al. 2024 Anetaki and Del Freo et al. 2022 PK Za 28 done, L24-L25; Perna 2014 in KE-RA-ME-JA done, L26-L29; Schoep 2002 via the Nikoloudis review done, L30-L35 and L14 notes; Hallager 'sealing without seals' is a working paper, excluded as P02; Del Freo rapport 2016-2021 done, L36-L38 and caveats on L18, L26; Salgarella 2025 Cambridge Element section 6 done, L39-L45; still to mine: its sections 7.1 (reading a tablet), 7.2 (libation formula), 8.2 (morphology, transaction words), 9 (unresolved questions)) More lore from local peer-reviewed texts not yet mined: Del Freo rapports, Kanta et al. (Anetaki), Kerameja (birth of administration), the Schoep 2002 review, the CUP chapter, Hallager (sealings without seals). Statements tied to documents or recurring words, with page or section.
- [ ] Q4 Verify the unverified switches (human sacrifice, goddess, palace economy, bull sacrifice) against peer-reviewed sources available locally or by web search; record what each source says, paraphrased, with the reference.
- [ ] Q5 Data assembly (analysis/co/z147_data.py): recurring words (2+ documents), every occurrence's observables (slot, number, goods sign, object class, find-context class, site, scribe), concept candidates per word by register, the lore factors compiled into (word, concept) score terms with their statement ids.
- [ ] Q6 Model (analysis/co/z147_model.py): score = emission through kinds (Z145) + lore factors (1 log-unit each, fixed) + geography (G01, G02, G04); Gibbs marginals; MAP by CP-SAT (cloud, OR-Tools).
- [ ] Q7 T1 held-out lore (pre-registered in Z147).
- [ ] Q8 T2 scenario evidence ratios for the three switches.
- [ ] Q9 T3 sensitivity of the readings to each switch and to the unverified site lore.
- [ ] Q10 T4 update demonstration (remove and re-add documents).
- [ ] Q11 Methods write-up for the paper (a doc), with the held-out-lore results as the main table.
