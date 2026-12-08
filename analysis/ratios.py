"""Do goods given to the same entry stand in fixed proportions (ration scales)?
For each pair of commodities recorded together within one entry (word + goods + numbers), compare the
spread of log-ratios with the spread when each commodity's quantities are shuffled across entries."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, random, collections, math
import numpy as np
import aegean
rng = random.Random(12)
FR = {"¹⁄₂": .5, "¹⁄₄": .25, "¹⁄₈": .125, "³⁄₄": .75, "¹⁄₃": 1/3, "²⁄₃": 2/3, "¹⁄₅": .2, "¹⁄₆": 1/6, "¹⁄₁₆": 1/16, "³⁄₈": .375}
def val(t):
    if re.fullmatch(r"\d+", t): return float(t)
    return FR.get(t)
def base(l): return l.split("+")[0].split("[")[0]
entries = []
for d in aegean.load("lineara"):
    toks = [t for t in d.tokens if t.kind.value != "separator"]
    cur, last = None, None
    for t in toks:
        k = t.kind.value
        if k == "word":
            if cur: entries.append((d.id, cur))
            cur, last = {}, None
        elif k == "logogram" and cur is not None:
            last = base(t.text); cur.setdefault(last, 0.0)
        elif k == "numeral" and cur is not None and last:
            v = val(t.text)
            if v: cur[last] += v
    if cur: entries.append((d.id, cur))
entries = [(i, {k: v for k, v in e.items() if v > 0}) for i, e in entries]
multi = [(i, e) for i, e in entries if len(e) >= 2]
pairs = collections.defaultdict(list)
for i, e in multi:
    ks = sorted(e)
    for a in range(len(ks)):
        for b in range(a + 1, len(ks)):
            pairs[(ks[a], ks[b])].append((i, e[ks[a]], e[ks[b]]))
# quantities by commodity across all entries (for the null)
pool = collections.defaultdict(list)
for i, e in entries:
    for k, v in e.items(): pool[k].append(v)
res = []
for (a, b), L in pairs.items():
    if len(L) < 5: continue
    lr = np.array([math.log(x / y) for _, x, y in L]); sd = float(lr.std())
    null = []
    for _ in range(10000):
        xs = rng.sample(pool[a], len(L)) if len(pool[a]) >= len(L) else [rng.choice(pool[a]) for _ in L]
        ys = rng.sample(pool[b], len(L)) if len(pool[b]) >= len(L) else [rng.choice(pool[b]) for _ in L]
        null.append(float(np.std([math.log(x / y) for x, y in zip(xs, ys)])))
    null = np.array(null)
    res.append(dict(pair=f"{a}:{b}", entries=len(L), ratio_median=round(float(np.exp(np.median(lr))), 2), sd_log_ratio=round(sd, 3),
                    null_sd=round(float(null.mean()), 3), p=round(float(((null <= sd).sum() + 1) / (len(null) + 1)), 4),
                    examples=[(i, x, y) for i, x, y in L[:6]]))
res.sort(key=lambda r: r["p"])
for r in res: print(r["pair"], r["entries"], r["ratio_median"], r["sd_log_ratio"], r["null_sd"], r["p"], r["examples"][:3])
json.dump(dict(entries=len(entries), multi_commodity_entries=len(multi), pairs=res), open(ROOT + "/data/ration_ratios.json", "w"), indent=1)
