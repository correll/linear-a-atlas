"""Z153d (pre-registered in data/z153d_key.json, commit 9ab59e0, before this ran): anchors-only model with per-use
evidence averaged and four answer-free word-level features (qspread, sibling, ndocs, crosssite). Ceiling ablation
first (leave-one-out at c = 1.0), then the grid for the prespecified model. Writes data/_scratch/z153d_*.json."""
import os, sys, json, time, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z153_lb_scaling as Z
from z153c import lore_rows, kind_of
ROOT = Z.ROOT; NK = len(Z.KINDS); FEATS = ["qspread", "sibling", "ndocs", "crosssite"]

def word_features(docs, W):
    recs = [r for d in docs for r in Z.REC_OF[d]]
    vals, dset, sites = collections.defaultdict(list), collections.defaultdict(set), collections.defaultdict(set)
    for r in recs:
        dset[r["w"]].add(r["doc"]); sites[r["w"]].add(r["doc"][:2])
        if r["v"] is not None: vals[r["w"]].append(r["v"])
    stems = collections.defaultdict(set)
    for w in dset: sg = w.split("-"); stems[(len(sg), tuple(sg[:-1]))].add(w)
    F = {}
    F["qspread"] = np.array([0 if not vals[w] else 1 if len(set(vals[w])) == 1 else 2 for w in W]), 3
    F["sibling"] = np.array([int(len(stems[(len(w.split("-")), tuple(w.split("-")[:-1]))]) >= 2) for w in W]), 2
    F["ndocs"] = np.array([0 if len(dset[w]) == 2 else 1 if len(dset[w]) <= 5 else 2 for w in W]), 3
    F["crosssite"] = np.array([int(len(sites[w]) == 2) for w in W]), 2
    return F

def fit(B, Q0, isL, F, use, avg=True, UC=None):
    """UC (Z153e): optional extra prior term per word and concept (class-level lore)."""
    OW, OV, NS, TR = B["OW"], B["OV"], B["NS"], B["TR"]; N = len(B["W"])
    qk = np.stack([Q0[:, Z.KOF == k].sum(1) for k in range(NK)], 1) * isL[:, None]
    E = np.zeros((N, NK))
    for f, (_, vals) in enumerate(Z.FEATS):
        th = np.ones((NK, len(vals))); np.add.at(th.T, OV[f], qk[OW]); th /= th.sum(1, keepdims=True)
        np.add.at(E, OW, np.log(th[:, OV[f]]).T)
    if avg: E = E / np.maximum(np.bincount(OW, minlength=N), 1)[:, None]
    for name in use:
        x, nv = F[name]; th = np.ones((NK, nv)); np.add.at(th.T, x, qk); th /= th.sum(1, keepdims=True)
        E += np.log(th[:, x]).T
    SIGT = np.zeros((N, Z.C))
    for s_ in range(len(Z.SN)):
        qm = Q0[:, Z.MM[s_]].sum(1) * isL; qn = (1 - Q0[:, Z.MM[s_]].sum(1)) * isL
        A_ = (qm @ NS[:, s_] + 1) / (qm @ TR[:, s_] + 2); B_ = (qn @ NS[:, s_] + 1) / (qn @ TR[:, s_] + 2)
        v = NS[:, s_] * np.log(A_ / B_) + (TR[:, s_] - NS[:, s_]) * np.log((1 - A_) / (1 - B_))
        if avg: v = v / np.maximum(np.bincount(OW, minlength=N), 1)
        SIGT[:, Z.MM[s_]] += v[:, None]
    S = Z.LP0[None, :] + E[:, Z.KOF] + SIGT + (0 if UC is None else UC)
    q = np.exp(S - S.max(1, keepdims=True)); return q / q.sum(1, keepdims=True)

