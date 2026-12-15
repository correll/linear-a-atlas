"""Z345 (key data/z345_key.json): seal and writer at Thebes with all nodules, against Haghia Triada at the same seal profile.
Writes data/z345_result.json. 'dry' prints sizes only."""
import os, sys, json, collections
ROOT = os.environ["ATLAS_ROOT"]; src = open(ROOT + "/analysis/net/seal_control.py").read(); exec(src[:src.index("res = dict(")])
N = 10000; rng = random.Random("Z345"); pairs = lambda X: kap([x["seal"] for x in X], [x["scribe"] for x in X])
low = [dict(x, scribe=x["scribe"] or f"own {i}") for i, x in enumerate(TH)]; grouped = [x for x in TH if x["scribe"]]; H = [x for x in HT if x["scribe"]]
P = sorted(collections.Counter(x["seal"] for x in TH).values(), reverse=True); by = collections.defaultdict(list); [by[x["seal"]].append(x) for x in H]
if "dry" in sys.argv: print("Thebes", len(TH), "grouped", len(grouped), "seals", len(P), P, "| Haghia Triada with seal", len(HT), "with hand", len(H), "seals", len(by)); sys.exit()
v = []
while len(v) < N:
    used, X = set(), []
    for k in P:
        c = sorted(s for s, y in by.items() if len(y) >= k and s not in used)
        if not c: X = None; break
        s = rng.choice(c); used.add(s); X += rng.sample(by[s], k)
    if X: v.append(pairs(X))
v = np.array(v); lo, up, ht = float(pairs(low)), float(pairs(grouped)), float(pairs(H)); r = lambda x: round(float(x), 3)
multi = [s for s, n in collections.Counter(x["seal"] for x in TH).items() if n >= 2]
out = dict(test="Z345", thebes=dict(nodules=len(TH), seals=len(P), seals_with_several_nodules=len(multi), grouped=len(grouped), lower_limit=r(lo), upper_limit=r(up), profile=P), haghia_triada=dict(nodules=len(H), without_hand=len(HT) - len(H), seals=len(by), agreement=r(ht)),
           haghia_triada_at_thebes_profile=dict(samples=N, undefined=int(np.isnan(v).sum()), mean=r(np.nanmean(v)), p5=r(np.nanpercentile(v, 5)), p95=r(np.nanpercentile(v, 95)), at_or_above_lower_limit=r(np.mean(v >= lo))), verdict="CONTRAST SHOWN" if lo > np.nanpercentile(v, 95) else "NOT SHOWN")
json.dump(out, open(ROOT + "/data/z345_result.json", "w"), indent=1); print(json.dumps(out, indent=0))
