"""Z343 (key data/z343_key.json): is the gain from the scribal hand on Linear B built in by attributions that followed the series?
The hand test of z342.py on all, on secure and on mixed hands. Run in a scratch copy with NORELIG=1. Writes data/z343_result.json.
About 5 minutes; 'dry' prints only the sizes of the subsets."""
import os, sys, json, re, collections, io, contextlib
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; assert os.environ.get("NORELIG") == "1"; sys.path.insert(0, ROOT + "/analysis/co")
with contextlib.redirect_stdout(io.StringIO()): import story_genres_lb as SLB
import aegean
MINF = 3; A, B, C = (100000, 10000, 10000) if "dry" not in sys.argv else (1000, 200, 200)
def room(f):
    m = re.match(r"(PY|KN),?\s*([^—\-]+)", f or ""); return m.group(2).strip().rstrip(",") if m else None
rows = []
for d in aegean.load("damos"):
    t = SLB.truth(d.id) if d.id[:2] in ("KN", "PY") else None
    if t and any(x.kind.value in ("logogram", "word") for x in d.tokens): rows.append((d.id[:2], SLB.guess(d), t, room(getattr(d.meta, "findspot", None)), str(d.meta.scribe) if getattr(d.meta, "scribe", None) else None))
K = {}; kind = lambda t: K.setdefault(t, len(K)); [kind(r[2]) for r in rows]; NK = len(K)
def first_max(T, order):   # the stored scripts take the kind met first in the archive when counts are equal
    return np.argmax(np.where(T > 0, T + order, -1), axis=1)
def gains(sig, unit, truth, w, OB, OU, pair):
    """right with, right without, per tablet; w = how often the tablet's unit was drawn; a unit's copies are units of their own."""
    i = np.arange(len(sig)); TB = np.zeros((sig.max() + 1, NK)); np.add.at(TB, (sig, truth), w); TU = np.zeros((pair.max() + 1, NK)); np.add.at(TU, (pair, truth), 1.0)
    b = TB[sig]; b[i, truth] -= w; u = TU[pair]; u[i, truth] -= 1
    p0 = first_max(b, OB[sig]); p1 = np.where(u.sum(1) >= MINF, first_max(u, OU[pair]), p0); return (p1 == truth), (p0 == truth)
def order(key, truth, n):   # small bonus for kinds met earlier in this table
    O = np.zeros((n, NK)); seen = collections.Counter()
    for k, t in zip(key, truth):
        if O[k, t] == 0: O[k, t] = .5 - .01 * seen[k]; seen[k] += 1
    return O
out = {}; NUM = re.compile(r"\d+[a-z]?"); ARMS = ("all", "secure", "mixed", "one kind")
for site in ("PY", "KN"):
    base = [r for r in rows if r[0] == site and r[4]]; sec = [r for r in base if NUM.fullmatch(r[4])]; kinds = collections.defaultdict(collections.Counter)
    for r in sec: kinds[r[4]][r[2]] += 1
    mix = {h for h, c in kinds.items() if sum(v >= 2 for v in c.values()) >= 2}
    for a_, arm in enumerate(ARMS):
        R = base if arm == "all" else sec if arm == "secure" else [r for r in sec if (r[4] in mix) == (arm == "mixed")]; col = 4; g = np.random.default_rng([343, a_, site == "KN"])
        if "dry" in sys.argv: print(site, arm, "tablets", len(R), "hands", len({r[4] for r in R})); continue
        ix = lambda v: (lambda U: np.array([U[x] for x in v]))({x: i for i, x in enumerate(sorted(set(v)))})
        sig, truth, unit = ix([r[1] for r in R]), np.array([K[r[2]] for r in R]), ix([r[col] for r in R]); NU = unit.max() + 1; OB = order(sig, truth, sig.max() + 1)
        def one(unit, w):
            pair = ix(list(zip(unit.tolist(), sig.tolist()))); return gains(sig, unit, truth, w, OB, order(pair, truth, pair.max() + 1), pair)
        r1, r0 = one(unit, np.ones(len(R))); d = r1.astype(float) - r0; obs = d.mean()
        S, N = np.bincount(unit, d, NU), np.bincount(unit, minlength=NU); a = np.concatenate([(lambda j: S[j].sum(1) / N[j].sum(1))(g.integers(0, NU, (1000, NU))) for _ in range(A // 1000)])
        pair = ix(list(zip(unit.tolist(), sig.tolist()))); OU = order(pair, truth, pair.max() + 1); b = []
        for _ in range(B):
            w = np.bincount(g.integers(0, NU, NU), minlength=NU)[unit].astype(float)
            x1, x0 = gains(sig, unit, truth, w, OB, OU, pair); b.append(((x1.astype(float) - x0) * w).sum() / w.sum())
        n = [(lambda x: x[0].mean() - x[1].mean())(one(g.permutation(unit), np.ones(len(R)))) for _ in range(C)]
        q = lambda v: [round(float(x), 4) for x in np.percentile(v, [2.5, 97.5])]; p = (sum(x >= obs - 1e-12 for x in n) + 1) / (C + 1)
        o = out[f"{arm} {site}"] = dict(tablets=len(R), units=int(NU), right_without=round(float(r0.mean()), 4), right_with=round(float(r1.mean()), 4), gain=round(float(obs), 4), interval_a=q(a), interval_b=q(b),
                                         helped=int((d > 0).sum()), hurt=int((d < 0).sum()), shuffled_mean=round(float(np.mean(n)), 4), shuffled_95=round(float(np.percentile(n, 95)), 4), p=round(float(p), 5))
        o["clear_of_zero"] = o["interval_a"][0] > 0 and o["interval_b"][0] > 0; o["beats_shuffles"] = bool(p < .01); o["verdict"] = "PASS" if o["clear_of_zero"] and o["beats_shuffles"] else "SHUFFLES ONLY" if o["beats_shuffles"] else "INTERVAL ONLY" if o["clear_of_zero"] else "FAIL"
        print(arm, site, o, flush=True)
if "dry" not in sys.argv:
    z = json.load(open(ROOT + "/data/z342_result.json"))["results"]; assert all(out["all " + t]["gain"] == z["hand " + t]["gain"] for t in ("PY", "KN"))
    json.dump(dict(test="Z343", draws=dict(a=A, b=B, c=C), results=out, verdict={t: "NOT JUST BUILT IN" if out["mixed " + t]["verdict"] == "PASS" else "BUILT IN NOT EXCLUDED" for t in ("PY", "KN")}), open(ROOT + "/data/z343_result.json", "w"), indent=1)
