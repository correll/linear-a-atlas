"""Z123 (pre-registered 21:2xZ): ritual words or sanctuary names on administrative tablets, and libation liquids (OLE, VIN)."""
import os as _os, re, json, sys, aegean
from math import comb
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
sys.path.insert(0, ROOT + "/analysis"); from support import support
RIT = re.compile(r"A-TA-I-\*301|JA-SA-SA-RA|SA-SA-RA-ME|U-NA-KA-NA|I-PI-NA|SI-RU-TE|^I-DA$|^A-DI-KI-TE|^TU-RU-SA$")
LIQ = re.compile(r"^(OLE|VIN)|[-+](OLE|VIN)\b")
T = []
for d in aegean.load("lineara"):
    if support(d) != "Tablet": continue
    W = [t.text for t in d.tokens if t.kind.value == "word"]; L = [t.text for t in d.tokens if t.kind.value == "logogram"] + W
    T.append((d.id, any(RIT.search(w) for w in W), any(LIQ.search(x) for x in L), [w for w in W if RIT.search(w)]))
a = sum(1 for t in T if t[1] and t[2]); b = sum(1 for t in T if t[1] and not t[2]); c = sum(1 for t in T if not t[1] and t[2]); dd = sum(1 for t in T if not t[1] and not t[2])
n = a + b + c + dd; r1 = a + b; c1 = a + c
p = sum(comb(c1, x) * comb(n - c1, r1 - x) for x in range(a, min(r1, c1) + 1)) / comb(n, r1) if r1 else None
out = dict(tablets=n, ritual_tablets=r1, ritual_with_liquid=a, share_ritual=round(a / r1, 3) if r1 else None, share_all=round(c1 / n, 3), p_one_sided=round(p, 4) if p else None,
           hits=[(t[0], t[3], t[2]) for t in T if t[1]])
json.dump(out, open(ROOT + "/data/z123_ritual_on_tablets.json", "w"), indent=1, ensure_ascii=False); print(out)
