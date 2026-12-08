"""Within one tablet, are two goods given in the same proportion to every recipient?
For each tablet where 3+ entries carry the same pair of commodities: spread of log-ratios, against
(a) the same quantities re-paired at random within the tablet, (b) quantities drawn from the whole corpus."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, math, random, collections, sys
import numpy as np
sys.argv = ["x"]; exec(open("/home/claude/work/anchors/ratios.py").read().split("pairs = collections")[0])
rng = random.Random(5)
bytab = collections.defaultdict(lambda: collections.defaultdict(list))
for i, e in multi:
    ks = sorted(e)
    for a in range(len(ks)):
        for b in range(a + 1, len(ks)):
            bytab[i][(ks[a], ks[b])].append((e[ks[a]], e[ks[b]]))
pool = collections.defaultdict(list)
for i, e in entries:
    for k, v in e.items(): pool[k].append(v)
out = []
for t, P in bytab.items():
    for (a, b), L in P.items():
        if len(L) < 3: continue
        xs = [x for x, _ in L]; ys = [y for _, y in L]
        sd = float(np.std([math.log(x / y) for x, y in L]))
        n1 = []; n2 = []
        for _ in range(10000):
            y2 = ys[:]; rng.shuffle(y2); n1.append(np.std([math.log(x / y) for x, y in zip(xs, y2)]))
            n2.append(np.std([math.log(rng.choice(pool[a]) / rng.choice(pool[b])) for _ in L]))
        n1 = np.array(n1); n2 = np.array(n2)
        out.append(dict(tablet=t, pair=f"{a}:{b}", entries=[[x, y] for x, y in L], ratio=round(float(np.exp(np.mean([math.log(x / y) for x, y in L]))), 2),
                        sd=round(sd, 3), p_repair=round(float(((n1 <= sd + 1e-9).sum() + 1) / 10001), 4), p_corpus=round(float(((n2 <= sd + 1e-9).sum() + 1) / 10001), 4)))
out.sort(key=lambda r: r["p_corpus"])
for r in out: print(r["tablet"], r["pair"], len(r["entries"]), r["ratio"], r["sd"], r["p_repair"], r["p_corpus"], r["entries"])
from scipy.stats import combine_pvalues
print("Fisher combined, corpus null:", combine_pvalues([r["p_corpus"] for r in out]).pvalue, "repair null:", combine_pvalues([r["p_repair"] for r in out]).pvalue, len(out))
json.dump(out, open(ROOT + "/data/ration_tablets.json", "w"), indent=1)
