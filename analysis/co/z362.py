"""Z362 (key data/z362_key.json): how many tablets of known kind before the hand helps? Run in a scratch copy with NORELIG=1.
Writes data/z362_result.json. 'dry' checks shapes and prints no outcome."""
import os, sys, json, itertools
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; DRY = "dry" in sys.argv; args = sys.argv; sys.argv = ["z361", "dry"]
src = open(ROOT + "/analysis/co/z361.py").read().split("for col, name in ((3")[0]; exec(compile(src, "z361", "exec")); sys.argv = args; DRY = "dry" in args
DR, TU = (300, 60) if not DRY else (2, 2); CS, AS, VS = (1, 5, 25), (1, 3, 10, 30), (0, 1); NS = (0, 5, 10, 20, 40, 60); FR = (.01, .05, .1, .25, .5)
EM = {s: emission(s) for s in ("PY", "KN")}; TB = {s: table(s, 3) for s in ("PY", "KN")}; BY = {s: [np.where(TB[s][2] == i)[0] for i in range(TB[s][2].max() + 1)] for s in TB}; OTHER = {"PY": "KN", "KN": "PY"}
def shape(site, g):
    by = BY[site]; free = list(g.permutation(len(by))); pick, lab = [], []
    for q, z in enumerate(SIZES):
        c = [i for i in free if len(by[i]) >= z]
        if not c: continue
        i = min(c, key=lambda i: len(by[i])); free.remove(i); pick += list(g.choice(by[i], z, replace=False)); lab += [q] * z
    sig, truth, _ = TB[site]; pk = np.array(pick); return sig[pk], truth[pk], np.unique(np.array(lab), return_inverse=True)[1]
def draw(site, setting, n, g):
    sig, truth, unit = TB[site] if setting == "C" else shape(site, g); kn = np.zeros(len(sig), bool)
    if setting == "B": 
        for u in range(unit.max() + 1):
            w = np.where(unit == u)[0]
            if len(w) > 1: kn[g.choice(w)] = True
    else: kn[g.choice(len(sig), int(round(n * len(sig))) if setting == "C" else n, replace=False)] = True
    return sig, truth, unit, kn
def right(d, E, c, a=None, v=None):
    sig, truth, unit, kn = d; h = ~kn; B = c * E; np.add.at(B, (sig[kn], truth[kn]), 1); B /= B.sum(1, keepdims=True); q = B[sig]
    if a is None: return float((np.argmax(q[h], 1) == truth[h]).mean())
    q = q.copy(); q[kn] = np.eye(NK)[truth[kn]]; m = q.mean(0) + 1e-12; w = np.where(kn, 1.0, v); nu = unit.max() + 1; S_ = np.zeros((nu, NK)); np.add.at(S_, unit, q * w[:, None]); n_ = np.bincount(unit, w, nu)
    r = (S_[unit] - q * w[:, None] + a * m) / (n_[unit] - w + a)[:, None]; return float((np.argmax(q * r / m, 1)[h] == truth[h]).mean())
out = {"test": "Z362", "shape": dict(tablets=sum(SIZES), hands=len(SIZES)), "results": {}}
for setting, levels in (("A", NS), ("B", (None,)), ("C", FR)):
    for n in levels:
        for site in ("PY", "KN"):
            o = OTHER[site]; g = np.random.default_rng([362, "ABC".index(setting), int(1000 * (n or 0)), site == "KN"]); T = [draw(o, setting, n, g) for _ in range(TU)]; E = EM[site]   # tuned at the other archive, whose map comes from this one
            c0 = max(CS, key=lambda c: np.mean([right(d, E, c) for d in T])); p1 = max(itertools.product(CS, AS, VS), key=lambda p: np.mean([right(d, E, *p) for d in T])); E = EM[o]
            X = [draw(site, setting, n, g) for _ in range(DR)]; r0 = np.array([right(d, E, c0) for d in X]); r1 = np.array([right(d, E, *p1) for d in X]); gn = r1 - r0
            R = dict(known=round(float(np.mean([d[3].sum() for d in X])), 1), tablets=len(X[0][0]), tuned=dict(without=c0, with_hand=list(p1)), right_without=round(float(r0.mean()), 4), right_with=round(float(r1.mean()), 4), gain=round(float(gn.mean()), 4), p5_95=[round(float(x), 4) for x in np.percentile(gn, [5, 95])], above_zero=round(float((gn > 1e-12).mean()), 3))
            out["results"][f"{setting} {n if n is not None else 'one per hand'} {site}"] = R; print(setting, n, site, "ok" if DRY else R, flush=True)
if not DRY:
    R = out["results"]; ok = [all(R[f"A {n} {s}"]["gain"] >= .02 and R[f"A {n} {s}"]["above_zero"] >= .8 for s in ("PY", "KN")) for n in NS]; need = next((n for i, n in enumerate(NS) if all(ok[i:])), None)
    out["holds_at"] = dict(zip(map(str, NS), ok)); out["number_needed"] = need if need is not None else "more than 60 of 103"
    out["predictions"] = {"P1": need is None or need > 20, "P2": need is not None, "P3": all(R[f"B one per hand {s}"]["gain"] > R[f"A 20 {s}"]["gain"] for s in ("PY", "KN"))}
    json.dump(out, open(ROOT + "/data/z362_result.json", "w"), indent=1); print(out["number_needed"], out["holds_at"], out["predictions"])
