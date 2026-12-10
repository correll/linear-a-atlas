"""Plan S5f (pre-registered 11:18Z): power of the S5d order-free statistic at Haghia Triada's size. Draw 25 Pylos lists
(co/s5b_aligned_lists.py definition) 200 times, matching HT's commodity mix where Pylos has that commodity (GRA 7, VIR 5,
OLE 5, NI 3, VIN 2, CYP 2, rest random); per draw the S5d p value with 1,000 shuffles; report the share of draws with
p < 0.05 (and Knossos the same, as a second reference). Writes data/s5f_power.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, collections, sys, io, contextlib
sys.path.insert(0, ROOT + "/analysis/co")
_os.environ["NPERM"] = "1"
src = open(ROOT + "/analysis/co/s5b_aligned_lists.py").read().split("out = {")[0]
ns = {"__name__": "s5"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "s5b", "exec"), ns)
LB = ns["LB"]; itertools = ns["itertools"]
MIX = {"GRA": 7, "VIR": 5, "OLE": 5, "NI": 3, "VIN": 2, "CYP": 2}
def p_orderfree(L, rng, n=1000):
    P = list(itertools.combinations(range(len(L)), 2)); sh = {(a, b): len(set(L[a][2]) & set(L[b][2])) for a, b in P}
    def stat(lab):
        s1 = [sh[p] for p in P if lab[p[0]] == lab[p[1]]]; s0 = [sh[p] for p in P if lab[p[0]] != lab[p[1]]]
        return (sum(s1) / len(s1) if s1 else 0) - (sum(s0) / len(s0) if s0 else 0)
    lab = [x[1] for x in L]; obs = stat(lab); ge = 0
    for _ in range(n):
        l2 = lab[:]; rng.shuffle(l2); ge += stat(l2) >= obs
    return (ge + 1) / (n + 1)
out = {}
for site in ("PY", "KN"):
    pool = [x for x in LB if x[0] == site]; by = collections.defaultdict(list)
    for x in pool: by[x[1]].append(x)
    rng = random.Random(15); ps = []
    for _ in range(int(_os.environ.get("DRAWS", 200))):
        S = []
        for c, k in MIX.items(): S += rng.sample(by[c], min(k, len(by[c])))
        rest = [x for x in pool if x not in S]; S += rng.sample(rest, 25 - len(S))
        ps.append(p_orderfree(S, rng))
    out[site] = dict(draws=len(ps), share_p_below_05=round(sum(p < 0.05 for p in ps) / len(ps), 3), median_p=round(sorted(ps)[len(ps) // 2], 3),
                     commodity_availability={c: len(by[c]) for c in MIX})
    print(site, out[site], flush=True)
json.dump(out, open(ROOT + "/data/s5f_power.json", "w"), indent=1)
