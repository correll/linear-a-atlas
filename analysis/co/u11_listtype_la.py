"""Plan P25 U11 (pre-registered 08:00Z): the U9 documents (Linear A, 3+ words, half or more of word uses followed directly
by a number) split by list type: NO commodity logogram anywhere (head-count type) vs WITH one (amount type). Crib
person entries (followed directly by a number) followed by 1 vs more, against other entries; Fisher one-sided:
head-count type 'cribs more often 1', amount type 'cribs less often 1'. Passes if both p < 0.10. Writes
data/u11_listtype_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
from scipy.stats import fisher_exact
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
cribs = {w for w, c in json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"].items() if c == "person"}
TOT = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}
t = {k: {"crib": [0, 0], "other": [0, 0], "docs": 0} for k in ("headcount", "amount")}
for d in load_lineara():
    T = [x for x in d.tokens if x.kind.value != "separator"]; wi = [i for i, x in enumerate(T) if x.kind.value == "word"]
    if not (len(wi) >= 3 and sum(1 for i in wi if i + 1 < len(T) and T[i + 1].kind.value == "numeral") >= len(wi) / 2): continue
    k = "amount" if any(x.kind.value == "logogram" for x in T) else "headcount"; t[k]["docs"] += 1
    for i in wi:
        x = T[i]
        if i + 1 < len(T) and T[i + 1].kind.value == "numeral" and clean(x.text) and x.text not in TOT:
            t[k]["crib" if x.text in cribs else "other"][0 if T[i + 1].text == "1" else 1] += 1
out = {}
for k, alt in (("headcount", "greater"), ("amount", "less")):
    p = fisher_exact([t[k]["crib"], t[k]["other"]], alternative=alt).pvalue
    out[k] = dict(documents=t[k]["docs"], crib_one_vs_more=t[k]["crib"], other_one_vs_more=t[k]["other"], p=round(float(p), 4), alternative="cribs more often 1" if alt == "greater" else "cribs less often 1")
    print(k, out[k])
out["passes"] = bool(out["headcount"]["p"] < 0.10 and out["amount"]["p"] < 0.10); print(out["passes"])
json.dump(out, open(ROOT + "/data/u11_listtype_la.json", "w"), indent=1)
