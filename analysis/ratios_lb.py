"""Do Linear B entries keep the same proportions between goods as Linear A? Same entry parsing,
with Linear B measures converted to whole units (dry: T=1/10, V=1/60, Z=1/240; liquid: S=1/3, V=1/18, Z=1/72)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, collections, math, random
import numpy as np
import aegean
rng = random.Random(4)
DRY = {"GRA", "HORD", "NI", "OLIV", "CYP", "FAR"}
LIQ = {"OLE", "VIN", "ME"}
U = {"dry": {"T": 1/10, "V": 1/60, "Z": 1/240}, "liq": {"S": 1/3, "V": 1/18, "Z": 1/72}}
NORM = {"HORD": "GRA", "FAR": "GRA"}
def num(t):
    t = re.sub(r"[^\d]", "", t)
    return float(t) if t else None
entries = []
for d in aegean.load("damos"):
    site = d.id.split()[0]
    if site not in ("KN", "PY", "TH", "MY"): continue
    toks = [t for t in d.tokens if t.kind.value in ("word", "logogram", "numeral")]
    cur, com, unit_kind = None, None, None
    for t in toks:
        k, x = t.kind.value, t.text.strip("[]")
        if k == "word":
            if cur: entries.append((d.id, site, cur))
            cur, com = {}, None
        elif k == "logogram" and cur is not None:
            b = x.split("+")[0]
            if b in DRY or b in LIQ:
                com = NORM.get(b, b); unit_kind = "dry" if b in DRY else "liq"; cur.setdefault(com, 0.0); pend = 1.0
            elif com and b in U[unit_kind]:
                pend = U[unit_kind][b]
            else:
                com = None
        elif k == "numeral" and cur is not None and com:
            v = num(x)
            if v: cur[com] += v * pend
    if cur: entries.append((d.id, site, cur))
entries = [(i, s, {k: v for k, v in e.items() if v > 0}) for i, s, e in entries]
pool = collections.defaultdict(list)
for _, _, e in entries:
    for k, v in e.items(): pool[k].append(v)
res = []
for a, b in [("GRA", "OLE"), ("NI", "VIN"), ("GRA", "NI"), ("OLE", "VIN"), ("GRA", "VIN"), ("GRA", "OLIV"), ("NI", "OLE"), ("CYP", "NI")]:
    L = [(i, s, e[a], e[b]) for i, s, e in entries if a in e and b in e]
    if len(L) < 4:
        res.append(dict(pair=f"{a}:{b}", entries=len(L))); continue
    lr = np.array([math.log(x / y) for _, _, x, y in L]); sd = float(lr.std())
    null = [float(np.std([math.log(rng.choice(pool[a]) / rng.choice(pool[b])) for _ in L])) for _ in range(10000)]
    res.append(dict(pair=f"{a}:{b}", entries=len(L), sites=dict(collections.Counter(s for _, s, _, _ in L)),
                    ratio_median=round(float(np.exp(np.median(lr))), 2), sd=round(sd, 2), null_sd=round(float(np.mean(null)), 2),
                    p=round(float((np.sum(np.array(null) <= sd) + 1) / 10001), 4), examples=[(i, round(x, 2), round(y, 2)) for i, _, x, y in L[:5]]))
for r in res: print(r)
json.dump(res, open(ROOT + "/data/ration_ratios_lb.json", "w"), indent=1)
