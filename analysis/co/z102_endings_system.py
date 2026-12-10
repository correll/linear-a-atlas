"""Z102 (pre-registered 19:4xZ): final sign x slot (heading/entry) as one system. Chi-square over the endings carried by
10+ word types, on tablet uses (once per tablet and slot); null: final signs permuted among words of the same length."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, random, collections, re
sys.path.insert(0, ROOT + "/analysis/co"); from sentences import tablets
D, rec = tablets(1); KNOWN = {"PA-SE-JA", "SE-TO-I-JA"}
if _os.environ.get("NOKNOWN"):   # robustness: drop every strict known (totals, places, crib persons)
    KNOWN |= {"KU-RO", "KI-RO", "PO-TO-KU-RO", "PA-I-TO", "SU-KI-RI-TA", "TU-RU-SA", "A-DI-KI-TE", "A-DI-KI-TE-TE", "I-DA", "KU-PA-RI", "RI-RU-MA"}
    KNOWN |= set(json.load(open(ROOT + "/data/w15_crib_defaults.json"))["contexts"])
use = collections.defaultdict(lambda: [0, 0])
for t in D:
    seen = set()
    for p in t["phrases"]:
        for w in p["heads"]: seen.add((w, 0))
        if p["entry"]: seen.add((p["entry"], 1))
    for w, k in seen:
        if "-" in w and not re.search(r"[\[\]?]", w) and w not in KNOWN: use[w][k] += 1
W = list(use); end = {w: w.split("-")[-1] for w in W}
cnt = collections.Counter(end.values()); E = {e for e, n in cnt.items() if n >= 10}
def chi(endmap):
    T = collections.defaultdict(lambda: [0, 0])
    for w in W:
        e = endmap[w]
        if e in E: T[e][0] += use[w][0]; T[e][1] += use[w][1]
    h = sum(v[0] for v in T.values()); n = sum(sum(v) for v in T.values()); x = 0.0
    for v in T.values():
        r = sum(v)
        for k, c in ((0, h), (1, n - h)):
            ex = r * c / n
            if ex: x += (v[k] - ex) ** 2 / ex
    return x
obs = chi(end); by = collections.defaultdict(list)
for w in W: by[len(w.split("-"))].append(w)
rng = random.Random(102); null = []
for _ in range(10000):
    m = {}
    for L, ws in by.items():
        es = [end[w] for w in ws]; rng.shuffle(es); m.update(zip(ws, es))
    null.append(chi(m))
p = (1 + sum(x >= obs for x in null)) / 10001
out = dict(endings=sorted(E), words=len(W), chi2=round(obs, 2), null_mean=round(sum(null) / len(null), 2), null_p99=round(sorted(null)[9900], 2), p=round(p, 4))
json.dump(out, open(ROOT + "/data/z102_endings_system" + ("_noknown" if _os.environ.get("NOKNOWN") else "") + ".json", "w"), indent=1); print(out)
