"""Plan P26 V3 (pre-registered 08:54Z): list type from the numbers. Linear A list-layout documents (U9 definition) split
into 'amount' (any fraction anywhere) and 'head-count proxy' (no fraction and every number <= 9). Within each, crib
person entries followed by exactly 1 vs other entries (totals excluded). Under 'cribs are persons' the crib-minus-other
gap in P(1) is positive in head-count proxies and negative in amount lists. Fisher one-sided in the predicted direction
for each. Writes data/v3_listtype_proxy_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
from scipy.stats import fisher_exact
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
cribs = {w for w, c in json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"].items() if c == "person"}
TOT = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}
t = {k: {"crib": [0, 0], "other": [0, 0], "docs": 0} for k in ("headcount_proxy", "amount", "neither")}
for d in load_lineara():
    T = [x for x in d.tokens if x.kind.value != "separator"]; wi = [i for i, x in enumerate(T) if x.kind.value == "word"]
    if not (len(wi) >= 3 and sum(1 for i in wi if i + 1 < len(T) and T[i + 1].kind.value == "numeral") >= len(wi) / 2): continue
    nums = [x.text.strip("[]?") for x in T if x.kind.value == "numeral"]
    frac = any(not n.isdigit() for n in nums); small = all(n.isdigit() and int(n) <= 9 for n in nums)
    k = "amount" if frac else "headcount_proxy" if small else "neither"; t[k]["docs"] += 1
    for i in wi:
        x = T[i]
        if i + 1 < len(T) and T[i + 1].kind.value == "numeral" and clean(x.text) and x.text not in TOT:
            t[k]["crib" if x.text in cribs else "other"][0 if T[i + 1].text == "1" else 1] += 1
out = {}
for k, alt in (("headcount_proxy", "greater"), ("amount", "less"), ("neither", "two-sided")):
    c, o = t[k]["crib"], t[k]["other"]
    p = fisher_exact([c, o], alternative=alt).pvalue if sum(c) and sum(o) else None
    out[k] = dict(documents=t[k]["docs"], crib_one_vs_more=c, other_one_vs_more=o,
                  gap=round(c[0] / sum(c) - o[0] / sum(o), 3) if sum(c) and sum(o) else None, p=None if p is None else round(float(p), 4), alternative=alt)
    print(k, out[k])
json.dump(out, open(ROOT + "/data/v3_listtype_proxy_la.json", "w"), indent=1)
