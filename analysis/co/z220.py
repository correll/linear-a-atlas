"""Z220 (data/z220_key.json): per-concept candidate words from the Z219 model. 'python z220.py fit known|noknown' saves posteriors;
'python z220.py report' writes data/z220_candidates.json and data/z220_result.json."""
import os, sys, json, math, collections, subprocess
os.environ["Z147_DATA"] = "/data/_scratch/z217_data.json"; os.environ["Z147_FACTORS"] = "/data/_scratch/z217_factors.json"
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
if sys.argv[1] == "fit":
    import z218_model as Q, z219_model as V, z147_model as m
    known = sys.argv[2] == "known"
    Q.setup(known, True, "clues"); V.install("wide")
    r = m.fit(sig=True, no_pairs=True, gibbs=False); lp = m.log_prior()
    np.savez(ROOT + f"/data/_scratch/z220_{sys.argv[2]}.npz", q=r["q"], lp=lp, kof=m.KOF)
    json.dump(dict(W=m.W, concepts=m.CONCEPTS, kinds=m.KINDS), open(ROOT + "/data/_scratch/z220_meta.json", "w"), ensure_ascii=False)
    sys.exit()
from scipy.stats import wilcoxon
M = json.load(open(ROOT + "/data/_scratch/z220_meta.json")); W, CON, KINDS = M["W"], M["concepts"], M["kinds"]; WI = {w: i for i, w in enumerate(W)}; CI = {c: i for i, c in enumerate(CON)}
D = json.load(open(ROOT + "/data/_scratch/z217_data.json")); KN = json.load(open(ROOT + "/data/lore/known_words_z217.json"))["words"]
signs = collections.defaultdict(list)
for o in D["occ"]:
    if o["sign"]: signs[o["w"]].append(o["sign"])
def lifts(tag):
    z = np.load(ROOT + f"/data/_scratch/z220_{tag}.npz"); q, lp, kof = z["q"], z["lp"], z["kof"]
    with np.errstate(divide="ignore"):
        L = np.log(q) - lp
        qk = np.stack([q[:, kof == k].sum(1) for k in range(len(KINDS))], 1); pk = np.stack([np.exp(lp[:, kof == k]).sum(1) for k in range(len(KINDS))], 1)
        KL = np.log(qk) - np.log(pk)
    return q, L, KL[:, kof], L - KL[:, kof], kof
REL = [c for c in CON if KINDS[0] and False]
# ---- candidate lists (with known priors)
q, L, KLc, WL, kof = lifts("known")
cand = {}
for c in CON:
    j = CI[c]; order = np.argsort(-np.nan_to_num(L[:, j], nan=-1e9, neginf=-1e9))[:15]
    cand[c] = dict(kind=KINDS[kof[j]], words=[dict(word=W[i], lift=round(float(L[i, j]), 3), kind_lift=round(float(KLc[i, j]), 3), within_kind_lift=round(float(WL[i, j]), 3),
                    q=round(float(q[i, j]), 4), uses=len(D["types_info"][W[i]]["docs"]), sites=D["types_info"][W[i]]["sites"], signs_after=signs.get(W[i], [])[:6],
                    known=W[i] in KN) for i in order])
json.dump(dict(note="Candidate words per concept: LIFT = log posterior - log prior (Z220). Hypotheses, not readings; known words flagged (their lift includes the known prior).", candidates=cand),
          open(ROOT + "/data/z220_candidates.json", "w"), indent=1, ensure_ascii=False)
# ---- held-out ranking check (without known priors)
q, L, KLc, WL, kof = lifts("noknown")
RELC = [c for c in CON if KINDS[kof[CI[c]]] == "religious"]
def pct(col, i):
    v = np.nan_to_num(col, nan=-1e9, neginf=-1e9); return float((v < v[i]).mean() + 0.5 * ((v == v[i]).sum() - 1) / len(v))
rows = []
for w, e in KN.items():
    if w not in WI: continue
    i = WI[w]; cs = RELC if "RELIGIOUS" in e["concepts"] else [c for c in e["concepts"] if c in CI]
    p_all = np.mean([pct(L[:, CI[c]], i) for c in cs])
    wk = []
    for c in cs:
        j = CI[c]; top = KLc[:, j] >= np.median(KLc[:, j])
        if top[i] and top.sum() > 1:
            v = np.nan_to_num(WL[top, j], nan=-1e9, neginf=-1e9); vi = WL[i, j]; wk.append(float((v < vi).mean() + 0.5 * ((v == vi).sum() - 1) / len(v)))
    kinds = {KINDS[kof[CI[c]]] for c in cs}
    rows.append(dict(word=w, kind=kinds.pop() if len(kinds) == 1 else "mixed", percentile=round(p_all, 3), within_kind=round(float(np.mean(wk)), 3) if wk else None))
def summ(rs, key):
    v = np.array([r[key] for r in rs if r[key] is not None])
    if len(v) < 2: return dict(n=len(v))
    return dict(n=len(v), mean=round(float(v.mean()), 3), p_one_sided=float(wilcoxon(v - 0.5, alternative="greater").pvalue) if np.any(v != 0.5) else 1.0)
res = dict(all=summ(rows, "percentile"), within_kind=summ(rows, "within_kind"),
           by_kind={k: dict(percentile=summ([r for r in rows if r["kind"] == k], "percentile"), within_kind=summ([r for r in rows if r["kind"] == k], "within_kind"))
                    for k in sorted({r["kind"] for r in rows})}, rows=rows)
json.dump(res, open(ROOT + "/data/z220_result.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=0)[:2500])
