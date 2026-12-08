"""Replication of the suffix-pair test (suffix_lb.py) on the SigLA transcription."""
import json, re
src = open('/home/claude/linear-a-atlas/analysis/suffix_lb.py').read()
exec(src.split("def vocab")[0]); exec("def pairs" + src.split("def pairs")[1].split("VA = vocab")[0])
O = json.load(open('/home/claude/linear-a-atlas/data/objects.json'))
V = set()
for o in O:
    for w in (o.get('sigla_reading') or '').split():
        s = tuple(x.upper() for x in w.split('-'))
        if len(s) >= 2 and all(re.match(r'^[A-Z]+[₂₃]?$', x) for x in s): V.add(s)
r = run(V, 'SigLA', 10000)
print([(x['added_sign'], x['pairs'], x['expected'], x['p']) for x in sorted(r['top'], key=lambda x: x['p'])[:8]])
