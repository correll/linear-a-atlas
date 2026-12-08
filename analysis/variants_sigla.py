"""Replication of the last-sign variant site test (variants.py) on the SigLA transcription."""
import json, collections, re
src = open('/home/claude/linear-a-atlas/analysis/variants.py').read()
exec(src.split("la = [d for d")[0])
O = json.load(open('/home/claude/linear-a-atlas/data/objects.json'))
S = collections.defaultdict(set)
for o in O:
    for w in (o.get('sigla_reading') or '').split():
        s = tuple(x.upper() for x in w.split('-'))
        if len(s) >= 3 and all(re.match(r'^[A-Z]+[₂₃]?$|^\*', x) for x in s): S[s].add(o['site'])
run(S, 'SigLA', 'final')
