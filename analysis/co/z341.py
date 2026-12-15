"""Z341 (key data/z341_key.json): joint search over word meanings (meaning_anneal.py) against own contexts + known neighbours, 200 splits on Linear B.
Runs ten chunks with recorded seeds side by side and pools them. Writes data/z341_result.json. About 3 minutes."""
import os, sys, json, subprocess, tempfile
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; HERE = os.path.dirname(os.path.abspath(__file__)); N = 20; SEEDS = range(3411, 3421)
SET = dict(CLASSES="coarse", DOCLOGO="1", LAM="0.3", HIDE="0.3", RESTARTS="5", ITERS="20000", NSPLIT=str(N))
tmp = tempfile.mkdtemp(); os.mkdir(tmp + "/data")
base = {k: v for k, v in os.environ.items() if k not in ("POOL", "STEMTIE", "SCORE_EXCLUDE", "EDGES")}
P = [subprocess.Popen([sys.executable, "-I", HERE + "/meaning_anneal.py"], env=dict(base, **SET, SEED=str(s), SPLITLOG=f"{tmp}/{s}.log", OUTF=f"/data/z341_chunk_{s}.json"), stdout=subprocess.DEVNULL) for s in SEEDS]
assert all(p.wait() == 0 for p in P)
R = [json.loads(l) for s in SEEDS for l in open(f"{tmp}/{s}.log")]; assert len(R) == N * len(SEEDS)
h = json.load(open(ROOT + f"/data/z341_chunk_{SEEDS[0]}.json")); [os.remove(ROOT + f"/data/z341_chunk_{s}.json") for s in SEEDS]
m = lambda k: round(float(np.mean([r[k] for r in R])), 4); d = np.array([r["annealed"] - r["local"] for r in R]); u = np.array([r["local"] - r["unary"] for r in R])
out = dict(test="Z341", splits=len(R), eligible=h["eligible"], classes=h["classes"], settings=SET, seeds=list(SEEDS), annealed=m("annealed"), local=m("local"), own_contexts=m("unary"), commonest=m("majority"),
           annealed_minus_local=dict(mean=round(float(d.mean()), 4), lo=round(float(np.percentile(d, 2.5)), 4), hi=round(float(np.percentile(d, 97.5)), 4), share_positive=round(float((d > 0).mean()), 3)), local_minus_own=round(float(u.mean()), 4),
           verdict="GAIN" if d.mean() >= .01 else "NO GAIN")
json.dump(out, open(ROOT + "/data/z341_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
