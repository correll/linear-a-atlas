"""Z166: lore ladder on Linear A's known commodity signs (Z164 set-up, Z165 shrinkage k = 20, exact assignment and M1).
Rungs: R0 presence only (flat); R1 + measured vs counted; R2 + sex marks; R3 + sizes (= Z165 lore); R4 + abundance
(contaminated: author saw Linear A counts). Shuffled-lore control (500) at R3 and R2. Which rung carries Z165's 5 of 10?"""
import os, sys, json, math, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z164 as A, z165 as K
def specs(level):
    out = {}
    for c, v in A.LORE.items():
        s = dict(family=v["family"], measured={"measured": 0.5, "count": 0.5}, sizes=list(B.SIZES), sexed=None)
        if level >= 1: s["measured"] = dict(v["measured"])
        if level >= 2: s["sexed"] = v["sexed"]
        if level >= 3: s["sizes"] = list(v["sizes"])
        if level >= 4: s["abundance"] = v["abundance"]
        out[c] = s
    return out
def unary(occ, sp_all):
    keep = B.MEAS; B.MEAS = A.MEAS
    try:
        by = collections.defaultdict(list)
        for o in occ: by[o["s"]].append(o)
        signs = sorted(by); N = len(occ); names = sorted(sp_all); Sm = np.zeros((len(signs), len(names)))
        for j, c in enumerate(names):
            sp = sp_all[c]; pm, ps = B.profile(sp)
            for i, s in enumerate(signs):
                L = by[s]; u = np.mean([math.log(pm[o["meas"]] * 2) + (math.log(ps[o["size"]] * len(B.SIZES)) if o["size"] else 0.0) for o in L])
                if sp["sexed"] is not None:
                    fs = np.mean([o["sexed"] for o in L]); q = 0.6 if sp["sexed"] else 0.03; u += fs * math.log(q / 0.3) + (1 - fs) * math.log((1 - q) / 0.7)
                if "abundance" in sp:
                    share = len(L) / N; band = 2 if share >= 0.10 else 1 if share >= 0.01 else 0; u += math.log([0.7, 0.25, 0.05][abs(band - B.BANDS.index(sp["abundance"]))])
                Sm[i, j] = u
        return signs, names, Sm
    finally: B.MEAS = keep
def run(occ, sp_all):
    s, n, Sm = unary(occ, sp_all); S = K.shrink(s, Sm, occ, 20); r = A.scores(s, n, S); x = B.assign(S)
    r["assignment_right"] = sorted(c for j, c in enumerate(n) if x[:, j].any() and A.GOLD.get(s[int(np.argmax(x[:, j]))]) == c); return r
if __name__ == "__main__":
    la = A.build(); out = {}; rng = random.Random(166)
    for lv in range(5):
        r = run(la, specs(lv)); r.pop("greedy_choice", None)
        if lv in (2, 3):
            sh = []
            for _ in range(500):
                sp = specs(lv); keys = sorted(sp); vals = [sp[k] for k in keys]; rng.shuffle(vals); sh.append(run(la, dict(zip(keys, vals))))
            r["shuffled"] = {m: {"mean": round(float(np.mean([x[m] for x in sh])), 3), "q95": round(float(np.quantile([x[m] for x in sh], .95)), 3),
                                 "p": (sum(x[m] >= r[m] for x in sh) + 1) / 501} for m in ("exact", "m1")}
        out["R%d" % lv] = r; print("R%d" % lv, json.dumps(r, ensure_ascii=False), flush=True)
    json.dump(out, open(B.ROOT + "/data/z166_la_ladder.json", "w"), indent=1, ensure_ascii=False)
