# Z147 work queue: the lore-prior corpus model (owner, 11 Dec 2026)

Big picture: a method paper. A probabilistic model of the Linear A corpus with global optimisation, lore and
geography as priors, tested on held-out lore. Linear B not used; preprints not sources. One step per 5-minute
wake-up; tick a step when done (with commit hash); pre-register in CLAUDE.md before any test runs.

## Queue
- [x] Q1 Curated lore statements (data/lore_statements.json, 28) - 5c2f77f
- [x] Q2 Site-level lore and iconography (data/lore_site_statements.json, data/lore_iconography.json) - ba17d22
- [x] Q3 (done 11 Dec 06:2xZ: L24-L57 from Kanta et al. 2024, Del Freo et al. 2022, Perna 2014, Schoep 2002 via Nikoloudis, Del Freo 2024, Salgarella 2025; P02 Hallager working paper excluded; statements based on Linear B comparison carry basis=linear_b_comparison so the model can leave them out) More lore from local peer-reviewed texts not yet mined: Del Freo rapports, Kanta et al. (Anetaki), Kerameja (birth of administration), the Schoep 2002 review, the CUP chapter, Hallager (sealings without seals). Statements tied to documents or recurring words, with page or section.
- [x] Q4 (done 11 Dec: L11 Marinatos 1986 + sarcophagus (late); L12 Wall et al. 1986 BSA 81 + Anemospilia dispute; L13 Eller 2012 JMA; L14 Schoep/Nikoloudis + Christakis 2011 AJA; L35 Schoep. Open: sanctuary faunal reports for L11) Verify the unverified switches (human sacrifice, goddess, palace economy, bull sacrifice) against peer-reviewed sources available locally or by web search; record what each source says, paraphrased, with the reference.
- [x] Q5 (done 11 Dec 06:50Z: analysis/co/z147_data.py + z147_factors.py; 151 recurring types; 359 unary terms (126 T1), 49 scribe pair terms, switch terms; T1 units and weights fixed before any model) Data assembly (analysis/co/z147_data.py): recurring words (2+ documents), every occurrence's observables (slot, number, goods sign, object class, find-context class, site, scribe), concept candidates per word by register, the lore factors compiled into (word, concept) score terms with their statement ids.
- [x] Q6 (done 11 Dec 07:06Z: z147_model.py, z147_map_cpsat.py) Model (analysis/co/z147_model.py): score = emission through kinds (Z145) + lore factors (1 log-unit each, fixed) + geography (G01, G02, G04); Gibbs marginals; MAP by CP-SAT (cloud, OR-Tools).
- [x] Q7 T1 held-out lore: FAIL, 2 of 8 secure units (U1 cult objects, U2 sealed documents); concepts inside a kind tie when lore is held out (data/z147_t1.json).
- [x] Q8 T2: silent for human sacrifice, goddess, palace purpose, quantity direction (|log BF| < 1.5); palace centralisation -21 (entries do not behave like the lore's place names; narrow reading) - data/z147_t2.json
- [x] Q9 T3: no switch hostage (concept changes 1-18%, kind changes 0-2%); site lore unused - data/z147_t3.json
- [x] Q10 T4: one document removed changes 2-21 concepts and 1-5 kinds; flips concentrate on a few boundary words - data/z147_t4.json
- [x] Q11 Methods write-up: Claude Doc 'A lore-prior model of the Linear A corpus: methods and held-out-lore tests' https://claude.ai/artifact/RRFNdjikgeBXrjnyxchsLS
- [x] Q13 Z149 held-out L47 headings: PASS at the kind level (10-11 of 22 transaction words vs 3.5 by chance) - data/z149_heading.json.
- [x] Q12 Z148 FAIL 3/8 (U4 recovered: KU-RO = total from sums with its lore held out) - data/z148_t1.json. concept signatures (pre-registered): extend z147_data with per-occurrence signatures (sum, smaller-after-total, formula slots, fused goods sign, same-goods-sign), add per-concept signature emissions to z147_model, rerun T1 exactly.

- [x] Q14 Z151 research agenda: archive 15.3 nats > contexts 12.7 > five words 3.9 > seals 0.06; ration signature small - data/z151_agenda.json
- [x] Q15 Gibbs check: ranking holds (archive 16.4-16.9, words 3.2-3.7); Gibbs = mean-field here; remaining overconfidence is parameter uncertainty (bootstrap next)
- [ ] Q15b bootstrap over documents for the Z151 ranking (parameter uncertainty)
- [ ] Q16 reframe the methods doc around the holistic method and value of lore
- [ ] Q17 research-agenda table for the paper
