"""Z149 (pre-registered): held-out L47 check. Exports MAP inputs with L47 and U5 removed, for sig=True and sig=False,
and the list of L47-bound words. Scoring in the cloud (z149_score.py)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__)); import z147_model as M
out = M.ROOT + "/data/_scratch/z149"; os.makedirs(out, exist_ok=True)
bound = sorted({t["w"] for t in M.F["unary"] if t["source"] == "L47 heading"})
json.dump(dict(bound=bound), open(out + "/bound.json", "w"))
for sig in (True, False):
    r = M.fit(gibbs=False, sig=sig, holdout=frozenset(["U5 other transaction words"]), drop_sources=frozenset(["L47 heading"]))
    M.export_map(r, f"{out}/{'sig' if sig else 'base'}.json"); print(sig, len(bound))
