"""Z219 runner: one arm of data/z219_key.json per call; writes data/_scratch/z219_<arm>.json."""
import os, sys, json, subprocess, time, math
os.environ["Z147_DATA"] = "/data/_scratch/z217_data.json"; os.environ["Z147_FACTORS"] = "/data/_scratch/z217_factors.json"
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
import z218_model as Q, z219_model as V, z217_model as K, z147_model as m
arm = sys.argv[1]
cfg = {"P": {}, "P1": dict(known=False), "PNOREL": dict(forbid=True), "P2": dict(text=False), "PH": dict(shares="hand"), "PH1": dict(shares="hand", known=False),
       "PE": dict(em=True), "PE1": dict(em=True, known=False)}[arm]
info = Q.setup(cfg.get("known", True), cfg.get("text", True), "clues")
fit_kw = dict(sig=True, no_pairs=True, gibbs=False); hist = None
if cfg.get("em"): hist = V.em_shares(fit_kw)
else: V.install(cfg.get("shares", "wide"))
t0 = time.time(); r = m.fit(**fit_kw)
inp, cvp, outp = (f"/tmp/z219_{x}_{arm}.json" for x in ("in", "cv", "out"))
m.export_map(r, inp)
json.dump({"lambda": math.log(10), "religious": [m.CI[c] for c in info["rel"]], "docs": K.sacred_docs(), "forbid_religious_on_sacred": cfg.get("forbid", False),
           "vocab": dict(open=V.OPEN_ALL, cap=3, mu=None)}, open(cvp, "w"))
subprocess.run([sys.executable, "-I", ROOT + "/analysis/co/z217_cpsat.py", inp, cvp, outp], check=True)
mp = json.load(open(outp)); U = json.load(open(inp))["unary"]
res = dict(arm=arm, config=cfg, em_history=hist, seconds=round(time.time() - t0), cpsat={k: mp[k] for k in ("status", "objective", "bound", "sacred_docs", "sacred_docs_covered")},
           map=mp["readings"], kind={w: m.KINDS[m.KOF[m.CI[c]]] for w, c in mp["readings"].items()},
           marg={w: {m.CONCEPTS[c]: round(float(r["marg"][i, c]), 3) for c in np.argsort(-r["marg"][i])[:3]} for i, w in enumerate(m.W)},
           unary={w: {c: U[m.WI[w]][m.CI[c]] for c in ("m:bull-leaping", "m:boxing")} for w in m.W})
json.dump(res, open(ROOT + f"/data/_scratch/z219_{arm}.json", "w"), indent=1, ensure_ascii=False)
print(arm, res["seconds"], "s", res["cpsat"])
