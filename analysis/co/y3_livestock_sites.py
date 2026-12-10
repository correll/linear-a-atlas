"""Y3 (pre-registered 12:xxZ): livestock documents away from Haghia Triada vs commodity documents. Livestock signs:
*21, *22, *23, *85, CAP (any sex suffix); commodity signs: GRA, VIN, OLE, OLIV, NI, CYP, AROM. Documents with a
livestock sign = L; with a commodity sign and no livestock = C. Statistic: non-HT share in L minus in C; null: L/C
labels permuted over these documents (10,000). Writes data/y3_livestock_sites.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, aegean
LIV = re.compile(r"^\*?(21|22|23|85)[FM]?\b|^\*(21|22|23|85)|^CAP"); COM = re.compile(r"^(GRA|VIN|OLE|OLIV|NI|CYP|AROM)")
L, C = {}, {}
for d in aegean.load("lineara"):
    lg = [t.text for t in d.tokens if t.kind.value == "logogram"]
    away = d.meta.site != "Haghia Triada"
    if any(LIV.match(x) for x in lg): L[d.id] = away
    elif any(COM.match(x) for x in lg): C[d.id] = away
def stat(a, b): return sum(a) / len(a) - sum(b) / len(b)
obs = stat(list(L.values()), list(C.values())); allv = list(L.values()) + list(C.values()); n = len(L)
rng = random.Random(3); null = []
for _ in range(10000):
    rng.shuffle(allv); null.append(stat(allv[:n], allv[n:]))
p = (1 + sum(x >= obs for x in null)) / 10001
out = dict(livestock_docs=len(L), livestock_away=sum(L.values()), commodity_docs=len(C), commodity_away=sum(C.values()),
           diff=round(obs, 3), null_mean=round(sum(null) / len(null), 3), p_one_sided=round(p, 4), livestock_away_docs=sorted(k for k, v in L.items() if v))
json.dump(out, open(ROOT + "/data/y3_livestock_sites.json", "w"), indent=1); print(out)
