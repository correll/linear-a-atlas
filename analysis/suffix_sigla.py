"""Replication of the suffix-pair test (suffix_lb.py) on the SigLA transcription."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re
src = open(ROOT + '/analysis/suffix_lb.py').read()
exec(src.split("def vocab")[0]); exec("def pairs" + src.split("def pairs")[1].split("VA = vocab")[0])
O = json.load(open(ROOT + '/data/objects.json'))
V = set()
for o in O:
    for w in (o.get('sigla_reading') or '').split():
        s = tuple(x.upper() for x in w.split('-'))
        if len(s) >= 2 and all(re.match(r'^[A-Z]+[₂₃]?$', x) for x in s): V.add(s)
r = run(V, 'SigLA', 10000)
print([(x['added_sign'], x['pairs'], x['expected'], x['p']) for x in sorted(r['top'], key=lambda x: x['p'])[:8]])
