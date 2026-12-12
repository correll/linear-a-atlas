"""Z217: the whole Linear A vocabulary (976 word types) read jointly (owner 12 Dec: known words are known priors; guess an entire
vocabulary including religious words; a reading that leaves sacred sites without religious vocabulary must score less; fix the defects).
Builds on z215_model (clue prior, Minoan concepts) and z216_model (concept-level evidence). Set Z147_DATA / Z147_FACTORS to the
whole-vocabulary files (data/_scratch/z217_*.json, built by z147_data.py and z147_factors.py with MINDOCS=1) before importing.
Changes, all weights fixed here before any run:
  KNOWN     data/lore/known_words_z217.json: tier 1 + log 20, tier 2 + log 4 to the listed concepts.
  REGISTER  the hard two-register domain (L56) becomes soft: every word may take every concept; per use + log 4 / n_uses to the
            concepts of that use's register (accounts or religious).
  COVERAGE  every sacred document (any document at a peak or cave sanctuary, or any votive object) earns + log 10 if at least
            one of its words is read with a religious concept (solved exactly in CP-SAT, z217_cpsat.py).
  SIGN      z216 sign evidence with P(own sign | goods concept) 0.9 instead of 0.6, and people signs (VIR, MUL) counting
            against goods readings (fixes SA-RA2: a word written before many goods is not one good).
  PAIRS     L15 'same scribe -> same goods' pairs dropped: our own finding 'specialisation' says Minoan scribes kept no
            commodity departments (the pairs pulled list-mates onto one good in Z216).
Gibbs is off for 976 words: marginals are the mean-field posteriors; the reading is the exact CP-SAT optimum."""
import os, sys, json, math, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
import z215_model as Z, z147_model as m, z216_model as E
SACRED_SITES = {"Iouktas", "Syme", "Kophinas", "Troullos", "Psykhro", "Arkhalkhori", "Vrysinas", "Skoteino Cave", "Traostalos", "Kythera"}
KNOWN = json.load(open(ROOT + "/data/lore/known_words_z217.json"))["words"]
TIERW = {1: math.log(20), 2: math.log(4)}
OPEN = ["person", "official", "workers", "townsfolk", "offerer", "place", "origin:place"]
def setup(prior="clues", known=True, text=True, evidence=True, amend=False):
    Z.FIX_L12 = amend; Z.setup(prior, True); Z.text(text)
    m.DOM[:] = True
    acc = [c for c in m.CONCEPTS if c in Z.OLD_ACC or c in Z.MAP["new_accounts_concepts"]]; rel = [c for c in m.CONCEPTS if c not in acc]
    X = np.zeros((m.N, m.C)); ia = [m.CI[c] for c in acc]; ir = [m.CI[c] for c in rel]
    for o in m.D["occ"]:
        i = m.WI[o["w"]]; X[i, ia if o["reg"] == "admin" else ir] += math.log(4) / m.NOCC[i]
    if known:
        for w, e in KNOWN.items():
            if w not in m.WI: continue
            cs = rel if e["concepts"] == ["RELIGIOUS"] or "RELIGIOUS" in e["concepts"] else [c for c in e["concepts"] if c in m.CI]
            if amend and e["tier"] == 1: X[m.WI[w], [c for c in range(m.C) if m.CONCEPTS[c] not in cs]] = -np.inf   # amendment 1: clamp
            else: X[m.WI[w], [m.CI[c] for c in cs]] += TIERW[e["tier"]]
    if evidence:
        E.P_OWN, E.SKIP_PEOPLE, E.NO_OWN_MISMATCH = 0.9, False, amend; X += E.evidence(site=False)
    E.install(X)
    return dict(acc=acc, rel=rel)
def sacred_docs():
    docs = collections.defaultdict(set); sac = set()
    for o in m.D["occ"]:
        docs[o["doc"]].add(m.WI[o["w"]])
        if o["site"] in SACRED_SITES or o["reg"] == "relig": sac.add(o["doc"])
    return {d: sorted(docs[d]) for d in sorted(sac)}
def known_kind(w):
    e = KNOWN.get(w)
    if not e or "RELIGIOUS" in e["concepts"]: return "religious" if e else None
    ks = {m.KINDS[m.KOF[m.CI[c]]] for c in e["concepts"] if c in m.CI}
    return ks.pop() if len(ks) == 1 else None
