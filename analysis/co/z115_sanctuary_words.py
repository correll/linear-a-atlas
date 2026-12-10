"""Z115 (pre-registered 20:3xZ): word types on 2+ non-tablet inscribed objects (formula words excluded), sanctuary vs other; Fisher, BH."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, collections, aegean
from math import comb
sys.path.insert(0, ROOT + "/analysis"); from support import support
SANCT = {"Iouktas", "Syme", "Psykhro", "Kophinas", "Arkhalkhori", "Vrysinas", "Kythera"}
FORM = re.compile(r"SA-SA-RA|A-TA-I-\*301|U-NA-KA-NA-SI|I-PI-NA-MA|SI-RU-TE|U-NA-RU-KA-NA-TI")
OBJ = {"stone vessel", "clay vessel", "metal object", "stone object"}
docs = {}
for d in aegean.load("lineara"):
    if support(d).lower() not in OBJ: continue
    docs[d.id] = (d.meta.site in SANCT, {t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text) and not FORM.search(t.text)})
S = sum(v[0] for v in docs.values()); N = len(docs)
cnt = collections.Counter(w for v in docs.values() for w in v[1])
def fisher(a, r1, c1, n): return sum(comb(c1, x) * comb(n - c1, r1 - x) for x in range(a, min(r1, c1) + 1)) / comb(n, r1)
rows = []
for w, c in cnt.items():
    if c < 2: continue
    a = sum(1 for v in docs.values() if v[0] and w in v[1]); rows.append(dict(word=w, objects=c, sanctuary=a, p=fisher(a, c, S, N),
                                                                          docs=sorted(k for k, v in docs.items() if w in v[1])))
rows.sort(key=lambda r: r["p"]); m = len(rows); prev = 1
for k in range(m - 1, -1, -1): prev = min(prev, rows[k]["p"] * m / (k + 1)); rows[k]["q"] = round(prev, 4)
out = dict(objects=N, sanctuary_objects=S, words_tested=m, passes=[r for r in rows if r["q"] < 0.1], top=rows[:12])
json.dump(out, open(ROOT + "/data/z115_sanctuary_words.json", "w"), indent=1, ensure_ascii=False)
print(N, S, m); [print(r["word"], r["objects"], r["sanctuary"], round(r["p"], 5), r["q"], r["docs"]) for r in rows[:12]]
