"""Z360 (key data/z360_key.json): does the hand or findspot help to tell what a tablet records when no kind in the archive is known?
Run in a scratch copy with NORELIG=1 (ATLAS_ROOT=<scratch>). Writes data/z360_result.json. 'dry' checks shapes only and prints no outcome."""
import os, sys, json, re, collections, io, contextlib
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; assert os.environ.get("NORELIG") == "1"; sys.path.insert(0, ROOT + "/analysis/co"); DRY = "dry" in sys.argv
with contextlib.redirect_stdout(io.StringIO()): import story_genres_lb as SLB
import aegean
WEIGHTS = (1, 3, 10, 30, 100); STEPS, BOOT, SHUF, DRAWS = (200, 100000, 1000, 300) if not DRY else (5, 1000, 5, 3)
def room(f):
    m = re.match(r"(PY|KN),?\s*([^—\-]+)", f or ""); return m.group(2).strip().rstrip(",") if m else None
rows = []
for d in aegean.load("damos"):
    t = SLB.truth(d.id) if d.id[:2] in ("KN", "PY") else None
    if t and any(x.kind.value in ("logogram", "word") for x in d.tokens): rows.append((d.id[:2], SLB.guess(d), t, str(d.meta.scribe) if getattr(d.meta, "scribe", None) else None, room(getattr(d.meta, "findspot", None))))
KIND = sorted({r[2] for r in rows} | {r[1] for r in rows}); IX = {k: i for i, k in enumerate(KIND)}; NK = len(KIND)
def emission(site):
    T = np.full((NK, NK), .5)
    for r in rows:
        if r[0] == site: T[IX[r[2]], IX[r[1]]] += 1
    return T / T.sum(1, keepdims=True)                       # P(signs | kind), kinds in rows
def mix(site):
    c = np.full(NK, .5)
    for r in rows:
        if r[0] == site: c[IX[r[2]]] += 1
    return c / c.sum()
def fit(sig, unit, E, p0, a):
    """most probable kind of each tablet; a None = one mix for the whole archive"""
    L = E[:, sig].T; m = p0.copy()
    if a is None:
        for _ in range(STEPS): q = L * m; q /= q.sum(1, keepdims=True); m = q.mean(0)
        return np.argmax(L * m, 1)
    nu = unit.max() + 1; P = np.tile(m, (nu, 1)); n = np.bincount(unit, minlength=nu)[:, None]
    for _ in range(STEPS):
        q = L * P[unit]; q /= q.sum(1, keepdims=True); m = q.mean(0); S = np.zeros((nu, NK)); np.add.at(S, unit, q); P = (S + a * m) / (n + a)
    return np.argmax(L * P[unit], 1)
def table(site, col):
    R = [r for r in rows if r[0] == site and r[col]]; U = {u: i for i, u in enumerate(sorted({r[col] for r in R}))}
    return np.array([IX[r[1]] for r in R]), np.array([IX[r[2]] for r in R]), np.array([U[r[col]] for r in R])
la = [o for o in json.load(open(ROOT + "/data/objects.json")) if str(o["id"]).startswith("HT") and o.get("scribe") and str(o.get("object", o.get("support", ""))).startswith("Tablet")]
SIZES = sorted(collections.Counter(o["scribe"] for o in la).values(), reverse=True); out = {"test": "Z360", "haghia_triada": dict(tablets=len(la), hands=len(SIZES), tablets_per_hand=SIZES), "results": {}}
print("tablets", len(rows), "kinds", NK, "Haghia Triada", len(la), len(SIZES), SIZES)
for col, name in ((3, "hand"), (4, "findspot")):
    for site, other in (("PY", "KN"), ("KN", "PY")):
        g = np.random.default_rng([360, col, site == "KN"]); E, p0 = emission(other), mix(other); s0, t0, u0 = table(other, col)
        tune = {a: float((fit(s0, u0, E, p0, a) == t0).mean()) for a in WEIGHTS}; a = max(WEIGHTS, key=lambda w: tune[w])
        sig, truth, unit = table(site, col); nu = unit.max() + 1; r0 = fit(sig, unit, E, p0, None) == truth; r1 = fit(sig, unit, E, p0, a) == truth; d = r1.astype(float) - r0; obs = d.mean()
        S, N = np.bincount(unit, d, nu), np.bincount(unit, minlength=nu); bt = np.concatenate([(lambda j: S[j].sum(1) / N[j].sum(1))(g.integers(0, nu, (1000, nu))) for _ in range(BOOT // 1000)])
        null = [float((fit(sig, g.permutation(unit), E, p0, a) == truth).mean() - r0.mean()) for _ in range(SHUF)]; ci = [round(float(x), 4) for x in np.percentile(bt, [2.5, 97.5])]; p = (sum(x >= obs - 1e-12 for x in null) + 1) / (SHUF + 1)
        o = dict(tablets=len(sig), units=int(nu), weight=a, tuning={str(k): round(v, 4) for k, v in tune.items()}, right_without=round(float(r0.mean()), 4), right_with=round(float(r1.mean()), 4), gain=round(float(obs), 4), ci95=ci, p=round(p, 4), shuffled_mean=round(float(np.mean(null)), 4),
                 other_weights={str(w): round(float((fit(sig, unit, E, p0, w) == truth).mean() - r0.mean()), 4) for w in WEIGHTS}, net_tablets=int(d.sum()), units_with_most_net_gain=[[int(N[i]), int(S[i])] for i in np.argsort(-S)[:5]], passes=bool(ci[0] > 0 and p < .01))
        if col == 3:
            by = [np.where(unit == i)[0] for i in range(nu)]; gn = []
            for _ in range(DRAWS):
                free = list(g.permutation(nu)); pick, lab = [], []
                for q, z in enumerate(SIZES):
                    c = [i for i in free if len(by[i]) >= z]
                    if not c: continue
                    i = min(c, key=lambda i: len(by[i])); free.remove(i); pick += list(g.choice(by[i], z, replace=False)); lab += [q] * z
                pk, lb = np.array(pick), np.unique(np.array(lab), return_inverse=True)[1]; gn.append(float((fit(sig[pk], lb, E, p0, a) == truth[pk]).mean() - (fit(sig[pk], lb, E, p0, None) == truth[pk]).mean()))
            o["at_linear_a_size"] = dict(draws=DRAWS, tablets=len(pk), mean_gain=round(float(np.mean(gn)), 4), percentiles_5_95=[round(float(x), 4) for x in np.percentile(gn, [5, 95])], share_above_zero=round(float(np.mean(np.array(gn) > 0)), 3))
        out["results"][f"{name} {site}"] = o; print(name, site, "done" if DRY else o, flush=True)
if not DRY:
    R = out["results"]; K = json.load(open(ROOT + "/data/z342_result.json"))["results"]
    out["verdict"] = {c: "PASSES" if all(R[f"{c} {s}"]["passes"] for s in ("PY", "KN")) else "PASSES AT " + [s for s in ("PY", "KN") if R[f"{c} {s}"]["passes"]][0] + " ONLY" if any(R[f"{c} {s}"]["passes"] for s in ("PY", "KN")) else "FAILS" for c in ("hand", "findspot")}
    out["predictions"] = {"P1": all(R[f"hand {s}"]["gain"] < K[f"hand {s}"]["gain"] / 2 for s in ("PY", "KN")), "P2": out["verdict"]["hand"] != "PASSES", "P3": out["verdict"]["findspot"] == "FAILS"}
    json.dump(out, open(ROOT + "/data/z360_result.json", "w"), indent=1); print(out["verdict"], out["predictions"])
