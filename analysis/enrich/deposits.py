"""Within Haghia Triada: do words, commodity signs and scribes stay inside one deposit (Villa magazine, Casa rooms, Casa del Lebete)? Shuffle tablets across deposits as the control."""
import json, collections, random, re
random.seed(13)
O = [o for o in json.load(open("out/objects.json")) if o["site"] == "Haghia Triada" and o["object"] == "Tablet" and o["findspot"] in ("Villa Magazine", "Casa Room 7", "Casa del Lebete", "Casa Room 9")]
base = lambda i: re.sub(r"[ab]$", "", i)
T = {}
for o in O:
    b = base(o["id"]); t = T.setdefault(b, {"dep": o["findspot"], "w": set(), "l": set(), "s": o["scribe"]})
    t["w"] |= {w for w in (o["words"] or "").split() if len(w.split("-")) >= 2}
    t["l"] |= set((o["logograms"] or "").split())
tabs = list(T.values()); print(len(tabs), collections.Counter(t["dep"] for t in tabs))
def single_site_share(tabs, key):
    occ = collections.defaultdict(list)
    for t in tabs:
        for w in t[key]: occ[w].append(t["dep"])
    rep = [v for v in occ.values() if len(v) >= 2]
    return sum(len(set(v)) == 1 for v in rep) / len(rep), len(rep)
res = []
for key, label in [("w", "words (2+ signs)"), ("l", "commodity & other logograms")]:
    obs, n = single_site_share(tabs, key); deps = [t["dep"] for t in tabs]; null = []
    for _ in range(5000):
        random.shuffle(deps); null.append(single_site_share([dict(t, dep=d) for t, d in zip(tabs, deps)], key)[0])
    p = (1 + sum(v >= obs for v in null)) / 5001
    r = {"feature": label, "repeated": n, "in_one_deposit_pct": round(100 * obs), "if_random_pct": round(100 * sum(null) / len(null)), "p": round(p, 4)}; res.append(r); print(r)
# logogram profile per deposit
prof = collections.defaultdict(collections.Counter)
for t in tabs:
    for l in t["l"]: prof[t["dep"]][l] += 1
for d, c in prof.items(): print(d, sum(1 for t in tabs if t["dep"] == d), c.most_common(10))
# words found in 2+ deposits
occ = collections.defaultdict(set)
for t in tabs:
    for w in t["w"]: occ[w].add(t["dep"])
print("cross-deposit words:", sorted(w for w, s in occ.items() if len(s) > 1))
json.dump(res, open("out/deposit_tests.json", "w"))
