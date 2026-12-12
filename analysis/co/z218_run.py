"""Z218 runner: one arm of data/z218_key.json per call; writes data/_scratch/z218_<arm>.json."""
import os, sys, json, subprocess, time, math
os.environ["Z147_DATA"] = "/data/_scratch/z217_data.json"; os.environ["Z147_FACTORS"] = "/data/_scratch/z217_factors.json"
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
import z218_model as Q, z217_model as K, z147_model as m
arm = sys.argv[1]
cfg = {"L": {}, "L1": dict(known=False), "LNOREL": dict(forbid=True), "L0": dict(novocab=True), "L2": dict(text=False), "L3": dict(prior="uniform"),
       "LH": dict(hard=True), "LH1": dict(hard=True, known=False), "LHNOREL": dict(hard=True, forbid=True), "LH2": dict(hard=True, text=False), "LH3": dict(hard=True, prior="uniform")}[arm]
info = Q.setup(cfg.get("known", True), cfg.get("text", True), cfg.get("prior", "clues"))
t0 = time.time(); r = m.fit(sig=True, no_pairs=True, gibbs=False)
inp, cvp, outp = (f"/tmp/z218_{x}_{arm}.json" for x in ("in", "cv", "out"))
m.export_map(r, inp)
json.dump({"lambda": math.log(10), "religious": [m.CI[c] for c in info["rel"]], "docs": K.sacred_docs(), "forbid_religious_on_sacred": cfg.get("forbid", False),
           "vocab": None if cfg.get("novocab") else dict(open=Q.OPEN, cap=3, mu=None if cfg.get("hard") else math.log(4))}, open(cvp, "w"))
subprocess.run([sys.executable, "-I", ROOT + "/analysis/co/z217_cpsat.py", inp, cvp, outp], check=True)
mp = json.load(open(outp)); U = json.load(open(inp))["unary"]
res = dict(arm=arm, config=cfg, seconds=round(time.time() - t0), cpsat={k: mp[k] for k in ("status", "objective", "bound", "sacred_docs", "sacred_docs_covered")},
           map=mp["readings"], kind={w: m.KINDS[m.KOF[m.CI[c]]] for w, c in mp["readings"].items()},
           marg={w: {m.CONCEPTS[c]: round(float(r["marg"][i, c]), 3) for c in np.argsort(-r["marg"][i])[:3]} for i, w in enumerate(m.W)},
           unary={w: {c: U[m.WI[w]][m.CI[c]] for c in ("m:bull-leaping", "m:boxing")} for w in m.W})
json.dump(res, open(ROOT + f"/data/_scratch/z218_{arm}.json", "w"), indent=1, ensure_ascii=False)
print(arm, res["seconds"], "s", res["cpsat"])
