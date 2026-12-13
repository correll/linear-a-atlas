"""Z147 Q6 (pre-registered in CLAUDE.md): the lore-prior corpus model.
Each recurring word type w takes one concept c_w from its register domain. Concepts map to five kinds (Z144/Z145).
Score(c) = sum_w [ log prior(c_w) + sum_occ log P(features | kind(c_w)) ] + lore terms (fixed weights, z147_factors.json).
Emission tables are learned by mean-field EM with the lore terms fixed; then Gibbs sampling (10 chains) gives marginals;
the exact optimum is found by CP-SAT from the exported problem (z147_map_cpsat.py, run where OR-Tools is installed).
Use: fit(state, holdout=set(), geo=True) -> dict. Switch state: dict switch -> value (defaults in z147_factors.json)."""
import os, json, math, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
D = json.load(open(ROOT + os.environ.get("Z147_DATA", "/data/_scratch/z147_data.json"))); F = json.load(open(ROOT + os.environ.get("Z147_FACTORS", "/data/_scratch/z147_factors.json")))
CON = json.load(open(ROOT + "/data/lore_statements.json"))["concepts"]
CONCEPTS = CON["accounts"] + CON["religious"]; CI = {c: i for i, c in enumerate(CONCEPTS)}; C = len(CONCEPTS)
def kind(c):
    if c in ("person", "official", "workers", "townsfolk", "offerer"): return "person"
    if c in ("place", "origin:place", "origin:sanctuary"): return "place"
    if c.startswith("food:") or c in ("animal", "cloth/wool", "vessel", "metal", "aromatic"): return "goods"
    if c.startswith("deity:") or c.startswith("offering:") or c == "epithet": return "religious"
    return "transaction"
KINDS = ["person", "place", "transaction", "religious", "goods"]; KI = {k: i for i, k in enumerate(KINDS)}
KOF = np.array([KI[kind(c)] for c in CONCEPTS])
W = sorted(D["types_info"]); WI = {w: i for i, w in enumerate(W)}; N = len(W)
CLS = lambda c: "tablet" if c == "tablet" else "sealing" if c in ("hanging", "roundel", "nodulus", "other_sealing") else "object"
FEATS = [("slot", ["entry", "heading", "beforelogo", "last", "other"]), ("nb", ["none", "1", "2-9", "10-99", "100+"]),
         ("fam", ["food", "livestock", "commodities", "people", "wool", "none"]), ("cls", ["tablet", "sealing", "object"]), ("reg", ["admin", "relig"])]
OW = np.array([WI[o["w"]] for o in D["occ"]])
OV = [np.array([vals.index(CLS(o[f]) if f == "cls" else o[f]) for o in D["occ"]]) for f, vals in FEATS]
NOCC = np.bincount(OW, minlength=N).astype(float)
DOM = np.zeros((N, C), bool)
for w, cs in F["domain"].items(): DOM[WI[w], [CI[c] for c in cs]] = True
def log_prior():
    # uniform over the kinds available to the word, then uniform over its concepts within the kind
    lp = np.full((N, C), -np.inf)
    for i in range(N):
        ks = collections.Counter(KOF[DOM[i]]); nk = len(ks)
        for c in np.where(DOM[i])[0]: lp[i, c] = -math.log(nk) - math.log(ks[KOF[c]])
    return lp
def lore(state, holdout=frozenset(), geo=True, drop_sources=frozenset()):
    U = np.zeros((N, C)); P = []
    def add(t, wt=None):
        if t["w"] not in WI: return
        m = np.zeros(C, bool); m[[CI[c] for c in t["concepts"] if c in CI]] = True
        U[WI[t["w"]], m] += t["weight"] if wt is None else wt
    for t in F["unary"]:
        if t.get("t1") and t["source"] in holdout: continue
        if not geo and t["source"].startswith(("G01", "G02", "G03")): continue
        if t["source"] in drop_sources: continue
        add(t)
    for t in F["pair"]: P.append((WI[t["w1"]], WI[t["w2"]], t["kind"], t["weight"]))
    for sw, val in state.items():
        for t in F["switches"].get(f"{sw}:{val}", []):
            if "w1" in t: P.append((WI[t["w1"]], WI[t["w2"]], t["kind"], t["weight"]))
            else: add(t)
    return U, P
