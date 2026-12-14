"""Z293 (data/z293_key.json): Linear A tablet pairs sharing 3+ words against a degree-preserving null. PYTHONHASHSEED=0."""
import os, re, json, random, collections, itertools, aegean
from scipy.stats import fisher_exact
ROOT = os.environ["ATLAS_ROOT"]; base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0]); SKIP = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}
W = collections.defaultdict(set); site = {}
for d in aegean.load("lineara"):
    site[base(d.id)] = d.meta.site
    for t in d.tokens:
        if t.kind.value == "word" and len(t.text.split("-")) >= 2 and t.text not in SKIP and not re.search(r"[\[\]?]", t.text): W[base(d.id)].add(t.text)
obj = {}
for o in json.load(open(ROOT + "/data/objects.json")):
    b = base(o["id"]); obj.setdefault(b, {}); 
    for f in ("scribe", "findspot"):
        if o.get(f): obj[b][f] = o[f]
tabs = sorted(k for k in W if len(W[k]) >= 2)
def counts(S):
    c = collections.Counter(); inv = collections.defaultdict(list)
    for t in tabs:
        for w in S[t]: inv[w].append(t)
    sh = collections.Counter()
    for w, ts in inv.items():
        for a, b in itertools.combinations(sorted(ts), 2): sh[(a, b)] += 1
    for v in sh.values():
        for k in (2, 3, 4):
            if v >= k: c[k] += 1
    return c, sh
obs, sh = counts(W); rng = random.Random(293); S = {t: set(W[t]) for t in tabs}; bysite = collections.defaultdict(list)
for t in tabs:
    for w in sorted(S[t]): bysite[site[t]].append((t, w))   # sorted: python -I ignores PYTHONHASHSEED, set order must not matter
E = {s: v for s, v in bysite.items() if len(v) >= 4}; null = {2: [], 3: [], 4: []}; NP = int(os.environ.get("NPERM", 2000))
def sweep(k):
    for s, edges in E.items():
        for _ in range(k * len(edges)):
            i, j = rng.randrange(len(edges)), rng.randrange(len(edges)); (t1, w1), (t2, w2) = edges[i], edges[j]
            if t1 == t2 or w1 == w2 or w2 in S[t1] or w1 in S[t2]: continue
            S[t1].remove(w1); S[t1].add(w2); S[t2].remove(w2); S[t2].add(w1); edges[i] = (t1, w2); edges[j] = (t2, w1)
sweep(30)
for _ in range(NP):
    sweep(10); c, _x = counts(S)
    for k in null: null[k].append(c[k])
res = dict(tablets=len(tabs), by_site=dict(collections.Counter(site[t] for t in tabs).most_common(6)))
for k in (2, 3, 4): res[f"pairs_sharing_{k}plus"] = dict(observed=obs[k], null_mean=round(sum(null[k]) / NP, 2), null_95=sorted(null[k])[int(0.95 * NP)], p=round((sum(x >= obs[k] for x in null[k]) + 1) / (NP + 1), 4))
par = sorted([p for p, v in sh.items() if v >= 3], key=lambda p: -sh[p])
res["parallels"] = [dict(tablets=list(p), shared=sorted(W[p[0]] & W[p[1]]), sizes=[len(W[p[0]]), len(W[p[1]])], hands=[obj.get(x, {}).get("scribe") for x in p], findspots=[obj.get(x, {}).get("findspot") for x in p], sites=[site[x] for x in p]) for p in par]
hk = [t for t in tabs if obj.get(t, {}).get("scribe")]; same = lambda a, b: obj[a]["scribe"] == obj[b]["scribe"]
pk = [p for p in par if p[0] in hk and p[1] in hk]; allp = [(a, b) for a, b in itertools.combinations(hk, 2) if site[a] == site[b]]
a = sum(same(*p) for p in pk); b = len(pk) - a; c = sum(same(*p) for p in allp) - a; d = len(allp) - len(pk) - c
res["same_hand"] = dict(parallels_same_hand=f"{a} of {len(pk)}", other_same_site_pairs=f"{c} of {c + d}", p=round(float(fisher_exact([[a, b], [c, d]], alternative="greater").pvalue), 4) if len(pk) >= 5 else None)
res["P1"] = dict(holds=res["pairs_sharing_3plus"]["p"] < 0.01); res["P2"] = dict(holds=obs[3] >= 5); res["P3"] = dict(holds=(res["same_hand"]["p"] < 0.05) if res["same_hand"]["p"] is not None else None)
_p = os.environ.get("OUT") or ROOT + "/data/z293_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
