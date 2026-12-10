"""Z114 (pre-registered 20:3xZ): libation-formula words on non-tablet inscribed objects at sanctuary sites vs elsewhere."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, aegean
from math import comb
sys.path.insert(0, ROOT + "/analysis"); from support import support
SANCT = {"Iouktas", "Syme", "Psykhro", "Kophinas", "Arkhalkhori", "Vrysinas", "Kythera"}
FORM = re.compile(r"SA-SA-RA|A-TA-I-\*301|U-NA-KA-NA-SI|I-PI-NA-MA|SI-RU-TE|U-NA-RU-KA-NA-TI")
OBJ = {"stone vessel", "clay vessel", "metal object", "stone object"}
rows = []
for d in aegean.load("lineara"):
    if support(d).lower() not in OBJ: continue
    f = any(FORM.search(t.text) for t in d.tokens if t.kind.value == "word")
    rows.append((d.id, d.meta.site, d.meta.site in SANCT, f))
a = sum(1 for r in rows if r[2] and r[3]); b = sum(1 for r in rows if r[2] and not r[3]); c = sum(1 for r in rows if not r[2] and r[3]); dd = sum(1 for r in rows if not r[2] and not r[3])
n = a + b + c + dd; r1 = a + b; c1 = a + c
p = sum(comb(c1, x) * comb(n - c1, r1 - x) for x in range(a, min(r1, c1) + 1)) / comb(n, r1)
out = dict(objects=n, sanctuary=[a, b], other=[c, dd], share_sanctuary=round(a / r1, 3), share_other=round(c / (c + dd), 3), p_one_sided=round(p, 6),
           formula_objects=[r[:2] for r in rows if r[3]])
json.dump(out, open(ROOT + "/data/z114_libation_sanctuary.json", "w"), indent=1, ensure_ascii=False); print(out)
