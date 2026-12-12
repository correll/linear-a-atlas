"""Z217 runner: one arm of data/z217_key.json per call; writes data/_scratch/z217_<arm>.json."""
import os, sys, json, subprocess, time, math
os.environ["Z147_DATA"] = "/data/_scratch/z217_data.json"; os.environ["Z147_FACTORS"] = "/data/_scratch/z217_factors.json"
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
import z217_model as K, z147_model as m
arm = sys.argv[1]
cfg = {"K": dict(), "K0": dict(lam=0.0), "K1": dict(known=False), "K2": dict(text=False), "K3": dict(prior="uniform"),
       "NOREL": dict(forbid=True), "K1N": dict(known=False, lam=0.0), "KB": dict(amend=True), "K1B": dict(amend=True, known=False),
       "NORELB": dict(amend=True, forbid=True), "KB0": dict(amend=True, novocab=True)}[arm]
info = K.setup(cfg.get("prior", "clues"), cfg.get("known", True), cfg.get("text", True), amend=cfg.get("amend", False))
t0 = time.time(); r = m.fit(sig=True, no_pairs=True, gibbs=False)
inp = f"/tmp/z217_in_{arm}.json"; cvp = f"/tmp/z217_cv_{arm}.json"; outp = f"/tmp/z217_out_{arm}.json"
m.export_map(r, inp)
json.dump(dict(**{"lambda": cfg.get("lam", math.log(10))}, religious=[m.CI[c] for c in info["rel"]], docs=K.sacred_docs(),
               forbid_religious_on_sacred=cfg.get("forbid", False),
               vocab=dict(open=K.OPEN, cap=3, mu=math.log(4)) if cfg.get("amend") and not cfg.get("novocab") else None), open(cvp, "w"))
subprocess.run([sys.executable, "-I", ROOT + "/analysis/co/z217_cpsat.py", inp, cvp, outp], check=True)
mp = json.load(open(outp))
res = dict(arm=arm, config=cfg, seconds=round(time.time() - t0), cpsat={k: mp[k] for k in ("status", "objective", "bound", "sacred_docs", "sacred_docs_covered")},
           map=mp["readings"], kind={w: m.KINDS[m.KOF[m.CI[c]]] for w, c in mp["readings"].items()},
           marg={w: {m.CONCEPTS[c]: round(float(r["marg"][i, c]), 3) for c in np.argsort(-r["marg"][i])[:3]} for i, w in enumerate(m.W)})
json.dump(res, open(ROOT + f"/data/_scratch/z217_{arm}.json", "w"), indent=1, ensure_ascii=False)
print(arm, res["seconds"], "s", res["cpsat"])
