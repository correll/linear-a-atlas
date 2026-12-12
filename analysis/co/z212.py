"""Z212: calibrated kind posteriors from the rung-2 goods prior; gate on Linear B, output for Linear A. Key: data/z212_key.json."""
import os, sys, json, math, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z164 as A, z159 as Z9
RHO = 0.2; M2 = ["measured", "count"]; KINDS = ["crop", "animal", "people", "other"]
KOF = {"grain": "crop", "food": "crop", "liquid": "crop", "aromatic": "crop", "livestock": "animal", "people": "people"}
def tables(specs):
    T = {}
    for c, sp in specs.items():
        m = sp["measured"]; cnt = m.get("count", 0.0); pm = np.array([0.15 / 2 + 0.85 * (1 - cnt), 0.15 / 2 + 0.85 * cnt])
        T[c] = dict(pm=pm, q=0.6 if sp["sexed"] else 0.03, kind=KOF.get(sp["family"], "other"))
    return T
def kind_post(occ, T, temp=1.0):
    by = collections.defaultdict(list)
    for o in occ: by[o["s"]].append(o)
    P = {}
    for s, Lx in by.items():
        n = len(Lx); neff = n / (1 + (n - 1) * RHO); fs = np.mean([o["sexed"] for o in Lx]); mi = [M2.index(o["meas"]) for o in Lx]
        sc = {}
        for c, t in T.items():
            per = np.sum(np.log(t["pm"][mi] * 2)) / n + fs * math.log(t["q"] / 0.3) + (1 - fs) * math.log((1 - t["q"]) / 0.7)
            sc[c] = per * neff / temp
        lk = np.array([np.logaddexp.reduce([v for c, v in sc.items() if T[c]["kind"] == k]) - math.log(sum(T[c]["kind"] == k for c in T)) for k in KINDS])
        P[s] = np.exp(lk - np.logaddexp.reduce(lk))
    return P
def metrics(P, truth):
    ss = [s for s in truth if s in P]; y = np.array([KINDS.index(truth[s]) for s in ss]); Q = np.array([P[s] for s in ss])
    top = Q.argmax(1); conf = Q.max(1); acc = float((top == y).mean())
    brier = float(np.mean(np.sum((Q - np.eye(len(KINDS))[y]) ** 2, 1))); ll = float(np.mean(np.log(Q[np.arange(len(y)), y] + 1e-12)))
    ece = 0.0
    for lo in np.arange(0, 1, 0.1):
        m = (conf > lo) & (conf <= lo + 0.1)
        if m.any(): ece += m.mean() * abs((top[m] == y[m]).mean() - conf[m].mean())
    maj = collections.Counter(y).most_common(1)[0][1] / len(y)
    return dict(n=len(ss), accuracy=round(acc, 3), commonest=round(maj, 3), brier=round(brier, 3), logloss=round(ll, 3), ece=round(float(ece), 3), mean_conf=round(float(conf.mean()), 3))
def lb_truth(occ):
    c = collections.Counter(o["s"] for o in occ)
    return {s: KOF.get(B.PRES[B.gold_of(s)]["family"], "other") for s in c if c[s] >= 2 and B.gold_of(s) in B.PRES}
if __name__ == "__main__":
    TB = tables(B.PRES); TA = tables(A.LORE); out = {}
    kn = Z9.la_occ(B.build(("Knossos",))[0]); py = Z9.la_occ(B.build(("Pylos",))[0])
    grid = [0.5, 1, 1.5, 2, 3, 5, 8, 12, 20]
    fit = {t: metrics(kind_post(kn, TB, t), lb_truth(kn))["logloss"] for t in grid}; T = max(grid, key=lambda t: fit[t]); out["temperature_knossos"] = T; out["temperature_fit"] = fit
    for name, occ in (("Knossos", kn), ("Pylos", py)):
        out[name] = dict(untempered=metrics(kind_post(occ, TB), lb_truth(occ)), tempered=metrics(kind_post(occ, TB, T), lb_truth(occ))); print(name, out[name], flush=True)
    la = A.build(); kt = {s: KOF.get(A.LORE[g]["family"], "other") for s, g in A.GOLD.items()}
    for arm, t in (("untempered", 1.0), ("tempered", T)):
        P = kind_post(la, TA, t); out["LinearA_" + arm] = dict(known=metrics(P, kt), known_detail={s: dict(truth=kt[s], post=dict(zip(KINDS, np.round(P[s], 2).tolist()))) for s in kt if s in P},
                                                         unknown={s: dict(zip(KINDS, np.round(p, 2).tolist())) for s, p in sorted(P.items()) if s not in kt})
        print("LA", arm, out["LinearA_" + arm]["known"], flush=True)
    u = all(out[s]["untempered"]["ece"] <= 0.10 and out[s]["untempered"]["accuracy"] > out[s]["untempered"]["commonest"] for s in ("Knossos", "Pylos"))
    t = out["Pylos"]["tempered"]["ece"] <= 0.10 and out["Pylos"]["tempered"]["accuracy"] > out["Pylos"]["tempered"]["commonest"] and out["LinearA_tempered"]["known"]["ece"] <= 0.10
    out["verdict"] = "CALIBRATED (untempered)" if u else "CALIBRATED (tempered)" if t else "FAILS"; print(out["verdict"], "T", T)
    json.dump(out, open(B.ROOT + "/data/z212_kind_posteriors.json", "w"), indent=1)
