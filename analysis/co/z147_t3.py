"""Z147 T3 (pre-registered): export MAP inputs for each switch state; CP-SAT runs in the cloud; scoring compares optima."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__)); import z147_model as M
BASE = {"human_sacrifice": "off", "lb": "off"}
STATES = {"base": {}, "human_sacrifice_on": {"human_sacrifice": "on"}, "goddess_on": {"dominant_goddess": "on"},
          "central_on": {"palace_central": "on"}, "central_off": {"palace_central": "off"},
          "purpose_redistribution": {"palace_purpose": "redistribution"}, "purpose_mobilisation": {"palace_purpose": "mobilisation"},
          "quantity_on": {"quantity_direction": "on"}, "lb_on": {"lb": "on"}}
out = M.ROOT + "/data/_scratch/z147_t3"; os.makedirs(out, exist_ok=True)
for name, s in STATES.items():
    M.export_map(M.fit(state={**BASE, **s}, gibbs=False), f"{out}/{name}.json"); print(name, flush=True)
