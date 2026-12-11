"""Z136c (pre-registered in CLAUDE.md before running): the owner's tree drawn all at once, Linear B gate.
register -> family (commodities / food / livestock / none) -> word class. N complete assignments of all hidden words are
drawn from tree priors learned on visible words and weighted by the joint score (context unary + pairwise on document
edges); a per-word version weights each word on its own contexts. Same splits as Z136/Z136b; flat and local come from
Z136b's log (data/_scratch/meaning_tree_lb_sampled.jsonl)."""
import os as _os, sys, json, math, random, collections, re
_os.environ.setdefault("DOCLOGO", "1"); _os.environ.setdefault("RESTARTS", "1")
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
sys.path.insert(0, ROOT + "/analysis/co"); sys.path.insert(0, ROOT + "/analysis")
import numpy as np, aegean
import meaning_anneal as MA, meaning_tree as T
from scipy.stats import wilcoxon
N = int(_os.environ.get("NDRAW", 20000))
FOOD = {"GRA", "HORD", "FAR", "VIN", "OLE", "OLIV", "NI"}; LIVE = {"OVIS", "CAP", "BOS", "SUS", "EQU"}
FAMS = ["commodities", "food", "livestock", "none"]
def famof(lgs):
    c = collections.Counter()
    for x in lgs:
        b = re.split(r"[:;+\[\]]", x)[0].strip()
        if b in FOOD: c["food"] += 1
        elif b in LIVE: c["livestock"] += 1
        elif len(b) >= 3 and b.isalpha() and b.isupper() and b not in ("VIR", "MUL"): c["commodities"] += 1
    return c.most_common(1)[0][0] if c else "none"
