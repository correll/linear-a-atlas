"""Stress tests of the positional-propensity result (data/grammar_matched.json): how often a sign ends a word agrees
weakly between Linear A and Knossos but strongly between Pylos and Knossos (same language).
Reference: Linear A word types vs the whole Knossos vocabulary; Pylos drawn (whole documents) to Linear A's
vocabulary size vs the whole Knossos vocabulary (DRAWS draws). Tests:
  bootstrap over signs     NBOOT resamples of the shared signs: CI of rho (Linear A) and of the Pylos-minus-Linear A gap
  sign set                 signs with 5+ (and 10+) uses in Linear A, Knossos and every Pylos draw alike
  leave one sign out       range of rho; and the five commonest shared signs removed
  genres within Linear A   accounts (tablets, nodules, roundels...) vs formulae (stone and metal vessels, other
                           inscribed objects), each against Pylos drawn to that genre's vocabulary size
Writes data/grammar_robust.json."""
import os, sys, json, random, collections
import numpy as np
from scipy.stats import spearmanr
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
src = open(ROOT + "/analysis/net/grammar_matched.py").read(); exec(src[:src.index("LA = set()")])
sys.path.insert(0, ROOT + "/analysis"); from support import support
rng.seed(41); nrng = np.random.default_rng(41)
NBOOT = int(os.environ.get("NBOOT", 10000)); ND = int(os.environ.get("DRAWS", 200))
LAD = list(aegean.load("lineara")); LA = set().union(*[wt(d) for d in LAD]); target = len(LA)
KN = [d for d in aegean.load("damos") if d.id.startswith("KN")]; PY = [d for d in aegean.load("damos") if d.id.startswith("PY")]
KF = set().union(*[wt(d) for d in KN])
def draw(D, k):
    D = D[:]; rng.shuffle(D); V = set()
    for d in D:
        V |= wt(d)
        if len(V) >= k: break
    return V
def occ(V): return collections.Counter(x for w in V for x in w)
def rho_on(a, b, S): return spearmanr([a[s] for s in S], [b[s] for s in S])[0] if len(S) > 5 else float("nan")
ra, rk = rates(LA), rates(KF)
res = {"vocab": dict(linear_a=target, knossos=len(KF))}
for which, nm in ((1, "final"), (0, "initial")):
    S = sorted(set(ra[which]) & set(rk[which])); a, b = ra[which], rk[which]
    obs = rho_on(a, b, S)
    Pd = [draw(PY, target) for _ in range(ND)]; Pr = [rates(P)[which] for P in Pd]
    pyl = [rho_on(p, b, sorted(set(p) & set(b))) for p in Pr]
    # bootstrap over signs (Linear A) and gap to a Pylos draw on the same resampled signs (signs present in that draw)
    A = np.array([a[s] for s in S]); B = np.array([b[s] for s in S]); boot, gap = [], []
    for i in range(NBOOT):
        ix = nrng.integers(0, len(S), len(S)); r = spearmanr(A[ix], B[ix])[0]; boot.append(r)
        p = Pr[i % ND]; Sp = [S[j] for j in ix if S[j] in p]
        if len(Sp) > 5: gap.append(spearmanr([p[s] for s in Sp], [b[s] for s in Sp])[0] - spearmanr([a[s] for s in Sp], [b[s] for s in Sp])[0])
    boot = np.array([x for x in boot if x == x]); gap = np.array([x for x in gap if x == x])
    out = dict(signs=len(S), linear_a=round(float(obs), 3), pylos=dict(mean=round(float(np.nanmean(pyl)), 3), p5=round(float(np.nanpercentile(pyl, 5)), 3), p95=round(float(np.nanpercentile(pyl, 95)), 3)),
               bootstrap_linear_a=dict(p2_5=round(float(np.percentile(boot, 2.5)), 3), p97_5=round(float(np.percentile(boot, 97.5)), 3)),
               bootstrap_gap_pylos_minus_linear_a=dict(mean=round(float(gap.mean()), 3), p2_5=round(float(np.percentile(gap, 2.5)), 3), share_at_or_below_0=round(float(np.mean(gap <= 0)), 4)))
    # common sign set: 5+ / 10+ uses in Linear A, Knossos and every Pylos draw
    oa, ok = occ(LA), occ(KF); op = [occ(P) for P in Pd]
    for m in (5, 10):
        C = sorted(s for s in S if oa[s] >= m and ok[s] >= m and all(o[s] >= m for o in op))
        pl = [rho_on(p, b, C) for p in Pr]
        out[f"common_{m}plus"] = dict(signs=len(C), linear_a=round(float(rho_on(a, b, C)), 3), pylos_mean=round(float(np.nanmean(pl)), 3), pylos_p5=round(float(np.nanpercentile(pl, 5)), 3))
    loo = [rho_on(a, b, [x for x in S if x != s]) for s in S]
    top5 = [s for s, _ in collections.Counter({s: oa[s] for s in S}).most_common(5)]
    out["leave_one_sign_out"] = dict(min=round(float(np.min(loo)), 3), max=round(float(np.max(loo)), 3), sign_at_max=S[int(np.argmax(loo))])
    out["top5_removed"] = dict(signs=top5, linear_a=round(float(rho_on(a, b, [x for x in S if x not in top5])), 3),
                               pylos_mean=round(float(np.nanmean([rho_on(p, b, [x for x in sorted(set(p) & set(b)) if x not in top5]) for p in Pr])), 3))
    res[nm] = out; print(nm, out, flush=True)
# genres within Linear A
ACC = {"Tablet", "Nodule", "Roundel", "Sealing", "Label", "Page tablet"}
G = {"accounts": set().union(*[wt(d) for d in LAD if support(d) in ACC]), "formulae and other objects": set().union(*[wt(d) for d in LAD if support(d) not in ACC])}
res["genres"] = {}
for g, V in G.items():
    r1 = rates(V); row = dict(vocab=len(V))
    for which, nm in ((1, "final"), (0, "initial")):
        S = sorted(set(r1[which]) & set(rk[which])); pl = []
        for _ in range(ND):
            p = rates(draw(PY, len(V)))[which]; pl.append(rho_on(p, rk[which], sorted(set(p) & set(rk[which]))))
        pl = np.array([x for x in pl if x == x])
        row[nm] = dict(signs=len(S), linear_a=round(float(rho_on(r1[which], rk[which], S)), 3), pylos_mean=round(float(pl.mean()), 3) if len(pl) else None,
                       pylos_p5=round(float(np.percentile(pl, 5)), 3) if len(pl) else None, share_pylos_at_or_below=round(float(np.mean(pl <= rho_on(r1[which], rk[which], S))), 4) if len(pl) else None)
    res["genres"][g] = row; print(g, row, flush=True)
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/grammar_robust.json", "w"), indent=1)
