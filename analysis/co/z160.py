"""Z160: global coupling done as a probabilistic model (owner's 'optimise translation pairs globally'), without the hard
one-to-one rule that hurt in Z158. Goods j take sign labels a_j; P(a) ~ exp(sum_j U[a_j, j] + lam * sum_(j,k in lore pairs)
C[a_j, a_k]), C = positive cosine of the signs' tablet-context vectors (diagonal 0, so related goods prefer different but
similar signs). Marginals by Gibbs sampling; top-3 lists scored as Z159 (M1 good -> signs, M2 sign -> goods from the
marginals normalised per sign). Linear A-like observables (z159 'la'). Usage: z160.py run"""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z159 as Z9
def pairs(names, concepts):
    jn = {c: j for j, c in enumerate(names)}; fams = collections.defaultdict(list)
    for c in names: fams[concepts[c]["family"]].append(c)
    P = {tuple(sorted((jn[a], jn[b]))) for L in fams.values() for a in L for b in L if a < b}
    P |= {tuple(sorted((jn[a], jn[b]))) for a, b in B.TOG if a in jn and b in jn}
    return sorted(P)
def gibbs(U, C, P, lam, sweeps=1500, burn=300, seed=0):
    rng = np.random.default_rng(seed); ns, nc = U.shape; nb = [[] for _ in range(nc)]
    for j, k in P: nb[j].append(k); nb[k].append(j)
    a = U.argmax(0).copy(); M = np.zeros((ns, nc))
    for t in range(sweeps):
        for j in rng.permutation(nc):
            e = U[:, j] + lam * sum(C[:, a[k]] for k in nb[j]) if nb[j] else U[:, j].copy()
            p = np.exp(e - e.max()); p /= p.sum(); a[j] = rng.choice(ns, p=p)
        if t >= burn: M[a, np.arange(nc)] += 1
    return M / M.sum(0, keepdims=True)
def metrics(signs, names, M, k=3):
    avail = [c for c in names if any(B.gold_of(s) == c for s in signs)]
    m1 = np.mean([any(B.gold_of(signs[i]) == c for i in np.argsort(-M[:, names.index(c)])[:k]) for c in avail])
    R = M / (M.sum(1, keepdims=True) + 1e-12); rows = [i for i, s in enumerate(signs) if B.gold_of(s) in names]
    m2 = np.mean([B.gold_of(signs[i]) in [names[j] for j in np.argsort(-R[i])[:k]] for i in rows])
    return float(m1), float(m2)
def cell(occ, ctx, lam, rng=None, shuffle=False):
    C0 = B.PRES
    if shuffle:
        keys = sorted(B.PRES); specs = [B.PRES[k] for k in keys]; rng.shuffle(specs); C0 = {k: dict(s, family=B.PRES[k]["family"]) for k, s in zip(keys, specs)}
    s, n, U = Z9.unary(occ, C0, "la"); docs = sorted({o["doc"] for o in occ})
    V = B.embed(ctx, docs, s); Cm = np.maximum(0, V @ V.T); np.fill_diagonal(Cm, 0)
    M = gibbs(U, Cm, pairs(n, B.PRES), lam, sweeps=int(os.environ.get("SWEEPS", 1500)))
    return metrics(s, n, M)
if __name__ == "__main__":
    occ, ctx = B.build(); res = []
    for site in ("Pylos", "Knossos"):
        O = [o for o in occ if o["site"] == site]; docs = sorted({o["doc"] for o in O})
        for n in (None, 250):
            for seed in ([0] if n is None else range(5)):
                rng = random.Random(11 * (n or 0) + seed); keep = set(docs) if n is None else set(rng.sample(docs, n)); Os = [o for o in O if o["doc"] in keep]
                r = dict(site=site, size=n or len(docs), seed=seed)
                for lam in (0.0, 1.0):
                    r["lam%g" % lam] = cell(Os, ctx, lam)
                sh = [cell(Os, ctx, 1.0, rng, True) for _ in range(20)]
                r["sh_m1_mean"] = float(np.mean([x[0] for x in sh])); r["sh_m1_q95"] = float(np.quantile([x[0] for x in sh], .95))
                res.append(r); print(r, flush=True)
    json.dump(res, open(os.environ.get("Z160_OUT", B.ROOT + "/data/_scratch/z160.json"), "w"), indent=1)
