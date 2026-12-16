"""Z364 (key data/z364_key.json): hand and findspot as clues to what a Linear B tablet records, against a stronger reader of the signs
(naive Bayes over every sign and the layout) than the ordered rule of Section 3.1. Writes data/z364_result.json; reads nothing else in data/."""
import os, sys, json, re, collections
import numpy as np, aegean
ROOT = os.environ["ATLAS_ROOT"]; A, SH = (10000, 1000) if "dry" not in sys.argv else (200, 20)
KIND = dict(A="people", V="people", C="livestock", D="livestock", E="grain and land", F="oil, figs, rations", G="aromatics", J="metal", K="vessels", L="cloth")
def truth(i):
    m = re.match(r"(KN|PY) ([A-Z][a-z]?)", i); s = m.group(2) if m else None
    return None if not m else "offerings" if s in ("Fp", "Fr", "Tn") else KIND.get(s[0], "other")
def room(f):
    m = re.match(r"(PY|KN),?\s*([^—\-]+)", f or ""); return m.group(2).strip().rstrip(",") if m else None
def feats(d):
    T = [t for t in d.tokens if t.kind.value != "separator"]; kinds = [t.kind.value for t in T]
    F = {"sign " + s for t in T if t.kind.value == "logogram" for s in [re.split(r"[+:;]", re.sub(r"[\[\]?]", "", t.text.upper()))[0]] if s}
    run = best = 0
    for a, b in zip(T, T[1:]):
        if a.kind.value == "word": run = run + 1 if b.kind.value == "numeral" and b.text == "1" else 0; best = max(best, run)
    n, w = kinds.count("numeral"), kinds.count("word"); F |= {f"run {best >= 3}", f"numerals {0 if n == 0 else 1 if n == 1 else 2 if n < 5 else 5}", f"words {0 if w < 2 else 2 if w < 5 else 5}", f"first {kinds[:1] == ['word']}"}
    return sorted(F)
rows = []
for d in aegean.load("damos"):
    t = truth(d.id) if d.id[:2] in ("KN", "PY") else None
    if t and any(x.kind.value in ("logogram", "word") for x in d.tokens): rows.append((d.id[:2], feats(d), t, room(d.meta.findspot), str(d.meta.scribe) if d.meta.scribe else None))
KS = sorted({r[2] for r in rows}); ix = {k: i for i, k in enumerate(KS)}; OLD = {("findspot", "PY"): .819, ("findspot", "KN"): .702, ("hand", "PY"): .816, ("hand", "KN"): .654}; out = {}
for col, clue in ((3, "findspot"), (4, "hand")):
    for site in ("PY", "KN"):
        R = [r for r in rows if r[0] == site and r[col]]; N = len(R); y = np.array([ix[r[2]] for r in R]); Y = np.eye(len(KS))[y]
        fs = {f: i for i, f in enumerate(sorted({f for r in R for f in r[1]}))}; X = np.zeros((N, len(fs)))
        for i, r in enumerate(R): X[i, [fs[f] for f in r[1]]] = 1
        nk = Y.sum(0) - Y; pk = (nk + 1e-9) / (N - 1); C = X.T @ Y; S = np.log(pk)
        for i in range(N):
            j = X[i] > 0; S[i] += np.log((C[j] - Y[i] + .5) / (nk[i] + 1)).sum(0)
        us = {u: i for i, u in enumerate(sorted({r[col] for r in R}))}; u = np.array([us[r[col]] for r in R])
        def withclue(u):
            T = np.zeros((len(us), len(KS))); np.add.at(T, u, Y); n = T[u] - Y; return (S + np.log((n + pk) / (n.sum(1, keepdims=True) + 1)) - np.log(pk)).argmax(1) == y
        r0, r1 = S.argmax(1) == y, withclue(u); d = r1.astype(float) - r0; g = np.random.default_rng([364, col, site == "KN"])
        D, M = np.bincount(u, d, len(us)), np.bincount(u, minlength=len(us)); b = [(lambda q: D[q].sum() / M[q].sum())(g.integers(0, len(us), len(us))) for _ in range(A)]
        sh = np.array([(withclue(g.permutation(u)).astype(float) - r0).mean() for _ in range(SH)]); lo, hi = np.percentile(b, [2.5, 97.5]); reach = int((sh >= d.mean()).sum())
        net = sorted(((name, int(D[i])) for name, i in us.items()), key=lambda t: -t[1])[:3]
        out[f"{clue} {site}"] = dict(tablets=N, units=len(us), ordered_rule=OLD[clue, site], signs=round(float(r0.mean()), 4), with_clue=round(float(r1.mean()), 4), gain=round(float(d.mean()), 4), gain_95=[round(float(lo), 4), round(float(hi), 4)], shuffles=SH, shuffles_that_reach=reach, largest_net_gain=net,
                                     verdict="NO STRONGER READER" if r0.mean() <= OLD[clue, site] else "HOLDS" if lo > 0 and reach == 0 else "DOES NOT HOLD")
P = dict(P1=all(v["signs"] > v["ordered_rule"] for v in out.values()), P2=all(out[f"hand {s}"]["verdict"] == "HOLDS" and out[f"hand {s}"]["gain"] < g_ for s, g_ in (("PY", .087), ("KN", .205))), P3=out["findspot KN"]["verdict"] == "HOLDS" and out["findspot PY"]["verdict"] != "HOLDS")
res = dict(test="Z364", kinds=KS, sets=out, predictions={k: bool(v) for k, v in P.items()})
if "dry" in sys.argv: print({k: (v["tablets"], v["units"]) for k, v in out.items()}); sys.exit()
json.dump(res, open(ROOT + "/data/z364_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False, indent=1))
