"""Z105 (pre-registered 19:5xZ): HT-estimated ending heading shares predict slot on non-HT tablets?"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, random, collections, re
sys.path.insert(0, ROOT + "/analysis/co"); from sentences import tablets
D, rec = tablets(1)
KNOWN = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "PA-I-TO", "SU-KI-RI-TA", "TU-RU-SA", "A-DI-KI-TE", "A-DI-KI-TE-TE", "I-DA", "KU-PA-RI", "RI-RU-MA", "PA-SE-JA", "SE-TO-I-JA"}
KNOWN |= set(json.load(open(ROOT + "/data/w15_crib_defaults.json"))["contexts"])
def uses(ht):
    U = collections.defaultdict(lambda: [0, 0])
    for t in D:
        if t["id"].startswith("HT") != ht: continue
        seen = set()
        for p in t["phrases"]:
            for w in p["heads"]: seen.add((w, 0))
            if p["entry"]: seen.add((p["entry"], 1))
        for w, k in seen:
            if "-" in w and not re.search(r"[\[\]?]", w) and w not in KNOWN: U[w][k] += 1
    return U
H, N = uses(True), uses(False)
E = collections.defaultdict(lambda: [0, 0])
for w, v in H.items(): E[w.split("-")[-1]][0] += v[0]; E[w.split("-")[-1]][1] += v[1]
allh = sum(v[0] for v in E.values()) / sum(sum(v) for v in E.values())
share = {e: (v[0] + allh) / (sum(v) + 1) for e, v in E.items()}   # light smoothing toward the overall share
def stat(endmap):
    hs = [share.get(endmap[w], allh) for w, v in N.items() for _ in range(v[0])]; es = [share.get(endmap[w], allh) for w, v in N.items() for _ in range(v[1])]
    return sum(hs) / len(hs) - sum(es) / len(es)
end = {w: w.split("-")[-1] for w in N}; obs = stat(end)
by = collections.defaultdict(list)
for w in N: by[len(w.split("-"))].append(w)
rng = random.Random(105); null = []
for _ in range(10000):
    m = {}
    for L, ws in by.items():
        es = [end[w] for w in ws]; rng.shuffle(es); m.update(zip(ws, es))
    null.append(stat(m))
p = (1 + sum(x >= obs for x in null)) / 10001
out = dict(ht_words=len(H), nonht_words=len(N), nonht_heading_uses=sum(v[0] for v in N.values()), nonht_entry_uses=sum(v[1] for v in N.values()),
           diff=round(obs, 4), null_mean=round(sum(null) / len(null), 4), null_p95=round(sorted(null)[9500], 4), p_one_sided=round(p, 4))
json.dump(out, open(ROOT + "/data/z105_endings_heldout.json", "w"), indent=1); print(out)
