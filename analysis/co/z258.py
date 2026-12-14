"""Z258 (data/z258_key.json): crib wildcard matching with Greek spelling rules and all Linear B sites."""
import os, sys, json, re, collections, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis")
import aegean
PLAIN = re.compile(r"^[A-Z]*[AEIOU]$"); OKB = re.compile(r"^[A-Z0-9*+]+$")
norm = lambda x: x.upper().replace("₂", "2").replace("₃", "3").strip("[]?")
def cv(x): m = re.match(r"^([A-Z]*?)([AEIOU])$", x); return (m.group(1) or "V", m.group(2)) if m else (x, "")
LA = set()
for d in aegean.load("lineara"):
    for w in d.words:
        s = tuple(norm(x) for x in (w.signs or w.text.split("-")))
        if len(s) >= 3 and all(s) and all(OKB.match(x) for x in s): LA.add(s)
cnt = collections.Counter(x for s in LA for x in s)
LBS = collections.defaultdict(set)
for d in aegean.load("damos"):
    site = d.id.split()[0]
    for w in d.words:
        t = tuple(x.upper() for x in w.text.split("-"))
        if len(t) >= 2 and all(OKB.match(x) for x in t): LBS[site].add(t); LBS["ALL"].add(t)
def build(V):
    ex, lv, jj = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set)
    for t in V:
        n = len(t)
        for i in range(n):
            if not PLAIN.match(t[i]): continue
            ex[(n, i, t[:i] + t[i + 1:])].add(t[i])
            if i != n - 1 and PLAIN.match(t[-1]): lv[(n, i, t[:i] + t[i + 1:-1], cv(t[-1])[0])].add((t[i], cv(t[-1])[1]))
        if n >= 3 and t[-1] in ("JO", "JA"):
            b = t[:-1]
            for i in range(len(b)):
                if PLAIN.match(b[i]): jj[(len(b), i, b[:i] + b[i + 1:])].add(b[i])
    return ex, lv, jj
IDX = {k: build(LBS[k]) for k in ("KN", "ALL")}
RULES = ("EXACT", "LASTV", "JOJA", "ADROP")
def fillers(s, i, idx, rules):
    ex, lv, jj = idx; n = len(s); rest = s[:i] + s[i + 1:]; f = set()
    if "EXACT" in rules: f |= ex.get((n, i, rest), set())
    if "LASTV" in rules and i != n - 1 and PLAIN.match(s[-1]):
        c, v = cv(s[-1]); f |= {x for x, v2 in lv.get((n, i, s[:i] + s[i + 1:-1], c), set()) if v2 != v}
    if "JOJA" in rules: f |= jj.get((n, i, rest), set())
    if "ADROP" in rules and s[0] == "A" and n >= 4 and i != 0: f |= ex.get((n - 1, i - 1, s[1:i] + s[i + 1:]), set())
    return f
def targets(X): return [s for s in LA if s.count(X) == 1 and all(PLAIN.match(r) for r in s if r != X)]
TG = {X: targets(X) for X in cnt}
plain = sorted(x for x in cnt if PLAIN.match(x))
def votes(X, idx, rules, m=None):
    v = collections.Counter(); n = 0
    for s in TG[X]:
        s2 = tuple(m.get(r, r) if r != X else r for r in s) if m else s
        f = fillers(s2, s2.index(X), idx, rules)
        if f: n += 1; [v.update({x: 1 / len(f)}) for x in f]
    return v, n
def gate(idx, rules, m=None):
    rows = {}
    for X in plain:
        v, n = votes(X, idx, rules, m)
        if n:
            cc = collections.Counter()
            for x, c in v.items(): cc[cv(x)[0]] += c
            rows[X] = dict(n=n, exact=sorted(v.items(), key=lambda kv: (-kv[1], kv[0]))[0][0], cons=sorted(cc.items(), key=lambda kv: (-kv[1], kv[0]))[0][0])
    return rows, sum(r["cons"] == cv(X)[0] for X, r in rows.items()), sum(r["exact"] == X for X, r in rows.items())
rng = random.Random(258); NP = int(os.environ.get("NPERM", 1000))
def run(pool, rules):
    rows, c, e = gate(IDX[pool], rules); nc, ne = [], []
    for _ in range(NP):
        p = plain[:]; rng.shuffle(p); _, a, b = gate(IDX[pool], rules, dict(zip(plain, p))); nc.append(a); ne.append(b)
    byn = {}
    for lo, hi in [(1, 2), (3, 4), (5, 9), (10, 999)]:
        xs = [X for X, r in rows.items() if lo <= r["n"] <= hi]; byn[f"{lo}-{hi}"] = f"{sum(rows[X]['cons'] == cv(X)[0] for X in xs)}/{len(xs)}"
    return dict(signs=len(rows), consonant=c, null_cons=round(float(np.mean(nc)), 2), p_cons=float(np.mean([x >= c for x in nc])),
                exact=e, null_exact=round(float(np.mean(ne)), 2), p_exact=float(np.mean([x >= e for x in ne])), consonant_by_informative=byn)
res = {"KN_all_rules": run("KN", RULES), "ALL_all_rules": run("ALL", RULES)}
for r in RULES: res[f"KN_{r}_only"] = run("KN", (r,))
res["P1"] = dict(holds=res["KN_all_rules"]["p_cons"] < 0.01); res["P2"] = dict(holds=res["ALL_all_rules"]["p_cons"] < 0.01)
UND = [X for X in cnt if not PLAIN.match(X) and cnt[X] >= 5 and (X.startswith("*") or re.match(r"^[A-Z]+\d$", X))]
cov = {}
for X in sorted(UND):
    row = {}
    for pool, rules in [("KN", ("EXACT",)), ("KN", RULES), ("ALL", RULES)]:
        v, n = votes(X, IDX[pool], rules); cc = collections.Counter()
        for x, c in v.items(): cc[cv(x)[0]] += c
        row[f"{pool}_{'exact' if len(rules) == 1 else 'all'}"] = dict(informative=n, consonants=[(k, round(c, 2)) for k, c in cc.most_common(4)], fillers=[(k, round(c, 2)) for k, c in v.most_common(4)])
    cov[X] = row
res["P3_coverage"] = cov
res["P3"] = dict(median_informative_exact_KN=float(np.median([c["KN_exact"]["informative"] for c in cov.values()])),
                 median_informative_all_KN=float(np.median([c["KN_all"]["informative"] for c in cov.values()])),
                 median_informative_all_ALL=float(np.median([c["ALL_all"]["informative"] for c in cov.values()])))
json.dump(res, open(ROOT + "/data/z258_result.json", "w"), indent=1, ensure_ascii=False)
for k, v in res.items():
    if k != "P3_coverage": print(k, v)
for X, c in cov.items(): print(X, cnt[X], {k: (v["informative"], v["consonants"][:3]) for k, v in c.items()})
