"""Sign position profiles, Linear A vs Linear B Knossos (block 4 of analysis/stats_more.py, on its own so it can be
re-run and checked quickly). For every sign used 8+ times in both scripts: the share of its uses that are word-initial
and word-final; Spearman rho between the scripts, against NPERM permutations of the Linear B values. Its own seeded
random stream; signs sorted, so the result does not depend on hash order. Writes data/sign_position.json (same keys)."""
import os, re, json, random, collections
from scipy import stats
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import aegean
rng = random.Random(42); NPERM = int(os.environ.get("NPERM", 10000))
O = json.load(open(ROOT + "/data/objects.json"))
SUB = str.maketrans("₂₃", "23")
aw = {w.translate(SUB).lower() for o in O for w in (o.get("words") or "").split() if "-" in w and "*" not in w and "+" not in w}
bw = set()
for d in aegean.load("damos"):
    if d.meta.site != "Knossos": continue
    for t in d.tokens:
        if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?<>{}*]", t.text): bw.add(t.text.lower())
def profile(words):
    c = collections.defaultdict(lambda: [0, 0, 0])
    for w in words:
        s = w.split("-")
        for i, x in enumerate(s): c[x][0 if i == 0 else 2 if i == len(s) - 1 else 1] += 1
    return c
PA, PB = profile(aw), profile(bw)
shared = sorted(s for s in PA if s in PB and sum(PA[s]) >= 8 and sum(PB[s]) >= 8)
ini = lambda P, s: P[s][0] / sum(P[s]); fin = lambda P, s: P[s][2] / sum(P[s])
res4 = {}
for lab, f in [("initial", ini), ("final", fin)]:
    a = [f(PA, s) for s in shared]; b = [f(PB, s) for s in shared]
    rho = stats.spearmanr(a, b).correlation; null = []
    for _ in range(NPERM):
        bb = b[:]; rng.shuffle(bb); null.append(stats.spearmanr(a, bb).correlation)
    res4[lab] = {"rho": round(float(rho), 3), "null_max": round(float(max(null)), 3), "p": (1 + sum(x >= rho for x in null)) / (NPERM + 1)}
rows = [{"sign": s.upper(), "a_n": sum(PA[s]), "a_initial": round(ini(PA, s), 3), "a_final": round(fin(PA, s), 3), "b_n": sum(PB[s]),
         "b_initial": round(ini(PB, s), 3), "b_final": round(fin(PB, s), 3)} for s in shared]
json.dump({"signs": len(shared), "tests": res4, "rows": rows}, open(os.environ.get("OUT") or ROOT + "/data/sign_position.json", "w"), indent=0)
print(len(shared), "signs", res4)
