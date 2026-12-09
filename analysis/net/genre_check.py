"""Follow-up of grammar_robust: formula words (stone and metal vessels and other inscribed objects) begin differently
from account words (word-initial propensity vs Knossos rho 0.24 against 0.66). Tests:
 (1) vocabulary effect: formula vocabulary with its 10 commonest words (by documents) removed; propensities weighted
     by documents instead of word types; account vocabulary drawn down to the formula vocabulary's size (NRES
     resamples) to see whether 0.24 is just what a vocabulary that small gives.
 (2) prefix/suffix balance (affix_matched's enrichment) for accounts and formulae separately, against Linear B drawn
     to each genre's word-type count (DRAWS); and accounts drawn to the formula size. Caveat: Linear B has no
     formula genre, so the formula comparison is against administrative Greek only.
Writes data/genre_check.json."""
import os, sys, json, random, collections
import numpy as np
from scipy.stats import spearmanr
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
gsrc = open(ROOT + "/analysis/net/grammar_matched.py").read(); exec(gsrc[:gsrc.index("LA = set()")])
asrc = open(ROOT + "/analysis/net/affix_matched.py").read(); exec(asrc[asrc.index("def counts(V)"):asrc.index("LAd = list")])
sys.path.insert(0, ROOT + "/analysis"); from support import support
rng = random.Random(53); NRES = int(os.environ.get("NRES", 10000)); ND = int(os.environ.get("DRAWS", 200)); NP = int(os.environ.get("NPSEUDO", 100))
ACC = {"Tablet", "Nodule", "Roundel", "Sealing", "Label", "Page tablet"}
LAD = list(aegean.load("lineara")); KN = [d for d in aegean.load("damos") if d.id.startswith("KN")]
LBD = [d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")]
KF = set().union(*[wt(d) for d in KN]); rk = rates(KF)
docs = {"accounts": [d for d in LAD if support(d) in ACC], "formulae": [d for d in LAD if support(d) not in ACC]}
V = {g: set().union(*[wt(d) for d in D]) for g, D in docs.items()}
def rho_ini(r, S=None):
    a = r[0]; b = rk[0]; S = sorted(set(a) & set(b)) if S is None else S
    return spearmanr([a[s] for s in S], [b[s] for s in S])[0] if len(S) > 5 else float("nan")
def rates_weighted(D):
    occ, ini = collections.Counter(), collections.Counter()
    for d in D:
        for w in wt(d):
            ini[w[0]] += 1
            for x in w: occ[x] += 1
    return {s: ini[s] / occ[s] for s in occ if occ[s] >= 5}, None
res = {"vocab": {g: len(v) for g, v in V.items()}}
dc = collections.Counter(w for d in docs["formulae"] for w in wt(d)); top10 = [w for w, _ in sorted(dc.items(), key=lambda kv: (-kv[1], kv[0]))[:10]]
res["initial"] = dict(accounts=round(float(rho_ini(rates(V["accounts"]))), 3), formulae=round(float(rho_ini(rates(V["formulae"]))), 3),
                      formulae_top10_removed=round(float(rho_ini(rates(V["formulae"] - set(top10)))), 3), top10=["-".join(w) for w in top10],
                      top10_share_of_formula_word_uses=round(sum(dc[w] for w in top10) / sum(dc.values()), 3),
                      formulae_document_weighted=round(float(rho_ini(rates_weighted(docs["formulae"]))), 3),
                      accounts_document_weighted=round(float(rho_ini(rates_weighted(docs["accounts"]))), 3))
A = sorted(V["accounts"]); n = len(V["formulae"]); sub = []
for _ in range(NRES): sub.append(rho_ini(rates(set(rng.sample(A, n)))))
sub = np.array([x for x in sub if x == x])
res["initial"]["accounts_drawn_to_formula_size"] = dict(resamples=len(sub), mean=round(float(sub.mean()), 3), p5=round(float(np.percentile(sub, 5)), 3), p95=round(float(np.percentile(sub, 95)), 3),
                                                       share_at_or_below_formulae=round(float(np.mean(sub <= res["initial"]["formulae"])), 4),
                                                       share_at_or_below_formulae_top10_removed=round(float(np.mean(sub <= res["initial"]["formulae_top10_removed"])), 4))
print("initial", res["initial"], flush=True)
# (2) prefix/suffix balance by genre
def lb_draw(k):
    D = LBD[:]; rng.shuffle(D); W = set()
    for d in D:
        W |= wt(d)
        if len(W) >= k: break
    return W
res["balance"] = {}
for g in ("accounts", "formulae"):
    e = enrich(V[g]); vals = [enrich(lb_draw(len(V[g])))["balance"] for _ in range(ND)]; b = np.array([x for x in vals if x is not None])
    res["balance"][g] = dict(e, linear_b=dict(draws=len(b), mean=round(float(b.mean()), 3), p5=round(float(np.percentile(b, 5)), 3), p95=round(float(np.percentile(b, 95)), 3),
                                              share_at_or_above_linear_a=round(float(np.mean(b >= e["balance"])), 4)) if e["balance"] is not None else None)
    print("balance", g, res["balance"][g], flush=True)
vals = [enrich(set(rng.sample(A, n)))["balance"] for _ in range(ND)]; b = np.array([x for x in vals if x is not None])
fb = res["balance"]["formulae"]["balance"]
res["balance"]["accounts_drawn_to_formula_size"] = dict(draws=len(b), mean=round(float(b.mean()), 3), p5=round(float(np.percentile(b, 5)), 3), p95=round(float(np.percentile(b, 95)), 3),
                                                        share_at_or_above_formulae=round(float(np.mean(b >= fb)), 4) if fb is not None else None)
print("balance acc@formula size", res["balance"]["accounts_drawn_to_formula_size"], flush=True)
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/genre_check.json", "w"), indent=1)
# which signs begin formula words far more (or less) often than they begin account words (signs with 5+ uses in both)
ra, rf = rates(V["accounts"])[0], rates(V["formulae"])[0]; S = sorted(set(ra) & set(rf)); dlt = sorted(((rf[s] - ra[s], s) for s in S), reverse=True)
res["initial_shift_by_sign"] = dict(signs=len(S), more_initial_in_formulae=[(s, round(d, 2)) for d, s in dlt[:5]], less_initial_in_formulae=[(s, round(d, 2)) for d, s in dlt[-5:]])
print("shift", res["initial_shift_by_sign"])
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/genre_check.json", "w"), indent=1)
