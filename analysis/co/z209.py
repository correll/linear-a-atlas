"""Z209: Linear B counted priors vs Minoan lore on Linear A's known commodity signs. Key: data/z209_key.json."""
import os, sys, json, math, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z164 as A, z159 as Z9, z201 as Z
RHO, ALPHA, KAPPA = 0.2, 100.0, 10.0
M2 = ["measured", "count"]; NS = len(B.SIZES)
LORE = A.LORE; NAMES = sorted(LORE); MAPNAME = {"spice": "cyperus", "bronze": "copper"}
def lore_tables():
    keep = B.MEAS; B.MEAS = M2
    try:
        T = {}
        for c, sp in LORE.items():
            pm, ps = B.profile(sp); T[c] = dict(pm=np.array([pm[m] for m in M2]), ps=np.array([ps[s] for s in B.SIZES]), q=0.6 if sp["sexed"] else 0.03)
        return T
    finally: B.MEAS = keep
def counts(lb):
    by = collections.defaultdict(list)
    for o in lb:
        g = B.gold_of(o["s"]); g = MAPNAME.get(g, g)
        if g in LORE: by[g].append(o)
    return {c: dict(cm=np.array([sum(o["meas"] == m for o in by.get(c, [])) for m in M2], float), cs=np.array([sum(o["size"] == s for o in by.get(c, [])) for s in B.SIZES], float),
                    ns=float(sum(o["sexed"] for o in by.get(c, []))), n=len(by.get(c, []))) for c in NAMES}
def counted(C):
    return {c: dict(pm=(ALPHA / 2 + x["cm"]) / (ALPHA + x["n"]), ps=(ALPHA / NS + x["cs"]) / (ALPHA + x["cs"].sum()), q=min(.98, max(.02, (0.3 * ALPHA + x["ns"]) / (ALPHA + x["n"])))) for c, x in C.items()}
def merged(Lo, C):
    return {c: dict(pm=(KAPPA * Lo[c]["pm"] + x["cm"]) / (KAPPA + x["n"]), ps=(KAPPA * Lo[c]["ps"] + x["cs"]) / (KAPPA + x["cs"].sum()),
                    q=min(.98, max(.02, (KAPPA * Lo[c]["q"] + x["ns"]) / (KAPPA + x["n"])))) for c, x in C.items()}
def sx(Lo, C):
    Cc = counted(C); return {c: dict(pm=Lo[c]["pm"], ps=Cc[c]["ps"], q=Cc[c]["q"]) for c in NAMES}
def score(occ, T):
    by = collections.defaultdict(list)
    for o in occ: by[o["s"]].append(o)
    signs = sorted(by); S = np.zeros((len(signs), len(NAMES)))
    for i, s in enumerate(signs):
        Lx = by[s]; n = len(Lx); neff = n / (1 + (n - 1) * RHO); fs = np.mean([o["sexed"] for o in Lx])
        mi = [M2.index(o["meas"]) for o in Lx]; si = [B.SIZES.index(o["size"]) for o in Lx if o["size"]]
        for j, c in enumerate(NAMES):
            t = T[c]; per = (np.sum(np.log(t["pm"][mi] * 2)) + np.sum(np.log(t["ps"][si] * NS))) / n
            per += fs * math.log(t["q"] / 0.3) + (1 - fs) * math.log((1 - t["q"]) / 0.7); S[i, j] = per * neff
    return signs, S
def evaluate(occ, T, k=100, seed=0):
    signs, S = score(occ, T); g = lambda s: A.GOLD.get(s); avail = [c for c in NAMES if any(g(s) == c for s in signs)]
    ls = []
    for c in avail:
        col = S[:, NAMES.index(c)]; lp = col - np.logaddexp.reduce(col); ls.append(float(np.logaddexp.reduce([lp[i] for i, s in enumerate(signs) if g(s) == c])))
    m1 = np.mean([any(g(signs[i]) == c for i in np.argsort(-S[:, NAMES.index(c)])[:3]) for c in avail])
    r = np.random.default_rng(seed); ex = []
    for _ in range(k):
        x = B.assign(S + 1e-6 * r.standard_normal(S.shape)); ex.append(np.mean([g(signs[int(np.argmax(x[:, NAMES.index(c)]))]) == c for c in avail]))
    top = {c: signs[int(np.argmax(S[:, NAMES.index(c)]))] for c in avail}
    return dict(logscore=round(float(np.mean(ls)), 3), m1=round(float(m1), 3), exact=round(float(np.mean(ex)), 3), n_goods=len(avail), n_signs=len(signs), top_choice=top)
if __name__ == "__main__":
    la = A.build(); lb = Z9.la_occ(B.build(("Knossos", "Pylos"))[0]); Lo = lore_tables(); C = counts(lb); rng = random.Random(209)
    out = dict(lb_uses_per_good={c: x["n"] for c, x in C.items()})
    arms = dict(L=Lo, C=counted(C), M=merged(Lo, C), SX=sx(Lo, C))
    for a, T in arms.items(): out[a] = evaluate(la, T); print(a, out[a], flush=True)
    for a, mk in (("C", lambda Cs: counted(Cs)), ("SX", lambda Cs: sx(Lo, Cs))):
        null = []
        for _ in range(200):
            p = NAMES[:]; rng.shuffle(p); Cs = {c: C[q] for c, q in zip(NAMES, p)}; null.append(evaluate(la, mk(Cs), k=1)["logscore"])
        out[a]["shuffle_logscore_mean"] = round(float(np.mean(null)), 3); out[a]["p_logscore"] = (sum(x >= out[a]["logscore"] for x in null) + 1) / 201
        print(a, "shuffle", out[a]["shuffle_logscore_mean"], out[a]["p_logscore"], flush=True)
    ok = out["SX"]["logscore"] > out["L"]["logscore"] and out["SX"]["logscore"] > out["C"]["logscore"] and out["SX"]["p_logscore"] < 0.05
    out["verdict"] = "SX CONFIRMED" if ok else "FAILS"; print(out["verdict"])
    json.dump(out, open(B.ROOT + "/data/z209_la_counted_priors.json", "w"), indent=1)
