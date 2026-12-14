"""Z288 (data/z288_key.json): order of goods by document, Linear A against Linear B. PYTHONHASHSEED=0."""
import os, re, json, random, collections, itertools, aegean
ROOT = os.environ["ATLAS_ROOT"]; FAMS = ["GRA", "OLE", "NI", "VIN", "CYP"]
def fam(t):
    t = t.upper()
    return "GRA" if t.startswith(("GRA", "HORD")) else "OLE" if t.startswith("OLE") else "NI" if t.split("+")[0] == "NI" else "VIN" if t.startswith("VIN") else "CYP" if t.startswith("CYP") else None
def order(tokens):
    L = []
    for t in tokens:
        if t.kind.value == "logogram":
            f = fam(t.text)
            if f and f not in L: L.append(f)
    return L
base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
tk = collections.defaultdict(list)
for d in aegean.load("lineara"): tk[base(d.id)] += list(d.tokens)
LA = {k: order(v) for k, v in sorted(tk.items())}; LA = {k: v for k, v in LA.items() if len(v) >= 2}
LB = {d.id: order(d.tokens) for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")}; LB = {k: v for k, v in sorted(LB.items()) if len(v) >= 2}
def learn(D, keys):
    c = collections.Counter()
    for k in keys:
        for x, y in itertools.combinations(D[k], 2): c[(x, y)] += 1
    return c
def loo(D, keys):
    tot = learn(D, keys); ok = n = 0
    for k in keys:
        for x, y in itertools.combinations(D[k], 2):
            a, b = tot[(x, y)] - 1, tot[(y, x)]
            if a == b: continue
            ok += a > b; n += 1
    return ok, n
def follow(D, ref):
    ok = n = 0
    for L in D.values():
        for x, y in itertools.combinations(L, 2):
            if ref[(x, y)] == ref[(y, x)]: continue
            ok += ref[(x, y)] > ref[(y, x)]; n += 1
    return ok, n
def shuf(D, rng):
    N = {}
    for k, L in D.items():
        o = FAMS[:]; rng.shuffle(o); N[k] = sorted(L, key=o.index)
    return N
rng = random.Random(288); NP = int(os.environ.get("NPERM", 10000)); kb = list(LB); ka = list(LA); refB = learn(LB, kb)
def stats(obs, null):
    r = obs[0] / obs[1]
    return dict(agree=f"{obs[0]} of {obs[1]}", share=round(r, 3), null_mean=round(sum(null) / len(null), 3), null_95=round(sorted(null)[int(0.95 * len(null))], 3), p=round((sum(x >= r for x in null) + 1) / (len(null) + 1), 4))
nb, na, nx = [], [], []
for _ in range(NP):
    N = shuf(LB, rng); a, b = loo(N, kb); nb.append(a / b if b else 0)
    N = shuf(LA, rng); a, b = loo(N, ka); na.append(a / b if b else 0); a, b = follow(N, refB); nx.append(a / b if b else 0)
res = dict(linear_a_documents=len(LA), linear_b_documents=len(LB), linear_b_by_site=dict(collections.Counter(k[:2] for k in LB)),
           linear_b_within=stats(loo(LB, kb), nb), linear_a_within=stats(loo(LA, ka), na), linear_a_follows_linear_b=stats(follow(LA, refB), nx))
sub = []
for _ in range(1000):
    ks = rng.sample(kb, min(len(LA), len(kb))); a, b = loo(LB, ks); sub.append(a / b if b else 0)
sub.sort(); res["linear_b_within_at_linear_a_size"] = dict(median=round(sub[500], 3), p5=round(sub[50], 3), p95=round(sub[950], 3))
refA = learn(LA, ka); pairs = {}; rev = []
for x, y in itertools.combinations(FAMS, 2):
    row = dict(linear_a=[refA[(x, y)], refA[(y, x)]], linear_b=[refB[(x, y)], refB[(y, x)]])
    for s in ("KN", "PY"):
        c = learn(LB, [k for k in kb if k[:2] == s]); row[s] = [c[(x, y)], c[(y, x)]]
    pairs[f"{x}<{y}"] = row
    def clear(v): return sum(v) >= 5 and max(v) / sum(v) >= 0.8
    if clear(row["linear_a"]) and clear(row["linear_b"]) and (row["linear_a"][0] > row["linear_a"][1]) != (row["linear_b"][0] > row["linear_b"][1]): rev.append(f"{x}/{y}")
res["pairs"] = pairs; res["reversed_clear_pairs"] = rev
res["P1"] = dict(holds=res["linear_b_within"]["share"] >= 0.75 and res["linear_b_within"]["p"] < 0.01)
res["P2"] = dict(holds=res["linear_a_follows_linear_b"]["share"] >= 0.75 and res["linear_a_follows_linear_b"]["p"] < 0.05); res["P3"] = dict(holds=not rev)
_p = os.environ.get("OUT") or ROOT + "/data/z288_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
