"""Z147 T4 scoring (descriptive): readings that change when one document is removed."""
import sys, json, os
S, D, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
def kind(c):
    if c in ("person", "official", "workers", "townsfolk", "offerer"): return "person"
    if c in ("place", "origin:place", "origin:sanctuary"): return "place"
    if c.startswith("food:") or c in ("animal", "cloth/wool", "vessel", "metal", "aromatic"): return "goods"
    if c.startswith("deity:") or c.startswith("offering:") or c == "epithet": return "religious"
    return "transaction"
F = json.load(open(f"{D}/full.json")); base = F["readings"]; docs = json.load(open(f"{S}/docs.json"))["docs"]; rows = []
for d, n in docs:
    R = json.load(open(f"{D}/drop_{d}.json")); r = R["readings"]
    ch = {w: [base[w], r[w]] for w in base if r[w] != base[w]}; kc = {w: v for w, v in ch.items() if kind(v[0]) != kind(v[1])}
    rows.append(dict(doc=d, occurrences=n, status=R["status"], concept_changed=len(ch), kind_changed=len(kc), kind_changes=kc))
    print(d.ljust(12), n, R["status"], len(ch), len(kc), list(kc.items())[:4])
json.dump(dict(full_status=F["status"], words=len(base), results=rows), open(OUT, "w"), indent=1, ensure_ascii=False)
