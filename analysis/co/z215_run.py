"""Z215 runner: one run (A, B, C or D, data/z215_key.json) per call: fit, export, exact CP-SAT optimum. Writes data/_scratch/z215_<run>.json."""
import os, sys, json, subprocess, time
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
import z215_model as Z, z147_model as m
run = sys.argv[1]
cfg = {"A": ("uniform", False, True), "B": ("clues", True, True), "C": ("clues", True, False), "D": ("uniform", True, True)}[run]
Z.setup(cfg[0], cfg[1]); Z.text(cfg[2]); t0 = time.time()
r = m.fit(chains=int(os.environ.get("CHAINS", 6)), sweeps=int(os.environ.get("SWEEPS", 200)))
inp = ROOT + f"/data/_scratch/z215_map_input_{run}.json"; outp = ROOT + f"/data/_scratch/z215_map_{run}.json"
m.export_map(r, inp)
subprocess.run([sys.executable, "-I", ROOT + "/analysis/co/z147_map_cpsat.py", inp, outp], check=True)
mp = json.load(open(outp))
res = dict(run=run, config=dict(prior=cfg[0], new_concepts=cfg[1], text=cfg[2]), seconds=round(time.time() - t0),
           cpsat=dict(status=mp["status"], objective=mp["objective"], bound=mp["bound"]), map=mp["readings"],
           gibbs_top={w: m.CONCEPTS[int(np.argmax(r["marg"][i]))] for i, w in enumerate(m.W)},
           marg={w: {m.CONCEPTS[c]: round(float(r["marg"][i, c]), 3) for c in np.argsort(-r["marg"][i])[:4]} for i, w in enumerate(m.W)},
           kind={w: m.KINDS[m.KOF[m.CI[c]]] for w, c in mp["readings"].items()})
json.dump(res, open(ROOT + f"/data/_scratch/z215_{run}.json", "w"), indent=1, ensure_ascii=False)
print(run, res["seconds"], "s", res["cpsat"])
