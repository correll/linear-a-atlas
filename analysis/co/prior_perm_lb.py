"""Plans P17 K1 / P14 I5: permutation tests for the two document-level genre priors on Linear B. The scribe (or findspot)
labels are shuffled among documents of a site; the leave-one-out gain of signature + label over signature alone
(co/scribe_prior_lb.py rules) is recomputed. Run in chunks (NPERM, SEED) and summed: PRIOR=scribe|room.
Writes data/_scratch/prior_perm_<prior>_<site>_<seed>.json; co/prior_perm_combine.py adds the chunks."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, sys, io, contextlib
src = open(ROOT + "/analysis/co/scribe_prior_lb.py").read().split("MODELS = ")[0]
ns = {"__name__": "sp", "__file__": ROOT + "/analysis/co/scribe_prior_lb.py"}; sys.path.insert(0, ROOT + "/analysis/co")
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "sp", "exec"), ns)
rows, loo = ns["rows"], ns["loo"]
PRIOR = _os.environ.get("PRIOR", "scribe"); SITE = _os.environ.get("SITE", "PY"); N = int(_os.environ.get("NPERM", 500)); SEED = int(_os.environ.get("SEED", 1))
R = [dict(r) for r in rows if r["site"] == SITE]
gain = lambda R: loo(R, [("sig",), ("sig", PRIOR)]) - loo(R, [("sig",)])
obs = gain(R); rng = random.Random(SEED); labs = [r[PRIOR] for r in R]; ge = 0
for _ in range(N):
    rng.shuffle(labs)
    for r, l in zip(R, labs): r[PRIOR] = l
    ge += gain(R) >= obs - 1e-12
out = dict(prior=PRIOR, site=SITE, observed_gain=round(obs, 4), nperm=N, ge=ge, seed=SEED)
print(out); json.dump(out, open(ROOT + f"/data/_scratch/prior_perm_{PRIOR}_{SITE}_{SEED}.json", "w"))