def ceiling():
    B = Z.build(Z.DOC_IDS); W, WI = B["W"], B["WI"]; keyw = [w for w in W if w in Z.GKIND]
    F = word_features(Z.DOC_IDS, W); Q0 = lore_rows(W, WI, keyw)
    configs = [("summed_base", False, []), ("averaged_base", True, [])] + [(f"averaged+{n}", True, [n]) for n in FEATS] + \
              [("averaged+all", True, FEATS), ("summed+all", False, FEATS)]
    out = {}
    for name, avg, use in configs:
        hits, tot = collections.Counter(), collections.Counter()
        for w in keyw:
            isL = np.zeros(len(W)); isL[[WI[x] for x in keyw if x != w]] = 1
            q = fit(B, Q0, isL, F, use, avg); g = Z.GKIND[w]; tot[g] += 1; hits[g] += kind_of(q, WI[w]) == g
        out[name] = dict(kind_accuracy=round(sum(hits.values()) / len(keyw), 3), balanced=round(float(np.mean([hits[k] / tot[k] for k in Z.KINDS])), 3),
                         by_kind={k: f"{hits[k]}/{tot[k]}" for k in Z.KINDS})
        print(f"ceiling {name:22s} {out[name]['kind_accuracy']:.3f} balanced {out[name]['balanced']:.3f} {out[name]['by_kind']}", flush=True)
    # how the features split the key (descriptive)
    out["feature_by_kind"] = {n: {k: np.bincount(F[n][0][[WI[w] for w in keyw if Z.GKIND[w] == k]], minlength=F[n][1]).tolist() for k in Z.KINDS} for n in FEATS}
    return out

def cell(c, seed, f, avg=True, use=FEATS):
    rng = np.random.default_rng(1000 * seed + int(round(100 * c)))
    docs = Z.DOC_IDS if c >= 1.0 else sorted(rng.choice(Z.DOC_IDS, int(round(c * len(Z.DOC_IDS))), replace=False).tolist())
    B = Z.build(docs); W, WI = B["W"], B["WI"]; keyw = [w for w in W if w in Z.GKIND]
    lr = np.random.default_rng(10_000 + 1000 * seed + int(round(100 * c)) + int(round(1000 * f)))
    order = lr.permutation(len(keyw)); nl = int(round(f * len(keyw)))
    lore = [keyw[i] for i in order[:nl]]; ls = set(lore); held = [w for w in keyw if w not in ls]
    Q0 = lore_rows(W, WI, lore); isL = np.zeros(len(W)); isL[[WI[w] for w in lore]] = 1
    q = fit(B, Q0, isL, word_features(docs, W), use, avg)
    hn = [w for w in held if w in Z.GCON and Z.GCON[w] != "place"]
    return dict(c=c, seed=seed, f=f, avg=avg, recurring_occurrences=B["nocc"], held_out=len(held),
                kind_accuracy=float(np.mean([kind_of(q, WI[w]) == Z.GKIND[w] for w in held])),
                majority_kind=collections.Counter(Z.GKIND[w] for w in held).most_common(1)[0][1] / len(held),
                concept_accuracy_nonplace=float(np.mean([Z.CONCEPTS[q[WI[w]].argmax()] == Z.GCON[w] for w in hn])) if hn else None,
                majority_concept_nonplace=collections.Counter(Z.GCON[w] for w in hn).most_common(1)[0][1] / len(hn) if hn else None)

if __name__ == "__main__":
    t0 = time.time()
    CE = ceiling(); json.dump(CE, open(ROOT + "/data/_scratch/z153d_ceiling.json", "w"), indent=1)
    cells = []
    for avg in (True, False):   # True = prespecified; False = secondary (summed)
        for c in (0.1, 0.25, 0.5, 1.0):
            for seed in (0, 1, 2):
                for f in (0.1, 0.25, 0.5):
                    cells.append(cell(c, seed, f, avg))
    json.dump(dict(key="data/z153d_key.json", cells=cells), open(ROOT + "/data/_scratch/z153d_cells.json", "w"), indent=1)
    print(f"done {time.time()-t0:.0f}s")
