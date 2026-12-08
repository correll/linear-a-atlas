"""Linear A words that recur in Linear B (DAMOS), read with Linear B values; null = shuffled sign values.
For each match: where and how the word is used in Linear B (series, site), as a guide to what it is in Linear A."""
import aegean, json, collections, random, re
random.seed(5)
B = list(aegean.load("damos"))
def bwords(d):
    for t in d.tokens:
        if t.kind.value == "word" and not re.search(r"[\[\]?<>{}]", t.text): yield t.text.lower()
bocc = collections.defaultdict(list)
for d in B:
    ser = re.match(r"([A-Z]{2,3}) ([A-Z][a-z]?)", d.id)
    for w in set(bwords(d)): bocc[w].append((d.meta.site, ser.group(2) if ser else "?", d.id))
O = json.load(open("out/objects.json"))
SUB = str.maketrans("₂₃", "23")
def norm_a(w): return w.translate(SUB).lower()
awords = collections.Counter()
where = collections.defaultdict(set)
for o in O:
    for w in set((o["words"] or "").split()):
        if len(w.split("-")) >= 3 and "*" not in w and "+" not in w:
            awords[norm_a(w)] += 1; where[norm_a(w)].add(o["id"])
bset = set(bocc)
obs = sorted(w for w in awords if w in bset)
print("Linear A words (3+ signs):", len(awords), "found in Linear B:", len(obs))
signs = sorted({s for w in awords for s in w.split("-")})
def count(mapping):
    return sum(1 for w in awords if "-".join(mapping[s] for s in w.split("-")) in bset)
null = []
for _ in range(10000):
    sh = signs[:]; random.shuffle(sh); null.append(count(dict(zip(signs, sh))))
print("null mean", sum(null) / len(null), "max", max(null))
rows = []
for w in obs:
    occ = bocc[w]; sites = collections.Counter(s for s, _, _ in occ); ser = collections.Counter(f"{s[:2].upper() if s else '?'} {x}" for s, x, _ in occ)
    rows.append({"word": w.upper(), "linear_a": ", ".join(sorted(where[w])[:6]), "linear_a_n": len(where[w]), "linear_b_n": len(occ), "linear_b_sites": ", ".join(f"{k} {v}" for k, v in sites.most_common()), "linear_b_series": ", ".join(f"{k} {v}" for k, v in ser.most_common(5))})
for r in rows: print(r)
json.dump({"rows": rows, "a_words": len(awords), "matches": len(obs), "null_mean": round(sum(null) / len(null), 2), "null_max": max(null), "p": (1 + sum(v >= len(obs) for v in null)) / 10001}, open("enrich/ab_names.json", "w"), ensure_ascii=False, indent=0)
