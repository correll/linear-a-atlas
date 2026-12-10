"""P30 Z11 (pre-registered 12:53Z): unsupervised totals search. For every recurring word (2+ documents) with 3+ numbered
uses that have 2+ earlier entries, count uses whose number equals the sum of a contiguous run of 2+ earlier entries
(co/z9_subset_sums.py). Null per use: the hit rate of all other recurring words' uses in the same stratum of earlier
entries; the word's p is the exact Poisson-binomial tail. Benjamini-Hochberg over words. Known answer: KU-RO on top
(Linear A); to-so at Knossos (Linear B evidence). Writes data/z11_totals_search.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, collections
import numpy as np
sys.path.insert(0, ROOT + "/analysis/co"); import importlib.util
spec = importlib.util.spec_from_file_location("z9", ROOT + "/analysis/co/z9_subset_sums.py")
src = open(ROOT + "/analysis/co/z9_subset_sums.py").read().split("rng = random.Random(9)")[0]
z9 = {}; exec(compile(src, "z9", "exec"), z9)
uses, clean, stratum = z9["uses"], z9["clean"], z9["stratum"]
def pb_tail(ps, k):
    d = np.zeros(len(ps) + 1); d[0] = 1
    for p in ps: d[1:] = d[1:] * (1 - p) + d[:-1] * p; d[0] *= (1 - p)
    return float(d[k:].sum())
def run(U):
    nd = collections.defaultdict(set)
    for u in U: nd[u["word"]].add(u["doc"])
    U = [u for u in U if stratum(u["n_prev"]) is not None]
    by = collections.defaultdict(list)
    for u in U: by[u["word"]].append(u)
    rows = []
    for w, L in by.items():
        if len(L) < 3: continue
        rate = {}
        for s in range(4):
            pool = [u["hit"] for u in U if u["word"] != w and stratum(u["n_prev"]) == s]
            rate[s] = (sum(pool) + .5) / (len(pool) + 1)
        k = sum(u["hit"] for u in L); ps = [rate[stratum(u["n_prev"])] for u in L]
        rows.append(dict(word=w, uses=len(L), hits=k, expected=round(sum(ps), 2), p=pb_tail(ps, k)))
    rows.sort(key=lambda r: r["p"]); m = len(rows)
    q = 1.0
    for i in range(m - 1, -1, -1):
        q = min(q, rows[i]["p"] * m / (i + 1)); rows[i]["q"] = round(q, 4); rows[i]["p"] = round(rows[i]["p"], 5)
    return rows
import aegean
out = {"Linear A": run(uses("lineara", lambda d: True, clean))}
for site in ("Knossos", "Pylos"): out[f"Linear B {site}"] = run(uses("damos", lambda d, s=site: d.meta.site == s, clean))
json.dump(out, open(ROOT + "/data/z11_totals_search.json", "w"), indent=1, ensure_ascii=False)
for k, R in out.items(): print(k, len(R), "words;", [(r["word"], r["hits"], r["uses"], r["expected"], r["q"]) for r in R[:6]])
