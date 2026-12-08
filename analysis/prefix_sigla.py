"""Replication of the prefix-pair test (prefix_lb.py) on the SigLA transcription."""
import json, re
src = open('/home/claude/linear-a-atlas/analysis/prefix_lb.py').read()
exec(src.split("def vocab")[0]); exec("def pairs" + src.split("def pairs")[1].split("if __name__")[0])
O = json.load(open('/home/claude/linear-a-atlas/data/objects.json'))
V = set()
for o in O:
    for w in (o.get('sigla_reading') or '').split():
        s = tuple(x.upper() for x in w.split('-'))
        if len(s) >= 2 and all(re.match(r'^[A-Z]+[₂₃]?$', x) for x in s): V.add(s)
r = run(V, 'SigLA', 10000)
print([x for x in r['top'] if x['prefix'] in ('A', 'I')])
