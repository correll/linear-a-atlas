"""Z153c (pre-registered in data/z153c_key.json, commit 7ee75b9, before this ran): anchors-only model with emission
tables learned per archive (Knossos, Pylos), on the Z153b grid; plus the leave-one-out feature ceiling at c = 1.0.
Writes data/_scratch/z153c_cells.json and data/_scratch/z153c_ceiling.json."""
import os, sys, json, time, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z153_lb_scaling as Z
ROOT = Z.ROOT; K = json.load(open(ROOT + "/data/z153c_key.json")); NK = len(Z.KINDS)

def lore_rows(W, WI, words):
    Q0 = np.zeros((len(W), Z.C))
    for w in words:
        m = np.zeros(Z.C, bool)
        if w in Z.GCON: m[Z.CI[Z.GCON[w]]] = True
        else: m[Z.KOF == Z.KI[Z.GKIND[w]]] = True
        Q0[WI[w]] = m / m.sum()
    return Q0

def anchors_fit(B, Q0, isL, per_archive):
    OW, OV, OA, NS, TR = B["OW"], B["OV"], B["OA"], B["NS"], B["TR"]; N = len(B["W"])
    qk = np.stack([Q0[:, Z.KOF == k].sum(1) for k in range(NK)], 1) * isL[:, None]
    E = np.zeros((N, NK))
    for a in ((0, 1) if per_archive else (None,)):
        sel = np.ones(len(OW), bool) if a is None else OA == a
        for f, (_, vals) in enumerate(Z.FEATS):
            th = np.ones((NK, len(vals))); np.add.at(th.T, OV[f][sel], qk[OW[sel]]); th /= th.sum(1, keepdims=True)
            np.add.at(E, OW[sel], np.log(th[:, OV[f][sel]]).T)
    SIGT = np.zeros((N, Z.C))
    for s_ in range(len(Z.SN)):
        qm = Q0[:, Z.MM[s_]].sum(1) * isL; qn = (1 - Q0[:, Z.MM[s_]].sum(1)) * isL
        A_ = (qm @ NS[:, s_] + 1) / (qm @ TR[:, s_] + 2); B_ = (qn @ NS[:, s_] + 1) / (qn @ TR[:, s_] + 2)
        v = NS[:, s_] * np.log(A_ / B_) + (TR[:, s_] - NS[:, s_]) * np.log((1 - A_) / (1 - B_)); SIGT[:, Z.MM[s_]] += v[:, None]
    S = Z.LP0[None, :] + E[:, Z.KOF] + SIGT
    q = np.exp(S - S.max(1, keepdims=True)); return q / q.sum(1, keepdims=True)

def kind_of(q, i): return Z.KINDS[np.bincount(Z.KOF, weights=q[i], minlength=NK).argmax()]

def cell(c, seed, f):
    rng = np.random.default_rng(1000 * seed + int(round(100 * c)))   # same draws as Z153 / Z153b
    docs = Z.DOC_IDS if c >= 1.0 else sorted(rng.choice(Z.DOC_IDS, int(round(c * len(Z.DOC_IDS))), replace=False).tolist())
    B = Z.build(docs); W, WI = B["W"], B["WI"]; keyw = [w for w in W if w in Z.GKIND]
    lr = np.random.default_rng(10_000 + 1000 * seed + int(round(100 * c)) + int(round(1000 * f)))
    order = lr.permutation(len(keyw)); nl = int(round(f * len(keyw)))
    lore = [keyw[i] for i in order[:nl]]; ls = set(lore); held = [w for w in keyw if w not in ls]
    Q0 = lore_rows(W, WI, lore); isL = np.zeros(len(W)); isL[[WI[w] for w in lore]] = 1
    q = anchors_fit(B, Q0, isL, per_archive=True)
    hn = [w for w in held if w in Z.GCON and Z.GCON[w] != "place"]
    return dict(c=c, seed=seed, f=f, mode="per_archive", recurring_occurrences=B["nocc"], held_out=len(held),
                kind_accuracy=float(np.mean([kind_of(q, WI[w]) == Z.GKIND[w] for w in held])),
                majority_kind=collections.Counter(Z.GKIND[w] for w in held).most_common(1)[0][1] / len(held),
                concept_accuracy_nonplace=float(np.mean([Z.CONCEPTS[q[WI[w]].argmax()] == Z.GCON[w] for w in hn])) if hn else None,
                majority_concept_nonplace=collections.Counter(Z.GCON[w] for w in hn).most_common(1)[0][1] / len(hn) if hn else None)

def ceiling():
    B = Z.build(Z.DOC_IDS); W, WI = B["W"], B["WI"]; keyw = [w for w in W if w in Z.GKIND]
    Q0 = lore_rows(W, WI, keyw); out = {}
    for pa in (False, True):
        hits = collections.Counter(); tot = collections.Counter()
        for w in keyw:
            isL = np.zeros(len(W)); isL[[WI[x] for x in keyw if x != w]] = 1
            q = anchors_fit(B, Q0, isL, per_archive=pa); g = Z.GKIND[w]; tot[g] += 1; hits[g] += kind_of(q, WI[w]) == g
        out["per_archive" if pa else "pooled"] = dict(kind_accuracy=round(sum(hits.values()) / len(keyw), 3), n=len(keyw),
            by_kind={k: f"{hits[k]}/{tot[k]}" for k in Z.KINDS},
            balanced=round(float(np.mean([hits[k] / tot[k] for k in Z.KINDS if tot[k]])), 3))
    out["majority_kind"] = round(collections.Counter(Z.GKIND[w] for w in keyw).most_common(1)[0][1] / len(keyw), 3)
    return out

if __name__ == "__main__":
    t0 = time.time(); G = K["same_as_z153b"]; cells = []
    for c in (0.1, 0.25, 0.5, 1.0):
        for seed in (0, 1, 2):
            for f in (0.1, 0.25, 0.5):
                r = cell(c, seed, f); cells.append(r)
                print(f"c={c:<5} s={seed} f={f:<4} kind={r['kind_accuracy']:.3f} maj={r['majority_kind']:.3f} np={r['concept_accuracy_nonplace']}", flush=True)
    json.dump(dict(key="data/z153c_key.json", cells=cells), open(ROOT + "/data/_scratch/z153c_cells.json", "w"), indent=1)
    C = ceiling(); print("ceiling", C, f"{time.time()-t0:.0f}s")
    json.dump(C, open(ROOT + "/data/_scratch/z153c_ceiling.json", "w"), indent=1)
