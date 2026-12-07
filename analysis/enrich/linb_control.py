"""Linear B control for the locality tests: same statistic on the DAMOS corpus (one known language, Greek).
Site level: repeated words confined to one site vs shuffled documents. Deposit level: Knossos and Pylos findspots."""
import aegean, collections, random, re, json
random.seed(21)
def clean_words(d):
    out = set()
    for t in d.tokens:
        if t.kind.value != "word": continue
        w = t.text
        if re.search(r"[\[\]?<>{}]", w) or "*" in w and False: continue
        if len(w.split("-")) >= 2: out.add(w)
    return out
def locality(docs, key, n=3000):
    occ = collections.defaultdict(list)
    for d in docs:
        for w in d["w"]: occ[w].append(d[key])
    rep = [w for w, v in occ.items() if len(v) >= 2]
    def share(lab):
        o2 = collections.defaultdict(set)
        for d, l in zip(docs, lab):
            for w in d["w"]: o2[w].add(l)
        return sum(len(o2[w]) == 1 for w in rep) / len(rep)
    labs = [d[key] for d in docs]; obs = share(labs); null = []
    for _ in range(n):
        random.shuffle(labs); null.append(share(labs))
    return {"repeated": len(rep), "observed_pct": round(100 * obs), "random_pct": round(100 * sum(null) / n), "p": round((1 + sum(v >= obs for v in null)) / (n + 1), 4), "excess": round(obs / (sum(null) / n), 2)}
B = [d for d in aegean.load("damos") if d.meta.support == "tablet"]
docsB = [{"site": d.meta.site, "dep": d.meta.findspot, "w": clean_words(d)} for d in B]
docsB = [d for d in docsB if d["w"]]
res = []
r = locality(docsB, "site"); r.update(script="Linear B", level="site", scope="all sites", docs=len(docsB)); res.append(r); print(r)
for site, prefix in [("Knossos", "KN"), ("Pylos", "PY")]:
    sub = [d for d in docsB if d["site"] == site and d["dep"]]
    if site == "Pylos": 
        for d in sub: d["dep2"] = re.sub(r" —.*", "", d["dep"])
    else:
        for d in sub: d["dep2"] = d["dep"]
    c = collections.Counter(d["dep2"] for d in sub); sub = [d for d in sub if c[d["dep2"]] >= 5]
    r = locality(sub, "dep2"); r.update(script="Linear B", level="deposit", scope=site, docs=len(sub), deposits=len(set(d["dep2"] for d in sub))); res.append(r); print(r)
# Linear A, same code
A = [o for o in json.load(open("out/objects.json")) if o["object"] == "Tablet"]
docsA = [{"site": o["site"], "dep": o["findspot"], "w": {w for w in (o["words"] or "").split() if len(w.split("-")) >= 2}} for o in A]
docsA = [d for d in docsA if d["w"]]
r = locality(docsA, "site"); r.update(script="Linear A", level="site", scope="all sites", docs=len(docsA)); res.append(r); print(r)
sub = [d for d in docsA if d["site"] == "Haghia Triada" and d["dep"] in ("Villa Magazine", "Casa Room 7", "Casa del Lebete", "Casa Room 9")]
r = locality(sub, "dep"); r.update(script="Linear A", level="deposit", scope="Haghia Triada", docs=len(sub), deposits=4); res.append(r); print(r)
json.dump(res, open("out/linb_control.json", "w"), indent=0)
