"""Owner (9 Dec, 19:09 local): the accounting terms should be easiest to crack, since numbers stand around them.
total_words.py tested one relation (a word's number = the sum of the entries before it: only KU-RO passes). Here every
relation a term's number can have with the other numbers of its document, per occurrence:
  sum_before   = sum of the 2+ numbered entries before it (a total)
  sum_after    = sum of the 2+ numbered entries after it, to the end of the document (a heading total)
  difference   = a total on the document minus the sum of the entries before the word (a balance or deficit)
  part         = a number equal to the sum of a run of 2+ consecutive entries elsewhere on the document (a sub-total)
  repeat       = equal to one other entry on the document
Entries as in total_words.py (word, optional logogram, number; fractions with the usual values; documents with
unread signs skipped; corrected numerals). Null per relation: the same check at every numbered position of the same
documents (the share of entries that satisfy it by chance). Per word: hits / occurrences and a binomial p against the
null. Words: all with 2+ checkable occurrences, plus every word marked transaction in the evidence store.
With SEGMENTS=1, damaged documents are used too: the relations are checked inside each intact run of tokens between
breaks (writes data/term_arithmetic_segments.json). Writes data/term_arithmetic.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, sys
from scipy.stats import binomtest
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
FR = {"¹⁄₂": .5, "¹⁄₄": .25, "¹⁄₃": 1 / 3, "¹⁄₈": .125, "³⁄₄": .75, "¹⁄₁₆": 1 / 16, "¹⁄₅": .2, "≈ ¹⁄₆": 1 / 6, "³⁄₈": .375}
TOT = {"KU-RO", "PO-TO-KU-RO"}; EPS = float(_os.environ.get("EPS", .01))   # exact up to rounding (total_words.py allowed 1/2)
SEG = bool(_os.environ.get("SEGMENTS"))   # damaged documents: split at every break and check inside intact runs only
def segments(d):
    T = [t for t in d.tokens if t.kind.value != "separator"]
    if not SEG:
        return [] if any(t.kind.value == "unknown" or "[" in t.text or "]" in t.text for t in T) else [T]
    out, cur = [], []
    for t in T:
        if t.kind.value == "unknown" or "[" in t.text or "]" in t.text:
            if cur: out.append(cur); cur = []
        else: cur.append(t)
    if cur: out.append(cur)
    return out
def entries(d, T=None):
    if T is None:
        S = segments(d)
        if not S: return None
        T = S[0]
    E = []; i = 0
    while i < len(T):
        if T[i].kind.value == "word":
            j = i + 1
            if j < len(T) and T[j].kind.value == "logogram": j += 1
            v, ok = 0.0, False
            while j < len(T) and T[j].kind.value == "numeral":
                x = T[j].text
                if x.isdigit(): v += int(x); ok = True
                elif x in FR: v += FR[x]; ok = True
                else: ok = False; break
                j += 1
            if ok: E.append((T[i].text, v))
        i += 1
    return E
def rel(E, k):
    w, v = E[k]; vals = [x for _, x in E]; out = {}
    if k >= 2: out["sum_before"] = abs(sum(vals[:k]) - v) <= EPS
    if len(E) - k - 1 >= 2: out["sum_after"] = abs(sum(vals[k + 1:]) - v) <= EPS
    tots = [x for (u, x) in E if u in TOT]
    if tots and k >= 1 and w not in TOT: out["difference"] = any(abs(t - sum(vals[:k]) - v) <= EPS for t in tots)
    if len(E) >= 4:
        runs = [sum(vals[a:b]) for a in range(len(E)) for b in range(a + 2, len(E) + 1) if not (a <= k < b)]
        out["part"] = any(abs(r - v) <= EPS for r in runs) if runs else False
    if len(E) >= 2: out["repeat"] = any(abs(vals[j] - v) < 1e-9 for j in range(len(E)) if j != k)
    return out
per = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0])); base = collections.defaultdict(lambda: [0, 0]); ex = collections.defaultdict(list)
for d in load_lineara():
  for SEGT in segments(d):
    E = entries(d, SEGT)
    if not E or len(E) < 2: continue
    for k in range(len(E)):
        for r, hit in rel(E, k).items():
            per[E[k][0]][r][0] += hit; per[E[k][0]][r][1] += 1; base[r][0] += hit; base[r][1] += 1
            if hit: ex[(E[k][0], r)].append(d.id)
p0 = {r: a / n for r, (a, n) in base.items()}
L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
terms = {w for w, x in L.items() if x.get("kind") == "transaction" or x.get("label") == "transaction"}
rows = []
for w, R in per.items():
    if not (w in terms or max(n for _, n in R.values()) >= 2): continue
    for r, (a, n) in R.items():
        if a >= 1:
            p = binomtest(a, n, p0[r], alternative="greater").pvalue
            rows.append(dict(word=w, relation=r, hits=a, occurrences=n, chance=round(p0[r], 3), p=round(float(p), 5), term=w in terms, documents=ex[(w, r)][:8]))
rows.sort(key=lambda x: x["p"])
out = dict(null_rates={r: round(v, 3) for r, v in p0.items()}, checks={r: n for r, (a, n) in base.items()}, rows=rows)
json.dump(out, open(ROOT + ("/data/term_arithmetic_segments.json" if SEG else "/data/term_arithmetic.json"), "w"), indent=1, ensure_ascii=False)
print(out["null_rates"], out["checks"])
for x in rows[:30]: print(x["word"], x["relation"], f'{x["hits"]}/{x["occurrences"]}', "chance", x["chance"], "p", x["p"], "term" if x["term"] else "", x["documents"][:5])