GOODS_MASK = KOF == KI["goods"]
def pair_gain(kindname, ci, cj):
    if kindname == "same_goods": return GOODS_MASK[ci] and ci == cj
    return ci == cj   # same_reading
def fit(state=None, holdout=frozenset(), geo=True, iters=40, chains=10, sweeps=300, seed=0, avg=False, gibbs=True, drop_docs=frozenset(), sig=False, drop_sources=frozenset(), clamp=None, no_pairs=False):
    """avg=True: exploratory M2, each word's emission log-likelihood averaged over its occurrences."""
    state = state or {"human_sacrifice": "off", "lb": "off"}
    keep = np.array([o["doc"] not in drop_docs for o in D["occ"]]); OWk = OW[keep]; OVk = [v[keep] for v in OV]
    NOCCk = np.maximum(np.bincount(OWk, minlength=N), 1).astype(float)
    LP = log_prior(); U, P = lore(state, holdout, geo, drop_sources); base = LP + U
    if no_pairs: P = [x for x in P if x[2] != "same_goods"]
    for w, k in (clamp or {}).items(): base[WI[w], KOF != KI[k]] = -np.inf
    nbr = collections.defaultdict(list)
    for i, j, k, wt in P: nbr[i].append((j, k, wt)); nbr[j].append((i, k, wt))
    q = np.where(DOM, 1.0, 0.0); q /= q.sum(1, keepdims=True)
    if sig:   # Z148: signature counts per word and the concepts each signature matches
        SG = json.load(open(ROOT + "/data/_scratch/z148_signatures.json")); SN = list(SG["match"])
        NS = np.zeros((N, len(SN))); TR = np.zeros((N, len(SN))); MM = np.zeros((len(SN), C), bool)
        for s_, nm in enumerate(SN):
            MM[s_, [CI[c] for c in SG["match"][nm]]] = True
            for w in W:
                NS[WI[w], s_] = SG["counts"].get(w, {}).get(nm, 0)
                TR[WI[w], s_] = 1 if nm == "goodsign" else SG["nocc"].get(w, 0)
        A_, B_ = np.full(len(SN), 0.5), np.full(len(SN), 0.05)   # first iteration: the definition (matching concepts show it)
    for it in range(iters):   # mean-field EM
        qk = np.zeros((N, len(KINDS)))
        for k in range(len(KINDS)): qk[:, k] = q[:, KOF == k].sum(1)
        th = [np.full((len(KINDS), len(v)), 1.0) for _, v in FEATS]
        for f in range(len(FEATS)): np.add.at(th[f].T, OVk[f], qk[OWk])
        th = [t / t.sum(1, keepdims=True) for t in th]
        E = np.zeros((N, len(KINDS)))
        for f in range(len(FEATS)): np.add.at(E, OWk, np.log(th[f][:, OVk[f]]).T)
        if avg: E = E / NOCCk[:, None]
        elif os.environ.get("Z147_EPOW") and os.environ.get("Z147_EPOW_FEATS"):   # Z232: temper only the named features, default off
            tf = set(os.environ["Z147_EPOW_FEATS"].split(",")); E = np.zeros((N, len(KINDS))); Et = np.zeros((N, len(KINDS)))
            for f in range(len(FEATS)): np.add.at(Et if FEATS[f][0] in tf else E, OWk, np.log(th[f][:, OVk[f]]).T)
            E = E + Et / NOCCk[:, None] ** float(os.environ["Z147_EPOW"])
        elif os.environ.get("Z147_EPOW"): E = E / NOCCk[:, None] ** float(os.environ["Z147_EPOW"])   # Z230: tempered emissions, default off
        S = base + E[:, KOF]
        if sig:
            if it > 0:
                for s_ in range(len(SN)):
                    qm = q[:, MM[s_]].sum(1); A_[s_] = (qm @ NS[:, s_] + 1) / (qm @ TR[:, s_] + 2)
                    B_[s_] = ((1 - qm) @ NS[:, s_] + 1) / ((1 - qm) @ TR[:, s_] + 2)
            SIGT = np.zeros((N, C))
            for s_ in range(len(SN)):
                v = NS[:, s_] * np.log(A_[s_] / B_[s_]) + (TR[:, s_] - NS[:, s_]) * np.log((1 - A_[s_]) / (1 - B_[s_]))
                SIGT[:, MM[s_]] += v[:, None]
            S = S + SIGT
        for i, lst in nbr.items():
            for j, k, wt in lst:
                S[i] += wt * np.array([(q[j] * np.array([pair_gain(k, ci, cj) for cj in range(C)])).sum() for ci in range(C)])
        S = np.where(DOM, S, -np.inf); q = np.exp(S - S.max(1, keepdims=True)); q /= q.sum(1, keepdims=True)
    S0 = np.where(DOM, base + E[:, KOF] + (SIGT if sig else 0), -np.inf)
    if not gibbs: return dict(W=W, concepts=CONCEPTS, q=q, marg=q, S0=S0, pairs=P, theta=th, finals=[])
    rng = np.random.default_rng(seed); marg = np.zeros((N, C)); finals = []
    for ch in range(chains):   # Gibbs with emissions fixed
        x = np.array([rng.choice(C, p=q[i]) for i in range(N)])
        for sw in range(sweeps):
            for i in rng.permutation(N):
                s = S0[i].copy()
                for j, k, wt in nbr.get(i, []): s += wt * np.array([pair_gain(k, ci, x[j]) for ci in range(C)])
                pr = np.exp(s - s.max()); pr /= pr.sum(); x[i] = rng.choice(C, p=pr)
                if sw >= sweeps // 3: marg[i, x[i]] += 1
        finals.append(x.copy())
    marg /= marg.sum(1, keepdims=True)
    return dict(W=W, concepts=CONCEPTS, q=q, marg=marg, S0=S0, pairs=P, theta=th, finals=finals)
