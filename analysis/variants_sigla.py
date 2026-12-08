"""Replication of the last-sign variant site test (variants.py) on the SigLA transcription."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re
src = open(ROOT + '/analysis/variants.py').read()
exec(src.split("la = [d for d")[0])
O = json.load(open(ROOT + '/data/objects.json'))
S = collections.defaultdict(set)
for o in O:
    for w in (o.get('sigla_reading') or '').split():
        s = tuple(x.upper() for x in w.split('-'))
        if len(s) >= 3 and all(re.match(r'^[A-Z]+[₂₃]?$|^\*', x) for x in s): S[s].add(o['site'])
run(S, 'SigLA', 'final')
