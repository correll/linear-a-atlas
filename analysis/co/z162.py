"""Z162: lore ladder on Linear B signs - which lore detail buys how much, and the ceiling of perfect lore.
Rungs (each adds to the one before): L0 presence only (flat profiles); L1 measured vs counted; L2 measure class
(dry / liquid / weight / small volume); L3 sizes; L4 sex marks; L5 abundance band; L6 oracle (each good's measure mix,
sizes, sex share and abundance taken from its TRUE sign's own uses: the best lore of this form could do).
Readings: exact assignment (z158.assign) and greedy; lists: M1 top-3 (z159). Pylos and Knossos, all tablets and 250 (5 draws)."""
import os, sys, json, random, collections, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B
def rung_specs(level, occ):
    out = {}
    for c, v in B.PRES.items():
        s = dict(family=v["family"], measured={m: 1 / len(B.MEAS) for m in B.MEAS}, sizes=list(B.SIZES), sexed=None)
        if level >= 1:
            cnt = v["measured"].get("count", 0.0); s["measured"] = {"count": cnt, **{m: (1 - cnt) / 4 for m in ("dry", "liquid", "weight", "vol_small")}}
        if level >= 2: s["measured"] = dict(v["measured"])
        if level >= 3: s["sizes"] = list(v["sizes"])
        if level >= 4: s["sexed"] = v["sexed"]
        if level >= 5: s["abundance"] = v["abundance"]
        out[c] = s
    if level == 6:   # oracle from the gold signs' own uses
        by = collections.defaultdict(list)
        for o in occ:
            g = B.gold_of(o["s"])
            if g: by[g].append(o)
        N = len(occ)
        for c in out:
            L = by.get(c)
            if not L: continue
            mc = collections.Counter(o["meas"] for o in L); sc = collections.Counter(o["size"] for o in L if o["size"])
            sz = [k for k, n in sc.items() if n / max(1, sum(sc.values())) >= 0.15] or list(B.SIZES)
            sh = len(L) / N
            out[c] = dict(family=out[c]["family"], measured={m: mc[m] / len(L) for m in B.MEAS}, sizes=sz,
                          sexed=np.mean([o["sexed"] for o in L]) > 0.3, abundance="staple" if sh >= .10 else "common" if sh >= .01 else "rare")
    return out
def unary(occ, specs):
    by = collections.defaultdict(list)
    for o in occ: by[o["s"]].append(o)
    signs = sorted(s for s, L in by.items() if len({o["doc"] for o in L}) >= 2); N = len(occ); names = sorted(specs)
    Sm = np.zeros((len(signs), len(names)))
    for j, c in enumerate(names):
        sp = specs[c]; pm, ps = B.profile(sp)
        for i, s in enumerate(signs):
            L = by[s]; u = np.mean([math.log(pm[o["meas"]] * len(B.MEAS)) + (math.log(ps[o["size"]] * len(B.SIZES)) if o["size"] else 0.0) for o in L])
            if sp.get("sexed") is not None:
                fs = np.mean([o["sexed"] for o in L]); q = 0.6 if sp["sexed"] else 0.03; u += fs * math.log(q / 0.3) + (1 - fs) * math.log((1 - q) / 0.7)
            if "abundance" in sp:
                share = len(L) / N; band = 2 if share >= 0.10 else 1 if share >= 0.01 else 0; u += math.log([0.7, 0.25, 0.05][abs(band - B.BANDS.index(sp["abundance"]))])
            Sm[i, j] = u
    return signs, names, Sm
def scores(signs, names, Sm):
    ex = B.evaluate(signs, names, Sm, B.assign(Sm), B.FAM)["hit"]
    g = np.zeros_like(Sm); g[Sm.argmax(0), np.arange(len(names))] = 1; gr = B.evaluate(signs, names, Sm, g, B.FAM)["hit"]
    avail = [c for c in names if any(B.gold_of(s) == c for s in signs)]
    m1 = float(np.mean([any(B.gold_of(signs[i]) == c for i in np.argsort(-Sm[:, names.index(c)])[:3]) for c in avail]))
    return ex, gr, m1
if __name__ == "__main__":
    occ, ctx = B.build(); res = []
    for site in ("Pylos", "Knossos"):
        O = [o for o in occ if o["site"] == site]; docs = sorted({o["doc"] for o in O})
        for n in (None, 250):
            R = collections.defaultdict(list)
            for seed in ([0] if n is None else range(5)):
                rng = random.Random(11 * (n or 0) + seed); keep = set(docs) if n is None else set(rng.sample(docs, n)); Os = [o for o in O if o["doc"] in keep]
                for lv in range(7): R[lv].append(scores(*unary(Os, rung_specs(lv, Os))))
            row = dict(site=site, size=n or len(docs), rungs={("L%d" % lv): [round(float(np.mean([x[k] for x in v])), 3) for k in range(3)] for lv, v in R.items()})
            res.append(row); print(row, flush=True)
    json.dump(dict(columns=["exact assignment hit", "greedy hit", "M1 top-3"], rows=res), open(B.ROOT + "/data/z162_lore_ladder.json", "w"), indent=1)
