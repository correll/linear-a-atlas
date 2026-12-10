"""Z96 (pre-registered 19:1xZ): which word family stands right before each commodity sign, from layout alone.
Fisher exact (one-sided) per (sign, family) with 2+ co-occurrences, against all other signs; BH. Writes data/z96_word_before_sign.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, aegean
from math import comb
V = {v: x[0][2] for v, x in json.load(open(ROOT + "/data/z40_hapax_splits.json"))["Z41"]["words"].items() if len(x) == 1}
fam = lambda w: V.get(w, w)
COMMOD = ("GRA", "VIN", "OLE", "OLIV", "NI", "CYP", "*301", "AROM", "VIR", "TELA", "*304", "*188", "*164", "*308", "*305", "HIDE")
def base(x):
    for c in COMMOD:
        if x == c or x.startswith(c + "+") or x.startswith(c + "b") or re.match(re.escape(c) + r"\b", x): return c
    if "CYP" in x: return "CYP"
    return None
occ = []
WOOLRX = re.compile(r"^\*(558|560|561|562)\b|MA\+RU|^MA-RU-ME$|^KI-MA-RU$")
for d in aegean.load("lineara"):
    last = None
    for t in d.tokens:
        b = base(t.text) if (t.kind.value == "logogram" or "CYP" in t.text) else None
        if _os.environ.get("WOOL") and WOOLRX.search(t.text): b = "WOOL"   # Z120: MA+RU ligatures as a WOOL sign
        if b and last: occ.append((d.id, b, fam(last), last))
        if t.kind.value == "word" and b is None: last = t.text
if _os.environ.get("DOCLEVEL"):   # Z97: one count per (document, sign, family)
    _seen = set(); _o = []
    for o in occ:
        if (o[0], o[1], o[2]) not in _seen: _seen.add((o[0], o[1], o[2])); _o.append(o)
    occ = _o
N = len(occ); S = collections.Counter(o[1] for o in occ); F = collections.Counter(o[2] for o in occ); SF = collections.Counter((o[1], o[2]) for o in occ)
def fisher(a, r1, c1, n):
    return sum(comb(c1, x) * comb(n - c1, r1 - x) for x in range(a, min(r1, c1) + 1)) / comb(n, r1)
rows = []
for (s, f), a in SF.items():
    if a < 2: continue
    rows.append(dict(sign=s, family=f, n=a, sign_total=S[s], family_total=F[f], expected=round(S[s] * F[f] / N, 2), p=fisher(a, S[s], F[f], N),
                     docs=sorted({o[0] for o in occ if o[1] == s and o[2] == f}), words=sorted({o[3] for o in occ if o[1] == s and o[2] == f})))
rows.sort(key=lambda r: r["p"]); m = len(rows); prev = 1
for k in range(m - 1, -1, -1):
    prev = min(prev, rows[k]["p"] * m / (k + 1)); rows[k]["q"] = round(prev, 4)
for r in rows: r["p"] = round(r["p"], 5)
KNOWN = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}
passes = [r for r in rows if r["q"] < 0.05 and r["family"] not in KNOWN and r["sign"] not in r["family"]]
out = dict(occurrences=N, signs=dict(S), pairs_tested=m, passes=passes, top=rows[:25])
json.dump(out, open(ROOT + "/data/z96_word_before_sign" + ("_doclevel" if _os.environ.get("DOCLEVEL") else "") + ("_wool" if _os.environ.get("WOOL") else "") + ".json", "w"), indent=1, ensure_ascii=False)
print(N, dict(S), m); [print(r["sign"], r["family"], r["n"], r["expected"], r["p"], r["q"], r["words"], r["docs"][:6]) for r in rows[:20]]
print("PASSES:", [(r["sign"], r["family"], r["q"]) for r in passes])
