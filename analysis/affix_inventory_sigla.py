"""Replication of affix_inventory.py on the SigLA transcription."""
import json, re, sys, io, contextlib
sys.path.insert(0, "/home/claude/linear-a-atlas/analysis")
with contextlib.redirect_stdout(io.StringIO()):
    import affix_inventory as A
O = json.load(open("/home/claude/linear-a-atlas/data/objects.json"))
V = set()
for o in O:
    for w in (o.get("sigla_reading") or "").split():
        s = tuple(x.upper() for x in w.split("-"))
        if len(s) >= 2 and all(re.match(r"^[A-Z]+[₂₃]?$", x) for x in s): V.add(s)
r = A.run(V, "SigLA", 10000)
json.dump(r, open("/home/claude/linear-a-atlas/data/affix_inventory_sigla.json", "w"), indent=1, ensure_ascii=False)
