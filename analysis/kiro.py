"""After KI-RO, are the entries unit entries (1 each) - like a list of persons owing one unit -
more than other entries on the same kind of documents?"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, random
import aegean
from scipy.stats import fisher_exact
after = []; other = []; per = {}
for d in aegean.load("lineara"):
    if not d.id.startswith("HT"): continue
    toks = [t for t in d.tokens if t.kind.value != "separator"]
    mode = False; prev_word = None
    for i, t in enumerate(toks):
        k = t.kind.value
        if k == "word":
            if t.text == "KI-RO": mode = True; prev_word = None; continue
            if t.text == "KU-RO": mode = False; prev_word = None; continue
            prev_word = t.text
        elif k == "numeral" and prev_word and t.text.isdigit():
            (after if mode else other).append((d.id, prev_word, int(t.text)))
            if mode: per.setdefault(d.id, []).append(int(t.text))
            prev_word = None
        elif k == "logogram": prev_word = None if prev_word is None else prev_word
a1 = sum(1 for *_, n in after if n == 1); o1 = sum(1 for *_, n in other if n == 1)
odds, p = fisher_exact([[a1, len(after) - a1], [o1, len(other) - o1]], alternative="greater")
res = dict(after_kiro=len(after), after_kiro_ones=a1, other=len(other), other_ones=o1, odds=round(odds, 2), p=p, tablets=per)
print(json.dumps(res, indent=1))
# KU-RO after KI-RO equals count of persons?
json.dump(res, open(ROOT + "/data/kiro.json", "w"), indent=1)