docs = [d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")]
DF = {d.id: famof([t.text for t in d.tokens if t.kind.value == "logogram"]) for d in docs}
DS = {d.id: (d.meta.support or "?") for d in docs}
C, A, D, WD, elig, classes, logos = T.setup()
REG = lambda c: T.PATH[c][0]
def split(s):
    rng = random.Random(71 + 1000 * s); hid = set(rng.sample(elig, int(len(elig) * .3))); vis = {w: MA.LAB[w] for w in elig if w not in hid}
    H = sorted(hid); K = len(classes); ci = {c: i for i, c in enumerate(classes)}
    Uf, P, pr = MA.learn(C, A, vis, classes, logos)
    # tree priors from visible words
    regsup = collections.defaultdict(collections.Counter); cf = collections.defaultdict(collections.Counter)
    for w, c in vis.items():
        for k in WD[w]:
            regsup[DS[k]][REG(c)] += 1; cf[(REG(c), DF[k])][c] += 1
    def q(w):
        ks = WD[w] or [None]; out = np.zeros(K)
        pfam = collections.Counter(DF[k] for k in ks if k); pfam = {f: (pfam[f] + 1) / (sum(pfam.values()) + 4) for f in FAMS}
        for c in classes:
            r = REG(c); rs = collections.Counter()
            for k in ks:
                if k: rs.update(regsup[DS[k]])
            pr_r = (rs[r] + 1) / (sum(rs.values()) + 2)
            out[ci[c]] = pr_r * sum(pfam[f] * (cf[(r, f)][c] + .1) / (sum(cf[(r, f)][x] for x in classes if REG(x) == r) + .1 * sum(REG(x) == r for x in classes)) for f in FAMS)
        return out / out.sum()
    Q = np.array([q(w) for w in H])
    # context unary + pairwise with visible neighbours, and hidden-hidden edges
    hi = {w: i for i, w in enumerate(H)}; Pm = np.array([[P(a, b) for b in classes] for a in classes])
    U = np.array([[Uf(w, c) for c in classes] for w in H])
    E = collections.Counter()
    for u, v in A:
        if u in hi and v in vis: U[hi[u]] += MA.LAM * Pm[:, ci[vis[v]]]
        elif v in hi and u in vis: U[hi[v]] += MA.LAM * Pm[ci[vis[u]], :]
        elif u in hi and v in hi: E[(hi[u], hi[v])] += 1
    I = np.array([e[0] for e in E], dtype=int); J = np.array([e[1] for e in E], dtype=int); Wt = np.array(list(E.values()), dtype=float)
    # draws
    rg = np.random.default_rng(7600 + s); cum = Q.cumsum(1)
    logw = np.empty(N); X = np.empty((N, len(H)), dtype=np.int16)
    for a in range(0, N, 2000):
        b = min(N, a + 2000); r = rg.random((b - a, len(H), 1))
        x = (r > cum[None, :, :]).sum(2); x = np.minimum(x, K - 1); X[a:b] = x
        lw = U[np.arange(len(H))[None, :], x].sum(1)
        if len(I): lw += MA.LAM * (Pm[x[:, I], x[:, J]] * Wt[None, :]).sum(1)
        logw[a:b] = lw
    w_ = np.exp(logw - logw.max()); ess = w_.sum() ** 2 / (w_ ** 2).sum(); w_ /= w_.sum()
    res = {"split": s, "ess": float(ess), "hidden": len(H)}
    def evalm(name, post):
        claim = {}; leaf = {}
        for k, w in enumerate(H):
            pd = {c: float(post[k, ci[c]]) for c in classes}; claim[w] = T.claim_from_post(pd); leaf[w] = max(pd, key=pd.get)
        dp = [T.depth(claim[w], MA.LAB[w]) for w in H]; cl = [w for w in H if claim[w]]
        res[name] = dict(depth=float(np.mean(dp)), leaf_acc=float(np.mean([leaf[w] == MA.LAB[w] for w in H])), claims=len(cl),
                         claims_right=sum(T.depth(claim[w], MA.LAB[w]) > 0 for w in cl))
    post = np.zeros((len(H), K))
    for k in range(len(H)): post[k] = np.bincount(X[:, k], weights=w_, minlength=K)
    evalm("joint", post)
    pw = Q * np.exp(U - U.max(1, keepdims=True)); pw /= pw.sum(1, keepdims=True); evalm("perword", pw)
    return res
if __name__ == "__main__":
    LOG = ROOT + "/data/_scratch/meaning_tree_allatonce.jsonl"
    if _os.environ.get("POOL"):
        R = {r["split"]: r for r in map(json.loads, open(LOG))}; B = {r["split"]: r for r in map(json.loads, open(ROOT + "/data/_scratch/meaning_tree_lb_sampled.jsonl"))}
        S = sorted(R); out = dict(splits=len(S), ess_median=float(np.median([R[s]["ess"] for s in S])), ess_max=float(max(R[s]["ess"] for s in S)))
        for m, src in (("joint", R), ("perword", R), ("flat", B), ("local", B), ("tree_walk", B)):
            mm = "tree" if m == "tree_walk" else m
            out[m] = dict(depth=round(float(np.mean([src[s][mm]["depth"] for s in S])), 3), leaf_acc=round(float(np.mean([src[s][mm]["leaf_acc"] for s in S])), 3),
                          calibration=round(sum(src[s][mm]["claims_right"] for s in S) / max(1, sum(src[s][mm]["claims"] for s in S)), 3),
                          claims_per_split=round(float(np.mean([src[s][mm]["claims"] for s in S])), 1))
        for a in ("joint", "perword"):
            for b in ("flat", "local"):
                d = [R[s][a]["depth"] - B[s][b]["depth"] for s in S]
                out[a + "_minus_" + b] = dict(mean=round(float(np.mean(d)), 3), p_wilcoxon=float(wilcoxon(d, alternative="greater").pvalue) if any(d) else 1.0)
        out["degenerate"] = out["ess_median"] < 10
        out["PASS"] = out["joint_minus_flat"]["p_wilcoxon"] < .05 and out["joint_minus_local"]["p_wilcoxon"] < .05 and out["joint"]["calibration"] >= .75
        json.dump(out, open(ROOT + "/data/meaning_tree_allatonce.json", "w"), indent=1); print(json.dumps(out, indent=1))
    else:
        a, b = map(int, _os.environ.get("SPLITS", "0:20").split(":"))
        for s in range(a, b):
            r = split(s); open(LOG, "a").write(json.dumps(r) + "\n")
            print(s, round(r["ess"], 2), {k: (round(v["depth"], 3), v["claims"], v["claims_right"]) for k, v in r.items() if isinstance(v, dict)}, flush=True)
