"""Z107 (pre-registered 19:5xZ): final sign x Schoep tablet type, same length-matched permutation as Z102."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, collections, re, aegean
A = json.load(open(ROOT + "/data/annotations.json")); TY = {}
for d, x in A.items():
    m = re.search(r"Schoep 2002 type ([IV]+[ab]?)", json.dumps(x, ensure_ascii=False))
    if m: TY[d] = m.group(1)
KNOWN = {"PA-SE-JA", "SE-TO-I-JA"}
use = collections.defaultdict(collections.Counter)
for d in aegean.load("lineara"):
    if d.id not in TY: continue
    for w in {t.text for t in d.tokens if t.kind.value == "word"}:
        if "-" in w and not re.search(r"[\[\]?]", w) and w not in KNOWN: use[w][TY[d.id]] += 1
W = list(use); end = {w: w.split("-")[-1] for w in W}; types = sorted({t for c in use.values() for t in c})
cnt = collections.Counter(end.values()); E = {e for e, n in cnt.items() if n >= 10}
def chi(m):
    T = collections.defaultdict(collections.Counter)
    for w in W:
        if m[w] in E: T[m[w]].update(use[w])
    col = collections.Counter(); [col.update(v) for v in T.values()]; n = sum(col.values()); x = 0.0
    for v in T.values():
        r = sum(v.values())
        for t in types:
            ex = r * col[t] / n
            if ex: x += (v[t] - ex) ** 2 / ex
    return x
obs = chi(end); by = collections.defaultdict(list)
for w in W: by[len(w.split("-"))].append(w)
rng = random.Random(107); null = []
for _ in range(10000):
    m = {}
    for L, ws in by.items():
        es = [end[w] for w in ws]; rng.shuffle(es); m.update(zip(ws, es))
    null.append(chi(m))
mu = sum(null) / len(null); p = (1 + sum(x >= obs for x in null)) / 10001
out = dict(typed_documents=len(TY), types=types, words=len(W), endings=sorted(E), chi2=round(obs, 2), null_mean=round(mu, 2), ratio=round(obs / mu, 2),
           z102_ratio=round(84.21 / 44.74, 2), p=round(p, 4))
json.dump(out, open(ROOT + "/data/z107_endings_type.json", "w"), indent=1); print(out)
