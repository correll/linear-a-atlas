"""P2: can site archaeology serve as a prior for what a site's tablets record? For every site with 3+ documents that
record goods, set the share of those documents naming each good beside whether excavation found production of that
good there (data/site_context.json 'production' tags, mapped: oil, wine, grain, textile -> cloth/wool, copper/metal ->
talent/metal, livestock). Statistic: mean share of a good at sites WITH its production evidence minus at sites WITHOUT,
averaged over goods. Null: production-tag sets permuted among the sites (all permutations when feasible, else 10,000).
Writes data/site_goods_test.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import json, itertools, random, statistics
L = json.load(open(ROOT + "/data/site_life.json"))
MAP = {"oil": ["oil"], "wine": ["wine"], "grain": ["grain"], "cloth/wool": ["textile"], "talent / metal": ["copper", "metal"], "livestock": ["livestock"]}
GOODS = {"oil": ["oil", "olives"], "wine": ["wine"], "grain": ["grain"], "cloth/wool": ["cloth", "wool"], "talent / metal": ["talent / metal"], "livestock": ["livestock"]}
S = [s for s, x in L.items() if x["documents_with_goods"] >= 3]
share = {s: {g: sum(L[s]["goods"].get(k, 0) for k in ks) / L[s]["documents_with_goods"] for g, ks in GOODS.items()} for s in S}
tags = [set(L[s]["production_evidence"]) for s in S]
def stat(T):
    diffs = []
    for g, ts in MAP.items():
        w = [share[s][g] for s, t in zip(S, T) if t & set(ts)]; wo = [share[s][g] for s, t in zip(S, T) if not t & set(ts)]
        if w and wo: diffs.append(statistics.mean(w) - statistics.mean(wo))
    return statistics.mean(diffs) if diffs else 0.0
obs = stat(tags)
perms = list(itertools.permutations(tags)) if len(S) <= 8 else [random.Random(i).sample(tags, len(tags)) for i in range(10000)]
null = [stat(list(p)) for p in perms]
p = sum(v >= obs - 1e-12 for v in null) / len(null)
per = {}
for g, ts in MAP.items():
    w = {s: round(share[s][g], 2) for s, t in zip(S, tags) if t & set(ts)}; wo = {s: round(share[s][g], 2) for s, t in zip(S, tags) if not t & set(ts)}
    per[g] = dict(with_evidence=w, without=wo)
out = dict(sites=S, statistic=round(obs, 3), null_mean=round(statistics.mean(null), 3), p=round(p, 3), permutations=len(null), per_good=per,
           verdict="archaeology does not predict which goods a site's tablets record at this resolution" if p > .05 else "archaeology predicts recorded goods",
           caveat="7 sites, presence/absence tags; Haghia Triada and Khania hold 176 of 211 goods documents")
json.dump(out, open(ROOT + "/data/site_goods_test.json", "w"), indent=1)
print(json.dumps(out, indent=1))
