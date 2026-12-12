"""Z202: lore prior vs statistical prior vs both, at the goods (writing) layer. Key: data/z202_key.json.
Lore tables: rung-5 hand lore (z162.rung_specs(5)). Counted tables: each good's measure mix, size mix, sex share and
abundance band counted on a TRAINING archive from the uses of its true sign(s). Arms: lore, data, joint_merged (one
Dirichlet-merged factor, kappa 10), joint_summed (two factors added). Per-use evidence tempered with rho 0.2 (Z201);
abundance once per sign. Exact assignment (z158.assign), log score (z201.logscore). Control: counted tables shuffled
among goods (200 draws)."""
import os, sys, json, math, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L, z201 as Z
RHO, KAPPA = 0.2, 10.0
NM, NS = len(B.MEAS), len(B.SIZES)
def band_of(share): return 2 if share >= 0.10 else 1 if share >= 0.01 else 0
def band_dist(b): return np.array([[0.7, 0.25, 0.05][abs(b - k)] for k in range(3)])
def lore_tables():
    T = {}
    for c, sp in L.rung_specs(5, []).items():
        pm, ps = B.profile(sp)
        T[c] = dict(pm=np.array([pm[m] for m in B.MEAS]), ps=np.array([ps[s] for s in B.SIZES]), q=0.6 if sp["sexed"] else 0.03,
                    band=band_dist(B.BANDS.index(sp["abundance"])), n=0)
    return T
def counted(train):
    by = collections.defaultdict(list)
    for o in train:
        g = B.gold_of(o["s"])
        if g: by[g].append(o)
    N = len(train); C = {}
    for c in B.PRES:
        Lc = by.get(c, [])
        cm = np.array([sum(o["meas"] == m for o in Lc) for m in B.MEAS], float)
        cs = np.array([sum(o["size"] == s for o in Lc) for s in B.SIZES], float)
        C[c] = dict(cm=cm, cs=cs, nsex=float(sum(o["sexed"] for o in Lc)), n=len(Lc), band=band_dist(band_of(len(Lc) / N)) if Lc else np.ones(3) / 3)
    return C
def data_tables(C):
    T = {}
    for c, x in C.items():
        n = x["n"]; ns = x["cs"].sum()
        T[c] = dict(pm=(1 / NM + x["cm"]) / (1 + n), ps=(1 / NS + x["cs"]) / (1 + ns), q=min(.98, max(.02, (0.3 + x["nsex"]) / (1 + n))), band=x["band"], n=n)
    return T
def merged_tables(Lo, C):
    T = {}
    for c, x in C.items():
        l = Lo[c]; n = x["n"]; ns = x["cs"].sum()
        T[c] = dict(pm=(KAPPA * l["pm"] + x["cm"]) / (KAPPA + n), ps=(KAPPA * l["ps"] + x["cs"]) / (KAPPA + ns),
                    q=min(.98, max(.02, (KAPPA * l["q"] + x["nsex"]) / (KAPPA + n))), band=(l["band"] + x["band"]) / 2 if n else l["band"], n=n)
    return T
def score(occ, T, names):
    by = collections.defaultdict(list)
    for o in occ: by[o["s"]].append(o)
    signs = sorted(s for s, Lx in by.items() if len({o["doc"] for o in Lx}) >= 2); N = len(occ)
    S = np.zeros((len(signs), len(names)))
    for i, s in enumerate(signs):
        Lx = by[s]; n = len(Lx); neff = n / (1 + (n - 1) * RHO); fs = np.mean([o["sexed"] for o in Lx]); b = band_of(n / N)
        mi = [B.MEAS.index(o["meas"]) for o in Lx]; si = [B.SIZES.index(o["size"]) for o in Lx if o["size"]]
        for j, c in enumerate(names):
            t = T[c]
            per = (np.sum(np.log(t["pm"][mi] * NM)) + np.sum(np.log(t["ps"][si] * NS))) / n
            per += fs * math.log(t["q"] / 0.3) + (1 - fs) * math.log((1 - t["q"]) / 0.7)
            S[i, j] = per * neff + math.log(t["band"][b] * 3)
    return signs, S
def tie_exact(signs, names, S, k=100, seed=0):
    """POST HOC (added after the first run showed exact ties): expected exact over k random tie-breaks (jitter 1e-6)."""
    r = np.random.default_rng(seed)
    return round(float(np.mean([B.evaluate(signs, names, S, B.assign(S + 1e-6 * r.standard_normal(S.shape)), B.FAM)["hit"] for _ in range(k)])), 3)
TIES = os.environ.get("TIES") == "1"
def evaluate(occ, T, names):
    signs, S = score(occ, T, names); r = (L.scores(signs, names, S)[0], round(Z.logscore(signs, names, S), 3))
    return r + (tie_exact(signs, names, S),) if TIES else r
def add(occ, T1, T2, names):
    s, S1 = score(occ, T1, names); _, S2 = score(occ, T2, names); S = S1 + S2; r = (L.scores(s, names, S)[0], round(Z.logscore(s, names, S), 3))
    return r + (tie_exact(s, names, S),) if TIES else r
if __name__ == "__main__":
    names = sorted(B.PRES); Lo = lore_tables(); rng = random.Random(202); out = {"kappa": KAPPA, "rho": RHO}
    cache = {}
    def get(sites):
        if sites not in cache: cache[sites] = B.build(sites)[0]
        return cache[sites]
    for test, train in ((("Pylos",), ("Knossos",)), (("Knossos",), ("Pylos",)), (("Thebes",), ("Knossos", "Pylos")), (("Mycenae", "Tiryns"), ("Knossos", "Pylos"))):
        occ = get(test); tr = get(train) if len(train) == 1 else get(("Knossos",)) + get(("Pylos",))
        C = counted(tr); D = data_tables(C); M = merged_tables(Lo, C)
        r = dict(train="+".join(train), lore=evaluate(occ, Lo, names), data=evaluate(occ, D, names), joint_merged=evaluate(occ, M, names), joint_summed=add(occ, Lo, D, names))
        keys = list(C); null = []
        for _ in range(200):
            perm = keys[:]; rng.shuffle(perm); Cs = {k: C[p] for k, p in zip(keys, perm)}; null.append(evaluate(occ, merged_tables(Lo, Cs), names))
        r["shuffle_logscore_mean"] = round(float(np.mean([x[1] for x in null])), 3); r["shuffle_exact_mean"] = round(float(np.mean([x[0] for x in null])), 3)
        r["p_logscore"] = (sum(x[1] >= r["joint_merged"][1] for x in null) + 1) / 201; r["p_exact"] = (sum(x[0] >= r["joint_merged"][0] for x in null) + 1) / 201
        name = "+".join(test); out[name] = r; print(name, r, flush=True)
    A = [out[k] for k in ("Pylos", "Knossos", "Thebes", "Mycenae+Tiryns")]
    a = sum(x["joint_merged"][1] > max(x["lore"][1], x["data"][1]) for x in A)
    b = sum(x["joint_merged"][0] >= max(x["lore"][0], x["data"][0]) for x in A)
    c = sum(x["joint_merged"][1] >= x["joint_summed"][1] for x in A)
    out["pass"] = dict(a_logscore_beats_both=a, b_exact_ge_both=b, c_merged_ge_summed=c, verdict="HOLDS" if a >= 3 and b >= 3 and c >= 3 else "FAILS")
    print(out["pass"]); json.dump(out, open(B.ROOT + "/data/z202_lore_vs_counted" + ("_ties" if TIES else "") + ".json", "w"), indent=1)
