"""Z348 (key data/z348_key.json): could wrong attributions at Haghia Triada explain its low agreement of hand and goods?
argv[1]: distances written by co/z348_dist.py. Run in a scratch copy. Writes data/z348_result.json."""
import os, sys, json, random, io, contextlib
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/net")
with contextlib.redirect_stdout(io.StringIO()): import goods_by_hand as G
g = G.g; N = 10000; r3 = lambda x: round(float(x), 4); T = sorted((t for t in g["LA"]["HT"] if t[2]), key=G.key); prof = g["profile"](T); k = G.agree(T); QS = [round(.05 * i, 2) for i in range(21)]
out = dict(test="Z348", samples=N, haghia_triada=r3(k), archives={}, verdict={})
Z = np.load(sys.argv[1]); h, t, D = Z["hand"], Z["tablet"], Z["dist"]; iu = np.triu_indices(len(t), 1); ok = ~np.isnan(D[iu]); a, b, d = iu[0][ok], iu[1][ok], D[iu][ok]; att = np.array([x.startswith("HT Scribe") for x in h])
face = t[a] == t[b]; two = att[a] & att[b] & ~face; same = two & (h[a] == h[b]); diff = two & (h[a] != h[b]); _, ti = np.unique(t, return_inverse=True); _, hi = np.unique(h, return_inverse=True)
def gaps(wt, wh):
    m = lambda q, w: (d[q] * w[q]).sum() / w[q].sum(); w2 = wt[ti[a]] * wt[ti[b]]; base = m(diff, w2); return base - m(same, w2 * wh[hi[a]]), base - m(face, wt[ti[a]])
dh, df = gaps(np.ones(ti.max() + 1), np.ones(hi.max() + 1)); rg = np.random.default_rng(348); B = np.array([gaps(rg.exponential(size=ti.max() + 1), rg.exponential(size=hi.max() + 1)) for _ in range(N)]); R = B[:, 0] / B[:, 1]; lo, hi_ = np.percentile(R, [2.5, 97.5])
out["drawings"] = dict(tablets_with_hand=len(set(t[att])), pairs_one_hand=int(same.sum()), pairs_different_hands=int(diff.sum()), tablets_two_faces=int(face.sum()), D_hand=r3(dh), D_hand_95=[r3(x) for x in np.percentile(B[:, 0], [2.5, 97.5])], D_face=r3(df), D_face_95=[r3(x) for x in np.percentile(B[:, 1], [2.5, 97.5])], ratio=r3(dh / df), ratio_95=[r3(lo), r3(hi_)]); print(out["drawings"], flush=True)
for name in ("PY", "KN", "PY Room 8", "KN I3"):
    g["rng"] = random.Random("Z348 " + name); rs = np.random.default_rng(list(map(ord, name))); L = [x for x in g["LB"][name] if x[2]]; f = g["matched_relaxed" if " " in name else "matched"]; V = np.empty((N, len(QS))); E = np.empty((N, len(QS)))
    for i in range(N):
        M, hh, ij = G.prep(f(L, prof)); true = hh[ij[0]] == hh[ij[1]]
        for j, q in enumerate(QS):
            z = hh.copy(); s = np.flatnonzero(rs.random(len(z)) < q); z[s] = rs.permutation(z[s]); V[i, j] = G.kap(M, z, ij); e = z[ij[0]] == z[ij[1]]; E[i, j] = true[e].mean() - true[~e].mean()
    p5, me, ex = np.percentile(V, 5, axis=0), V.mean(0), E.mean(0); j = next((j for j in range(len(QS)) if p5[j] <= k), None)
    out["archives"][name] = dict(q=QS, mean=[r3(x) for x in me], p5=[r3(x) for x in p5], pair_excess=[r3(x) for x in ex], q_star=QS[j], pair_excess_at_q_star=r3(ex[j]), q_mean=next(q for q, x in zip(QS, me) if x <= k)); print(name, out["archives"][name]["q_star"], r3(ex[j]), out["archives"][name]["q_mean"], flush=True)
    if " " not in name: out["verdict"][name] = "ERROR DOES NOT EXPLAIN IT" if lo > ex[j] else "NOT EXCLUDED"
json.dump(out, open(ROOT + "/data/z348_result.json", "w"), indent=1); print(out["verdict"])
