"""Direction 1, second step: Linear A words (2+ signs) that occur in Knossos Linear B with one extra sign added at the
end (Greek suffixes and enclitics: -jo, -ja adjectives, -u, -de 'to', -qe 'and', -o ...). Counts per added sign against
Linear A sign values shuffled (2,000 draws); exact matches left out."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import collections, random, json, re
import numpy as np, aegean
rng = random.Random(23)
SY = re.compile(r"^([A-Z]*?)([AEIOU])$")
LA = set()
for d in aegean.load("lineara"):
    for w in d.words:
        s = [x.upper() for x in (w.signs or w.text.split("-"))]
        if len(s) >= 2 and all(SY.match(x) for x in s): LA.add(tuple(s))
KN = set(); PY = set()
for d in aegean.load("damos"):
    for w in d.words:
        (KN if d.id.startswith("KN") else PY if d.id.startswith("PY") else set()).add(w.text.upper())
syll = sorted({x for w in LA for x in w})
def hits(m, V):
    c = collections.Counter(); ex = collections.defaultdict(list)
    for w in sorted(LA):   # audit 14 Dec: a set walked in hash order made the example lists and tie order differ between runs
        t = "-".join(m[x] for x in w)
        if t in V: continue
        for v in sorted(V_by_prefix.get(t, ())):
            add = v[len(t) + 1:]
            if add and "-" not in add: c[add] += 1; ex[add].append(("-".join(w), v))
    return c, ex
res = {}
for site, V in (("Knossos", KN), ("Pylos", PY)):
    V_by_prefix = collections.defaultdict(set)
    for v in V:
        s = v.split("-")
        if len(s) >= 3: V_by_prefix["-".join(s[:-1])].add(v)
    obs, ex = hits({s: s for s in syll}, V); null = collections.defaultdict(list)
    for _ in range(2000):
        p = syll[:]; rng.shuffle(p); c, _ = hits(dict(zip(syll, p)), V)
        for k in set(c) | set(obs): null[k].append(c.get(k, 0))
    rows = []
    for k, n in sorted(obs.items(), key=lambda kv: (-kv[1], kv[0])):
        a = np.array(null[k] + [0] * (2000 - len(null[k])))
        rows.append(dict(added=k, observed=n, expected=round(float(a.mean()), 2), p=round(float(((a >= n).sum() + 1) / 2001), 4), examples=ex[k][:8]))
    tot = sum(obs.values()); texp = sum(np.mean(v) for v in null.values())
    res[site] = dict(total=tot, expected=round(float(texp), 1), rows=rows)
    print(site, tot, round(texp, 1)); [print("  ", r) for r in rows[:8]]
json.dump(res, open(ROOT + "/data/greek_derivation.json", "w"), indent=1, ensure_ascii=False)
