"""Meaning search, step 3 (meanings within a kind, where arithmetic can check them): which Linear A words are
followed by the sum of the numbered entries before them? For every word followed by a number on an undamaged
document with 2+ numbered entries before it, test whether the number equals the sum of those entries (since the
previous match, within 1/2). Per word: matches out of checkable cases. Null: the same check at every other numbered
position on the same documents (how often an entry equals the running sum by chance). Writes data/total_words.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re
import numpy as np, aegean
from scipy.stats import binomtest
FR = {"¹⁄₂": .5, "¹⁄₄": .25, "¹⁄₃": 1 / 3, "¹⁄₈": .125, "³⁄₄": .75, "¹⁄₁₆": 1 / 16, "¹⁄₅": .2, "≈ ¹⁄₆": 1 / 6, "³⁄₈": .375}
per = collections.defaultdict(lambda: [0, 0]); base = [0, 0]; ex = collections.defaultdict(list)
import sys as _sys; _sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
for d in load_lineara():
    T = [t for t in d.tokens if t.kind.value != "separator"]
    if any(t.kind.value == "unknown" or "[" in t.text or "]" in t.text for t in T): continue
    E = []                                     # (index, word, value)
    i = 0
    while i < len(T):
        if T[i].kind.value == "word":
            j = i + 1
            if j < len(T) and T[j].kind.value == "logogram": j += 1
            v, okv = 0.0, False
            while j < len(T) and T[j].kind.value == "numeral":
                x = T[j].text
                if x.isdigit(): v += int(x); okv = True
                elif x in FR: v += FR[x]; okv = True
                else: okv = False; break
                j += 1
            if okv: E.append((i, T[i].text, v))
        i += 1
    start = 0
    for k in range(len(E)):
        prev = E[start:k]
        if len(prev) >= 2:
            match = abs(sum(v for _, _, v in prev) - E[k][2]) <= 0.5
            w = E[k][1]; per[w][1] += 1; per[w][0] += match; base[1] += 1; base[0] += match
            if match: ex[w].append(d.id); start = k + 1
p0 = base[0] / base[1]
rows = []
for w, (m, n) in per.items():
    if m >= 1:
        rows.append(dict(word=w, matches=m, checkable=n, p=round(float(binomtest(m, n, p0, alternative="greater").pvalue), 6), documents=ex[w]))
rows.sort(key=lambda r: r["p"])
print("base rate", round(p0, 4), base)
for r in rows[:20]: print(r)
json.dump(dict(base_rate=p0, checks=base, words=rows), open(ROOT + "/data/total_words.json", "w"), indent=1, ensure_ascii=False)
