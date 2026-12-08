"""Replication of the Haghia Triada vs rest-of-Crete sign-company correlation on the SigLA transcription."""
import json, re
exec(open('/home/claude/linear-a-atlas/analysis/company_regions.py').read().split("HT = words")[0])
OB = json.load(open('/home/claude/linear-a-atlas/data/objects.json'))
def sw(keep):
    W = []
    for o in OB:
        if not keep(o): continue
        for w in (o.get('sigla_reading') or '').split():
            s = [x.upper() for x in w.split('-')]
            if len(s) >= 2 and all(re.match(r'^[A-Z]+[₂₃]?$', x) or x.startswith('*') for x in s): W.append(s)
    return W
compare(sw(lambda o: o['site'] == 'Haghia Triada'), sw(lambda o: o['site'] != 'Haghia Triada'), 'SigLA HT vs rest', mincount=6)
