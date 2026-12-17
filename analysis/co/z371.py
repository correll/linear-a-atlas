"""Z371 (key data/z371_key.json): one more tablet for a Linear B word, evidence summed or averaged over its uses, on the hand-made key as well as on
the wide key of Z310 and Z311. Own code on the reader of co/z370.py (document kinds from the commodity signs, no ties). Writes data/z371_result.json.
'dry': numbers of words only."""
import os, sys, json, collections, numpy as np
_r = os.environ["ATLAS_ROOT"]; ONLY_SIZES = "dry" in sys.argv[1:]; src = open(_r + "/analysis/co/z370.py").read(); exec(src[:src.index("def prepare(")])
def run(G, s, length, seed, draws=200):
    cl = sorted(set(G.values())); ci = {c: i for i, c in enumerate(cl)}; nc = len(cl); U = collections.defaultdict(list)
    for di, (x, k) in enumerate(zip(D, kind)):
        if x[0] == s:
            for u in x[3]:
                if u[0] in G: U[u[0]].append((di, u[1:] if length else u[1:4], k))
    ws = sorted(U); y = np.array([ci[G[w]] for w in ws]); nd = np.array([len({u[0] for u in U[w]}) for w in ws])
    if ONLY_SIZES: return int((nd > 1).sum()), int((nd == 1).sum())
    fe = {f: i for i, f in enumerate(sorted({f for v in U.values() for _, a, _ in v for f in a}, key=str))}; uw = np.array([i for i, w in enumerate(ws) for _ in U[w]]); X = np.zeros((len(uw), len(fe))); K = np.array([k for w in ws for _, _, k in U[w]]); r = 0; g = np.random.default_rng(seed)
    for w in ws:
        for _, a, _ in U[w]: X[r, [fe[f] for f in a]] = 1; r += 1
    L = np.zeros((len(uw), nc)); LP = np.zeros((len(ws), nc))
    for f in range(5):
        tr = np.arange(len(ws))[uw] % 5 != f; Y1 = np.eye(nc)[y[uw[tr]]]; N = Y1.T @ X[tr]; V = N.sum(0) > 0; M = Y1.T @ np.eye(10)[K[tr]]; pr = Y1.sum(0)
        L[~tr] = X[~tr] @ np.where(V, np.log((N + 1) / (N.sum(1, keepdims=True) + V.sum())), 0).T + np.log((M + 1) / (M.sum(1, keepdims=True) + 10))[:, K[~tr]].T; LP[np.arange(len(ws)) % 5 == f] = np.log((pr + 1) / (pr.sum() + nc))
    def lp(i, rows, mean): v = LP[i] + (L[rows].mean(0) if mean else L[rows].sum(0)); m = v.max(); return v - m - np.log(np.exp(v - m).sum())
    two = [i for i in range(len(ws)) if nd[i] > 1]; out = {}
    R = {i: (np.where(uw == i)[0], np.array([u[0] for u in U[ws[i]]])) for i in two}
    for nm, mean in (("summed", False), ("averaged", True)):
        d, b0, a0, full = [], [], [], []
        for i in two:
            rows, doc = R[i]; full_ = lp(i, rows, mean); dd = sorted(set(doc)); pr_ = [lp(i, rows[doc != q], mean) for q in dd]   # every tablet of the word is withheld in turn
            d.append(np.mean([full_[y[i]] - p[y[i]] for p in pr_])); b0.append(np.mean([p.argmax() == y[i] for p in pr_])); a0.append(full_.argmax() == y[i]); full.append(full_[y[i]])
        d = np.array(d); J = g.integers(0, len(d), (10000, len(d))); q = np.quantile(d[J].mean(1), (.025, .975)); out[nm] = dict(words=len(d), change=round(float(d.mean()), 4), change_95=[round(float(v), 4) for v in q], right_before=round(float(np.mean(b0)), 4), right_after=round(float(np.mean(a0)), 4), log_probability=round(float(np.mean(full)), 4))
    return out
WK = W; cells = {}
for nm, G in (("wide key", WK), ("hand-made key", H)):
    for s, site in (("PY", "Pylos"), ("KN", "Knossos")):
        for length in (True, False): cells[f"{nm} | {site} | " + ("with length" if length else "without length")] = run(G, s, length, 371); print(nm, site, length, cells[f"{nm} | {site} | " + ("with length" if length else "without length")], flush=True)
if ONLY_SIZES: sys.exit()
v = {k: dict(summed="FALLS" if c["summed"]["change_95"][1] < 0 else "RISES" if c["summed"]["change_95"][0] > 0 else "UNDECIDED", averaged="RISES" if c["averaged"]["change_95"][0] > 0 else "FALLS" if c["averaged"]["change_95"][1] < 0 else "UNDECIDED") for k, c in cells.items()}
h = [v[f"hand-made key | {s} | with length"] for s in ("Pylos", "Knossos")]; n = sum(x == dict(summed="FALLS", averaged="RISES") for x in h); out = dict(test="Z371", cells=cells, outcome=v, verdict=["NOT SHOWN ON THE HAND-MADE KEY", "HOLDS AT ONE SITE", "HOLDS AT BOTH SITES"][n], predictions=dict(P1=all(v[f"wide key | {s} | with length"] == dict(summed="FALLS", averaged="RISES") for s in ("Pylos", "Knossos")), P2=all(x["summed"] == "FALLS" for x in h), P3=all(x["averaged"] == "RISES" for x in h)))
json.dump(out, open(ROOT + "/data/z371_result.json", "w"), indent=1); print(json.dumps(v, indent=1), out["verdict"], out["predictions"])