def export_map(res, path):
    S0 = res["S0"]
    json.dump(dict(W=W, concepts=CONCEPTS, unary=[[None if not np.isfinite(v) else round(float(v), 6) for v in row] for row in S0],
                   pairs=[[i, j, k, wt] for i, j, k, wt in res["pairs"]], goods=[int(c) for c in np.where(GOODS_MASK)[0]]), open(path, "w"))
if __name__ == "__main__":
    import time; t0 = time.time()
    r = fit(); top = r["marg"].argmax(1)
    print("fit s", round(time.time() - t0, 1))
    print("kinds:", collections.Counter(KINDS[KOF[c]] for c in top))
    for w in ["KU-RO", "KI-RO", "PO-TO-KU-RO", "A-DU", "SA-RA₂", "JA-SA-SA-RA-ME", "I-DA-MA-TE", "U-NA-KA-NA-SI", "A-TA-I-*301-WA-JA", "DA-ME", "KU-PA₃-NU", "I-DA"]:
        if w in WI:
            i = WI[w]; o = np.argsort(-r["marg"][i])[:3]
            print(w, [(CONCEPTS[c], round(float(r["marg"][i, c]), 2)) for c in o])
    export_map(r, ROOT + "/data/_scratch/z147_map_input_default.json")
    json.dump(dict(readings={w: CONCEPTS[top[i]] for i, w in enumerate(W)},
                   marg={w: {CONCEPTS[c]: round(float(r["marg"][i, c]), 3) for c in np.argsort(-r["marg"][i])[:4]} for i, w in enumerate(W)}),
              open(ROOT + "/data/_scratch/z147_fit_default.json", "w"), indent=1, ensure_ascii=False)
