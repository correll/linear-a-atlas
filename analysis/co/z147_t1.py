"""Z147 T1 (pre-registered in CLAUDE.md; units and scoring fixed in data/z147_bindings.json before any model code):
held-out lore. For each unit: refit with the unit's terms removed, export the MAP problem for CP-SAT.
VARIANT=main | geo_off (reported) | m2 (exploratory, per-word averaged emissions). Scoring: z147_t1_score.py."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__)); import z147_model as M
ROOT = M.ROOT; V = os.environ.get("VARIANT", "main"); out = ROOT + "/data/_scratch/z147_t1"; os.makedirs(out, exist_ok=True)
B = json.load(open(ROOT + "/data/z147_bindings.json"))
for u in [None] + [x["unit"] for x in B["units"]]:
    r = M.fit(holdout=frozenset([u]) if u else frozenset(), geo=(V != "geo_off"), avg=(V == "m2"), gibbs=False, sig=(V == "sig"))
    name = (u or "U0 none").split()[0]
    M.export_map(r, f"{out}/{V}_{name}.json"); print(V, name, flush=True)
