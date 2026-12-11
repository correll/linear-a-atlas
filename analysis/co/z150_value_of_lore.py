"""Z150 (pre-registered in CLAUDE.md): value of lore. PART=A (existing lore groups removed one at a time) or PART=B
(expected entropy fall on the other words when one word's kind becomes known), SLICE=a:b for part B.
Entropy from the mean-field posterior of the Z148 model (sig=True, default switches). Writes data/_scratch/z150_<part>.json."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import z147_model as M
PART = os.environ.get("PART", "A")
def H(q): return -(np.where(q > 0, q * np.log(np.where(q > 0, q, 1)), 0)).sum(1)
def Hk(q):
    qk = np.stack([q[:, M.KOF == k].sum(1) for k in range(len(M.KINDS))], 1); return H(qk), qk
def fit(**kw):
    r = M.fit(gibbs=False, **{"sig": True, **kw}); hc = H(r["q"]); hk, qk = Hk(r["q"])
    return hc, hk, qk, r["q"].argmax(1)
h0, hk0, qk0, top0 = fit()
kind0 = M.KOF[top0]
if PART == "A":
    units = {u["unit"]: u for u in json.load(open(M.ROOT + "/data/_scratch/z147_data.json"))["units"]}
    groups = {u: dict(holdout=frozenset([u])) for u in units}
    srcs = {"G01/G04 distance": "G01/G04 distance", "G02 local": "G02 local", "G02 travels": "G02 travels", "G03 after verb": "G03 after verb", "L47 heading": "L47 heading"}
    for g, s in srcs.items(): groups[g] = dict(drop_sources=frozenset([s]))
    groups["L15 scribe pairs"] = dict(no_pairs=True); groups["Z148 concept signatures"] = dict(sig=False)
    out = []
    for g, kw in groups.items():
        hc, hk, qk, top = fit(**kw)
        if g in units: direct = set(units[g]["bound"])
        elif g == "Z148 concept signatures": direct = set(json.load(open(M.ROOT + "/data/_scratch/z148_signatures.json"))["counts"])
        elif g == "L15 scribe pairs": direct = {t["w1"] for t in M.F["pair"]} | {t["w2"] for t in M.F["pair"]}
        else: direct = {t["w"] for t in M.F["unary"] if t["source"] == kw["drop_sources"].__iter__().__next__()}
        d = np.array([w in direct for w in M.W])
        out.append(dict(group=g, n_direct=int(d.sum()), dH_concept=round(float((hc - h0).sum()), 2), dH_concept_direct=round(float((hc - h0)[d].sum()), 2),
                        dH_concept_spill=round(float((hc - h0)[~d].sum()), 2), dH_kind=round(float((hk - hk0).sum()), 2),
                        dH_kind_spill=round(float((hk - hk0)[~d].sum()), 2), kind_changes=int((M.KOF[top] != kind0).sum())))
        print(out[-1], flush=True)
    json.dump(dict(H0_concept=round(float(h0.sum()), 2), H0_kind=round(float(hk0.sum()), 2), groups=out),
              open(M.ROOT + "/data/_scratch/z150_A.json", "w"), indent=1)
else:
    a, b = map(int, os.environ.get("SLICE", "0:151").split(":")); out = {}
    for i in range(a, min(b, M.N)):
        w = M.W[i]; others = np.arange(M.N) != i; eg_c = eg_k = 0.0; used = 0.0
        for k in range(len(M.KINDS)):
            pk = qk0[i, k]
            if pk < 0.02: continue
            hc, hk, _, _ = fit(clamp={w: M.KINDS[k]})
            eg_c += pk * (h0[others].sum() - hc[others].sum()); eg_k += pk * (hk0[others].sum() - hk[others].sum()); used += pk
        out[w] = dict(gain_concept=round(eg_c / used, 3), gain_kind=round(eg_k / used, 3), H_kind_self=round(float(hk0[i]), 3))
        print(w, out[w], flush=True)
    json.dump(out, open(M.ROOT + f"/data/_scratch/z150_B_{a}_{b}.json", "w"), indent=1, ensure_ascii=False)
