"""Z106 (pre-registered 19:5xZ): Z102 within Haghia Triada, split by scribe (20 random halves of the named scribes)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, random, collections, re, aegean, statistics
sys.path.insert(0, ROOT + "/analysis/co"); from sentences import tablets
D, rec = tablets(1)
SC = {d.id: (d.meta.scribe or "").strip() for d in aegean.load("lineara")}
KNOWN = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "PA-I-TO", "SU-KI-RI-TA", "TU-RU-SA", "A-DI-KI-TE", "A-DI-KI-TE-TE", "I-DA", "KU-PA-RI", "RI-RU-MA", "PA-SE-JA", "SE-TO-I-JA"}
KNOWN |= set(json.load(open(ROOT + "/data/w15_crib_defaults.json"))["contexts"])
HT = [t for t in D if t["id"].startswith("HT") and SC.get(t["id"]) and "?" not in SC.get(t["id"], "?")]
scribes = sorted({SC[t["id"]] for t in HT})
def uses(ts):
    U = collections.defaultdict(lambda: [0, 0])
    for t in ts:
        seen = set()
        for p in t["phrases"]:
            for w in p["heads"]: seen.add((w, 0))
            if p["entry"]: seen.add((p["entry"], 1))
        for w, k in seen:
            if "-" in w and not re.search(r"[\[\]?]", w) and w not in KNOWN: U[w][k] += 1
    return U
rng = random.Random(106); res = []
for _ in range(20):
    A = set(rng.sample(scribes, len(scribes) // 2))
    H = uses([t for t in HT if SC[t["id"]] in A]); N = uses([t for t in HT if SC[t["id"]] not in A])
    E = collections.defaultdict(lambda: [0, 0])
    for w, v in H.items(): E[w.split("-")[-1]][0] += v[0]; E[w.split("-")[-1]][1] += v[1]
    allh = sum(v[0] for v in E.values()) / max(1, sum(sum(v) for v in E.values()))
    share = {e: (v[0] + allh) / (sum(v) + 1) for e, v in E.items()}
    def stat(m):
        hs = [share.get(m[w], allh) for w, v in N.items() for _ in range(v[0])]; es = [share.get(m[w], allh) for w, v in N.items() for _ in range(v[1])]
        return (sum(hs) / len(hs) - sum(es) / len(es)) if hs and es else 0.0
    end = {w: w.split("-")[-1] for w in N}; obs = stat(end); by = collections.defaultdict(list)
    for w in N: by[len(w.split("-"))].append(w)
    null = []
    for _ in range(2000):
        m = {}
        for L, ws in by.items():
            es = [end[w] for w in ws]; rng.shuffle(es); m.update(zip(ws, es))
        null.append(stat(m))
    res.append(dict(train_scribes=len(A), test_words=len(N), diff=round(obs, 4), p=round((1 + sum(x >= obs for x in null)) / 2001, 4)))
out = dict(ht_tablets_with_scribe=len(HT), scribes=len(scribes), splits=res, median_p=statistics.median(r["p"] for r in res))
json.dump(out, open(ROOT + "/data/z106_endings_scribes.json", "w"), indent=1); print(out["ht_tablets_with_scribe"], out["scribes"], out["median_p"], [r["p"] for r in res])
