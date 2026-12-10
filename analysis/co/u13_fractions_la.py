"""Plan P25 U13 (pre-registered 08:01Z): on the Linear A list layout (3+ words, half or more of word uses followed directly
by a number), entries whose number includes a fraction (a measured amount; a head count cannot be fractional). Crib
person entries vs other entries (totals KU-RO / KI-RO / PO-TO-KU-RO excluded): share with a fraction, Fisher two-sided.
Reading fixed in advance: cribs with fractions about as often as others -> Linear A writes amounts to persons without a
logogram; cribs never with fractions -> they are counted, and their non-1 counts count against them.
Writes data/u13_fractions_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
from scipy.stats import fisher_exact
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
cribs = {w for w, c in json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"].items() if c == "person"}
TOT = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}
t = {"crib": [0, 0], "other": [0, 0]}; ex = []
for d in load_lineara():
    if _os.environ.get("LASITES") and not d.id.startswith(tuple(_os.environ["LASITES"].split(","))): continue   # U28
    T = [x for x in d.tokens if x.kind.value != "separator"]; wi = [i for i, x in enumerate(T) if x.kind.value == "word"]
    if not (len(wi) >= 3 and sum(1 for i in wi if i + 1 < len(T) and T[i + 1].kind.value == "numeral") >= len(wi) / 2): continue
    for i in wi:
        x = T[i]
        if i + 1 < len(T) and T[i + 1].kind.value == "numeral" and clean(x.text) and x.text not in TOT:
            j = i + 1; nums = []
            while j < len(T) and T[j].kind.value == "numeral": nums.append(T[j].text); j += 1
            frac = any(not n.strip("[]?").isdigit() for n in nums); k = "crib" if x.text in cribs else "other"
            t[k][0 if frac else 1] += 1
            if frac and k == "crib": ex.append((d.id, x.text, " ".join(nums)))
p = fisher_exact([t["crib"], t["other"]]).pvalue
out = dict(crib_fraction_vs_not=t["crib"], other_fraction_vs_not=t["other"], p_two_sided=round(float(p), 4),
           crib_share=round(t["crib"][0] / max(1, sum(t["crib"])), 3), other_share=round(t["other"][0] / max(1, sum(t["other"])), 3), crib_fraction_entries=ex)
print(json.dumps(out, ensure_ascii=False)); json.dump(out, open(ROOT + "/data/" + ("u13_fractions_la" if not _os.environ.get("LASITES") else "u13_fractions_la_" + _os.environ["LASITES"].replace(",", "_")) + ".json", "w"), indent=1, ensure_ascii=False)
