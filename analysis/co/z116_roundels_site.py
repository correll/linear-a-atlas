"""Z116 (pre-registered 20:3xZ): roundel commodity signs matched on tablets of the same site vs permuted sites."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, random, collections, aegean
sys.path.insert(0, ROOT + "/analysis"); from support import support
SIG = re.compile(r"^(GRA|VIN|OLE|OLIV|NI|CYP|AROM|TELA|VIR|\*301|\*21|\*22|\*23|\*85|CAP)")
def base(x):
    m = SIG.match(x); return m.group(1) if m else None
tab = collections.defaultdict(set); rnd = []
for d in aegean.load("lineara"):
    s = support(d); sig = {base(t.text) for t in d.tokens if t.kind.value == "logogram"} - {None}
    if s == "Tablet": tab[d.meta.site] |= sig
    elif s == "Roundel":
        for g in sig: rnd.append((d.id, d.meta.site, g))
def stat(sites): return sum(1 for (i, _, g), st in zip(rnd, sites) if g in tab.get(st, set())) / len(rnd)
sites = [r[1] for r in rnd]; obs = stat(sites); rng = random.Random(116); null = []
for _ in range(10000):
    s2 = sites[:]; rng.shuffle(s2); null.append(stat(s2))
p = (1 + sum(x >= obs for x in null)) / 10001
out = dict(roundel_signs=len(rnd), by_site=dict(collections.Counter(sites)), signs=dict(collections.Counter(r[2] for r in rnd)), matched_share=round(obs, 3),
           null_mean=round(sum(null) / len(null), 3), null_p95=round(sorted(null)[9500], 3), p=round(p, 4))
json.dump(out, open(ROOT + "/data/z116_roundels_site.json", "w"), indent=1); print(out)
