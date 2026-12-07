"""Append Linear A documents known only from the literature to data/objects.json, flagged as provisional.
Run after build_site_data.py. Readings are as cited in the source; check against the edition."""
import json
O = json.load(open("data/objects.json"))
ids = {o["id"] for o in O}
add = json.load(open("analysis/literature_objects.json"))
n = 0
for a in add:
    if a["id"] in ids:
        continue
    a = dict(a); a["provisional"] = True
    a["n_signs"] = sum(len(w.split("-")) for w in a["words"].split())
    O.append(a); n += 1
json.dump(O, open("data/objects.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("added", n, "objects;", len(O), "total")
