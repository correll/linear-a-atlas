"""Z108 (pre-registered 20:0xZ): ending x slot within each Schoep tablet type (sum of per-type chi-squares)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, random, collections, re
sys.path.insert(0, ROOT + "/analysis/co"); from sentences import tablets
D, rec = tablets(1)
A = json.load(open(ROOT + "/data/annotations.json")); TY = {}
for d, x in A.items():
    m = re.search(r"Schoep 2002 type ([IV]+[ab]?)", json.dumps(x, ensure_ascii=False))
    if m: TY[d] = m.group(1)
KNOWN = {"PA-SE-JA", "SE-TO-I-JA"}
U = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
for t in D:
    ty = TY.get(t["id"]) or TY.get(re.sub(r"(?<=\d)[ab]$", "", t["id"]))
    if not ty: continue
    seen = set()
    for p in t["phrases"]:
        for w in p["heads"]: seen.add((w, 0))
        if p["entry"]: seen.add((p["entry"], 1))
    for w, k in seen:
        if "-" in w and not re.search(r"[\[\]?]", w) and w not in KNOWN: U[ty][w][k] += 1
TYS = [ty for ty, u in U.items() if sum(sum(v) for v in u.values()) >= 30]
def chi(u, m, E):
    T = collections.defaultdict(lambda: [0, 0])
    for w, v in u.items():
        if m[w] in E: T[m[w]][0] += v[0]; T[m[w]][1] += v[1]
    h = sum(v[0] for v in T.values()); n = sum(sum(v) for v in T.values()); x = 0.0
    if not n or not h or h == n: return 0.0
    for v in T.values():
        r = sum(v)
        for k, c in ((0, h), (1, n - h)):
            ex = r * c / n
            if ex: x += (v[k] - ex) ** 2 / ex
    return x
setup = {}
for ty in TYS:
    u = U[ty]; end = {w: w.split("-")[-1] for w in u}; c = collections.Counter(end.values()); E = {e for e, n in c.items() if n >= 3}
    by = collections.defaultdict(list)
    for w in u: by[len(w.split("-"))].append(w)
    setup[ty] = (u, end, E, by)
def total(maps): return sum(chi(setup[ty][0], maps[ty], setup[ty][2]) for ty in TYS)
obs = total({ty: setup[ty][1] for ty in TYS}); rng = random.Random(108); null = []
for _ in range(10000):
    maps = {}
    for ty in TYS:
        u, end, E, by = setup[ty]; m = {}
        for L, ws in by.items():
            es = [end[w] for w in ws]; rng.shuffle(es); m.update(zip(ws, es))
        maps[ty] = m
    null.append(total(maps))
p = (1 + sum(x >= obs for x in null)) / 10001
out = dict(types_used={ty: dict(words=len(U[ty]), uses=sum(sum(v) for v in U[ty].values()), endings=len(setup[ty][2])) for ty in TYS},
           chi2_sum=round(obs, 2), null_mean=round(sum(null) / len(null), 2), null_p99=round(sorted(null)[9900], 2), p=round(p, 4))
json.dump(out, open(ROOT + "/data/z108_slot_within_type.json", "w"), indent=1); print(out)
