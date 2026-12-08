"""Which values of the contested fraction signs make KU-RO totals add up? For every document whose glyph text has a
KU-RO line, the numbers on the lines before it (back to the previous KU-RO) are summed and compared with the number
after KU-RO, with fraction signs given values. Agreed values (J 1/2, E 1/4, F 1/8, JE 3/4; L2–L6 1/20–1/60) are
fixed; each contested sign (A, B, D, H, K, L, W, X, Y, DD) is tried at every candidate value with the others at
Corazza et al. 2021's values, counting totals that balance (within 1/100). Proposals compared: Corazza et al. 2021
(B 1/5, D 1/6, H 1/16, K 1/10, A 1/24) and Schrijver 2014 (D 1/5, H 1/3). Writes data/fraction_totals.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, unicodedata, re, itertools
from fractions import Fraction as Fr
O = json.load(open(ROOT + "/data/objects.json"))
NUMS = {"ONE": 1, "TWO": 2, "THREE": 3, "FOUR": 4, "FIVE": 5, "SIX": 6, "SEVEN": 7, "EIGHT": 8, "NINE": 9}
MULT = {"": 1, "TEN": 10, "TWENTY": 20, "THIRTY": 30, "FORTY": 40, "FIFTY": 50, "SIXTY": 60, "SEVENTY": 70, "EIGHTY": 80, "NINETY": 90}
def aegean_value(name):
    w = name.replace("AEGEAN NUMBER ", "").split()
    if len(w) == 1 and w[0] in NUMS: return NUMS[w[0]]
    if len(w) == 1 and w[0] in MULT: return MULT[w[0]]
    if w[-1] in ("HUNDRED", "THOUSAND") and w[0] in NUMS: return NUMS[w[0]] * (100 if w[-1] == "HUNDRED" else 1000)
    if w[0] in ("HUNDRED",): return 100
    if w[0] in ("THOUSAND",): return 1000
    if len(w) == 1 and w[0] in ("TEN", "TWENTY", "THIRTY", "FORTY", "FIFTY", "SIXTY", "SEVENTY", "EIGHTY", "NINETY"): return MULT[w[0]]
    return None
KU, RO = "\U00010642", "\U00010601"
FIXED = {"J": Fr(1, 2), "E": Fr(1, 4), "F": Fr(1, 8), "JE": Fr(3, 4), "L2": Fr(1, 20), "L3": Fr(1, 30), "L4": Fr(1, 40), "L6": Fr(1, 60)}
COR = {"A": Fr(1, 24), "B": Fr(1, 5), "D": Fr(1, 6), "H": Fr(1, 16), "K": Fr(1, 10), "L": Fr(1, 10), "W": Fr(1, 3), "X": Fr(1, 3), "Y": Fr(1, 3), "DD": Fr(1, 3)}
SCH = dict(COR, D=Fr(1, 5), H=Fr(1, 3))
CAND = [Fr(1, n) for n in (2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 30, 40, 60)] + [Fr(2, 3), Fr(3, 4)]
def parse_line(line):
    """integer part and the list of fraction letters on one line (all numbers on the line)"""
    ints, fr, ok = 0, [], False
    for ch in line:
        n = unicodedata.name(ch, "")
        if n.startswith("AEGEAN NUMBER"):
            v = aegean_value(n)
            if v is None: return None
            ints += v; ok = True
        elif n.startswith("LINEAR A SIGN A7"):
            fr.append(n.split()[-1]); ok = True
    return ints, fr, ok
cases = []
for o in O:
    g = o.get("glyphs") or ""
    if KU + RO not in g or any(ch in (o.get("reading") or "") for ch in "[]"): continue
    lines = g.split("\n"); acc = []
    for ln in lines:
        p = parse_line(ln)
        if p is None: acc = None; break
        if ln.startswith(KU + RO) or (KU + RO) in ln[:3]:
            if acc and len([a for a in acc if a[2]]) >= 2 and p[2]:
                cases.append(dict(id=o["id"], entries=[(a[0], a[1]) for a in acc if a[2]], total=(p[0], p[1])))
            acc = []
        else:
            acc.append(p)
    # documents with a damaged line are skipped
def val(x, S):
    i, fr = x; return i + sum(S.get(f, FIXED.get(f, Fr(0))) for f in fr)
def balances(c, S): return abs(sum(val(e, S) for e in c["entries"]) - val(c["total"], S)) <= Fr(1, 100)
def count(S): return sum(balances(c, S) for c in cases)
uses = lambda L: [c["id"] for c in cases if any(L in e[1] for e in c["entries"] + [c["total"]])]
S0 = dict(COR); out = dict(cases=len(cases), with_fractions=sum(any(e[1] for e in c["entries"] + [c["total"]]) for c in cases),
                           corazza_2021=count(COR), schrijver_2014=count(SCH), per_sign={})
for L in COR:
    docs = uses(L)
    if not docs: continue
    sub = [c for c in cases if c["id"] in docs]
    sc = {str(v): sum(balances(c, dict(COR, **{L: v})) for c in sub) for v in CAND}
    out["per_sign"][L] = dict(documents=docs, by_value=sc, corazza=str(COR[L]), schrijver=str(SCH[L]))
print({k: v for k, v in out.items() if k != "per_sign"})
for L, r in out["per_sign"].items():
    best = max(r["by_value"].values())
    print(L, len(r["documents"]), "best", [v for v, n in r["by_value"].items() if n == best], best, "Corazza", r["corazza"], r["by_value"][r["corazza"]], "Schrijver", r["schrijver"], r["by_value"][r["schrijver"]], r["documents"])
out["balanced_with_corazza"] = [c["id"] for c in cases if balances(c, COR)]
out["cases_detail"] = [dict(id=c["id"], entries=[(i, f) for i, f in c["entries"]], total=c["total"]) for c in cases]
json.dump(out, open(ROOT + "/data/fraction_totals.json", "w"), indent=1, ensure_ascii=False)
