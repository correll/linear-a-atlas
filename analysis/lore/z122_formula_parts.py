"""Z122 (pre-registered 21:2xZ): formula slots filled per object, by shape class; Kruskal-Wallis H with permutation."""
import os as _os, re, json, random, collections, aegean
from scipy.stats import kruskal
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
SH = json.load(open(ROOT + "/data/object_shapes.json"))["shapes"]
SLOTS = [r"A-TA-I-\*301|A-TA-I-\*301-WA", r"SA-SA-RA", r"U-NA-KA-NA-SI|U-NA-RU-KA-NA-TI", r"I-PI-NA-MA|I-PI-NA-MI-NA", r"SI-RU-TE|SI-RU\b",
         r"^(I-DA|A-DI-KI-TE|A-DI-KI-TE-TE|TU-RU-SA|PA-I-TO|SU-KI-RI-TA|SE-TO-I-JA|KU-PA-RI|RI-RU-MA|PA-SE-JA|JA-DI-KI-TU)$"]
rows = []
for d in aegean.load("lineara"):
    k = re.sub(r"(?<=\d)[a-z]$", "", d.id)
    if k not in SH: continue
    W = [t.text for t in d.tokens if t.kind.value == "word"]
    n = sum(any(re.search(rx, w) for w in W) for rx in SLOTS)
    if n: rows.append((d.id, SH[k]["cls"], n))
groups = collections.defaultdict(list)
for _, c, n in rows: groups[c].append(n)
G = {c: v for c, v in groups.items() if len(v) >= 2}
def H(lab):
    g = collections.defaultdict(list)
    for (i, _, n), c in zip(rows, lab):
        if c in G: g[c].append(n)
    vals = [v for v in g.values() if len(v) >= 2]
    try: return kruskal(*vals).statistic if len(vals) >= 2 else 0.0
    except ValueError: return 0.0
lab = [c for _, c, _ in rows]; obs = H(lab); rng = random.Random(122); null = []
for _ in range(10000):
    l2 = lab[:]; rng.shuffle(l2); null.append(H(l2))
p = (1 + sum(x >= obs for x in null)) / 10001
out = dict(objects_with_formula=len(rows), slots_by_class={c: sorted(v) for c, v in groups.items()}, H=round(obs, 3), p=round(p, 4), rows=rows)
json.dump(out, open(ROOT + "/data/z122_formula_parts.json", "w"), indent=1); print({k: v for k, v in out.items() if k != "rows"})
