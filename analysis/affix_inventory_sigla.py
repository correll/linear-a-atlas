"""Replication of affix_inventory.py on the SigLA transcription."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, sys, io, contextlib
sys.path.insert(0, ROOT + "/analysis")
with contextlib.redirect_stdout(io.StringIO()):
    import affix_inventory as A
O = json.load(open(ROOT + "/data/objects.json"))
V = set()
for o in O:
    for w in (o.get("sigla_reading") or "").split():
        s = tuple(x.upper() for x in w.split("-"))
        if len(s) >= 2 and all(re.match(r"^[A-Z]+[₂₃]?$", x) for x in s): V.add(s)
r = A.run(V, "SigLA", 10000)
json.dump(r, open(ROOT + "/data/affix_inventory_sigla.json", "w"), indent=1, ensure_ascii=False)
