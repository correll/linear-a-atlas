"""Z216 runner: arms of data/z216_key.json; one per call. Writes data/_scratch/z216_<arm>.json."""
import os, sys, json, subprocess, time
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
import z215_model as Z, z147_model as m, z216_model as E
arm = sys.argv[1]
cfg = {"B2": ("clues", True, False, False), "E": ("clues", True, True, False), "F": ("clues", True, True, True),
       "G": ("clues", False, True, False), "H": ("uniform", True, True, False)}[arm]   # prior, text, concept evidence, site finds
Z.setup(cfg[0], True); Z.text(cfg[1])
E.install(E.evidence(site=cfg[3]) if cfg[2] else np.zeros((m.N, m.C)))
t0 = time.time(); r = m.fit(sig=True, chains=int(os.environ.get("CHAINS", 6)), sweeps=int(os.environ.get("SWEEPS", 200)), gibbs=os.environ.get("NOGIBBS") is None)
inp = f"/tmp/z216_in_{arm}_{os.getpid()}.json"; outp = f"/tmp/z216_out_{arm}_{os.getpid()}.json"
m.export_map(r, inp); subprocess.run([sys.executable, "-I", ROOT + "/analysis/co/z147_map_cpsat.py", inp, outp], check=True, capture_output=True)
mp = json.load(open(outp)); os.remove(inp); os.remove(outp)
res = dict(arm=arm, config=dict(prior=cfg[0], text=cfg[1], concept_evidence=cfg[2], site_finds=cfg[3]), seconds=round(time.time() - t0),
           cpsat=dict(status=mp["status"], objective=mp["objective"]), map=mp["readings"],
           marg={w: {m.CONCEPTS[c]: round(float(r["marg"][i, c]), 3) for c in np.argsort(-r["marg"][i])[:4]} for i, w in enumerate(m.W)},
           kind={w: m.KINDS[m.KOF[m.CI[c]]] for w, c in mp["readings"].items()})
json.dump(res, open(os.environ.get("OUT", ROOT + f"/data/_scratch/z216_{arm}.json"), "w"), indent=1, ensure_ascii=False)
print(arm, res["seconds"], "s", res["cpsat"])
