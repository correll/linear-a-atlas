"""Z219: a vocabulary prior for the Z218 model (owner 12 Dec: 'Yes, do it'). Per word:
  P(c) = P(kind | the word's registers) * P(c | kind), all fixed here before any run.
KIND SHARES. Accounts register: Linear B Knossos + Pylos vocabulary as keyed in the wide key (analysis/lb_gold.py + lb_gold_series.py, 556 types),
  mapped person+title -> person 0.620, place 0.112, goods+qualifier -> goods 0.182, transaction+function -> transaction 0.065, religious 0.022.
  (Linear B supplies a rate here, not a reading; the wide key over-represents series persons, the hand key under-represents them: sensitivity arm.)
  Religious register (votive objects): assumed, no key exists: religious 0.5, place 0.2 (cult places), person 0.2 (dedicants), goods 0.05, transaction 0.05.
  A word's kind prior mixes the two by its share of uses in each register.
CONCEPTS WITHIN A KIND (expected words per concept / expected words of the kind, N_k = share_k * 976):
  closed concept c: E_c = 3 * w_c / max w in its kind (w = 1 + clue weight, as Z218), at most 3 (the cap);
  closed concepts together take at most half of N_k in kinds that have open classes (scaled down if more), all of it otherwise;
  open classes share the rest equally: person kind {person, offerer}; place kind {place, origin:place, origin:sanctuary};
  religious kind {deity:female, deity:male, epithet}. official, workers, townsfolk are now closed (group nouns, cap 3).
EM arm: kind shares per register re-estimated from the mean-field posteriors, 5 rounds, starting from the shares above."""
import os, sys, json, math, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
import z218_model as Q, z147_model as m
SHARE = {"wide": {"admin": dict(person=0.620, place=0.112, goods=0.182, transaction=0.065, religious=0.022)},
         "hand": {"admin": dict(person=0.269, place=0.238, goods=0.286, transaction=0.156, religious=0.052)}}
RELIG = dict(religious=0.5, place=0.2, person=0.2, goods=0.05, transaction=0.05)
OPEN = {"person": ["person", "offerer"], "place": ["place", "origin:place", "origin:sanctuary"], "religious": ["deity:female", "deity:male", "epithet"]}
OPEN_ALL = [c for v in OPEN.values() for c in v]
def within_kind():
    W8 = dict(Q.site_weights(), **Q.MW); out = np.zeros(m.C)
    for k in m.KINDS:
        cs = [c for c in m.CONCEPTS if m.KINDS[m.KOF[m.CI[c]]] == k]; op = [c for c in cs if c in OPEN.get(k, [])]; cl = [c for c in cs if c not in op]
        share = (SHARE["wide"]["admin"][k]); Nk = share * m.N
        wmax = max(W8.get(c, 1.0) for c in cl); E = {c: 3 * W8.get(c, 1.0) / wmax for c in cl}
        lim = 0.5 * Nk if op else sum(E.values())
        if sum(E.values()) > lim: E = {c: v * lim / sum(E.values()) for c, v in E.items()}
        rest = max(Nk - sum(E.values()), 0)
        tot = sum(E.values()) + rest if op else sum(E.values())
        for c in cl: out[m.CI[c]] = E[c] / tot
        for c in op: out[m.CI[c]] = rest / len(op) / tot
    return out
def install(shares="wide", relig=RELIG):
    adm = SHARE[shares]["admin"]; pin = within_kind()
    s = np.zeros(m.N); n = np.zeros(m.N)
    for o in m.D["occ"]:
        i = m.WI[o["w"]]; n[i] += 1; s[i] += o["reg"] == "admin"
    s = s / n
    def lp():
        pk = np.array([[s[i] * adm[k] + (1 - s[i]) * relig[k] for k in m.KINDS] for i in range(m.N)])
        return np.log(pk[:, m.KOF] * pin[None, :])
    m.log_prior = lp
    return s
def em_shares(fit_kw, rounds=5, shares="wide"):
    adm = dict(SHARE[shares]["admin"]); rel = dict(RELIG); hist = []
    for r in range(rounds):
        SHARE["em"] = {"admin": adm}; s = install("em", rel); res = m.fit(**fit_kw)
        qk = np.stack([res["q"][:, m.KOF == m.KI[k]].sum(1) for k in m.KINDS], 1)
        a = (s[:, None] * qk).sum(0) / s.sum(); b = ((1 - s)[:, None] * qk).sum(0) / (1 - s).sum()
        adm = {k: float(a[j]) for j, k in enumerate(m.KINDS)}; rel = {k: float(b[j]) for j, k in enumerate(m.KINDS)}; hist.append(dict(admin=adm, relig=rel))
    SHARE["em"] = {"admin": adm}; install("em", rel)
    return hist
