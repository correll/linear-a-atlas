"""Genre-matched version: Haghia Triada tablets vs tablets from other sites; votive texts east vs elsewhere."""
import json, random, collections, numpy as np, aegean
exec(open('anchors/stats4.py').read().split('OUT = {"regions": {}}')[0])   # reuse helpers and regions
groups2 = collections.defaultdict(list)
for d in la:
    o = O.get(d.id, {}); g = o.get("group"); r = region(d.meta.site, o.get("region")); ws = doc_words(d)
    if r and ws: groups2[(r == "Haghia Triada", g)].append(ws)
res = {}
res["admin: HT vs other sites"] = test(groups2[(True, "Administrative clay")], groups2[(False, "Administrative clay")])
res["admin+sealing: HT vs other sites"] = test(groups2[(True, "Administrative clay")] + groups2[(True, "Sealing devices")], groups2[(False, "Administrative clay")] + groups2[(False, "Sealing devices")])
res["other sites: admin vs votive"] = test(groups2[(False, "Administrative clay")], groups2[(False, "Religious / votive")])
print(json.dumps(res, indent=0))
json.dump(res, open("anchors/stats4b.json", "w"), indent=1)
