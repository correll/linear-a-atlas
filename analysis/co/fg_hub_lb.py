"""Plan P15 G33: does the Pylos genre gain depend on hub words? Weights fixed at the Knossos-tuned values (shared-word 2,
room 0.5), signature calibrated on Knossos; hub words (on more than H Pylos documents) dropped from the tie, H = all, 50,
20, 10. G34: tie restricted to words whose documents concentrate in one signature genre (0.5, 0.7). Also lists the 15 commonest Pylos words of the tie with their gold class. Writes data/fg_hub_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, sys, io, contextlib
src = open(ROOT + "/analysis/co/factor_graph_lb.py").read().split("GRID_C = ")[0]
ns = {"__name__": "fg", "__file__": ROOT + "/analysis/co/factor_graph_lb.py"}
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
_os.environ.setdefault("RESTARTS", "1"); _os.environ.setdefault("SWEEPS", "6")
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "fg", "exec"), ns)
from lb_gold import GOLD
D, calib, infer, acc = ns["D"], ns["calib"], ns["infer"], ns["acc"]
TE = [x for x in D if x["site"] == "PY"]; L = calib([x for x in D if x["site"] == "KN"])
out = {"signature only": round(acc(TE, infer(TE, L, 1.0, 0, 0, 2)), 3)}
for h in (0, 50, 20, 10):
    _os.environ["HUB"] = str(h); out[f"full, hub limit {h or 'none'}"] = round(acc(TE, infer(TE, L, 1.0, 2.0, 0.5, 2)), 3)
_os.environ["HUB"] = "0"
for c in (0.5, 0.7):   # G34: only words concentrated in one signature genre
    _os.environ["CONC"] = str(c); out[f"full, signature-genre concentration >= {c}"] = round(acc(TE, infer(TE, L, 1.0, 2.0, 0.5, 2)), 3)
_os.environ["CONC"] = "0"
cnt = collections.Counter(w for x in TE for w in x["words"])
out["commonest_words"] = [[w, n, GOLD.get(w, "?")] for w, n in cnt.most_common(15)]
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/fg_hub_lb.json", "w"), indent=1)
