"""Plan P25 U9 (pre-registered 07:57Z): the U8 cue in Linear A. Documents laid out like Haghia Triada lists (3+ words, half
or more of word uses followed directly by a number). Entries = clean words followed directly by a number. (a) crib
persons (data/fg_anchor_la_r7.json) followed by exactly 1 vs other entries: Fisher one-sided; (b) KU-RO, KI-RO,
PO-TO-KU-RO followed by 1 in under 20% of uses. If both hold, the non-crib words always followed by 1 (2+ uses) are
listed as person candidates (class only). Writes data/u9_unit_cue_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
from scipy.stats import fisher_exact
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
cribs = {w for w, c in json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"].items() if c == "person"}
TOT = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}
t = {"crib": [0, 0], "other": [0, 0], "total": [0, 0]}; per = collections.defaultdict(lambda: [0, 0]); docs = 0
for d in load_lineara():
    if _os.environ.get("LASITES") and not d.id.startswith(tuple(_os.environ["LASITES"].split(","))): continue   # U28
    T = [x for x in d.tokens if x.kind.value != "separator"]; wi = [i for i, x in enumerate(T) if x.kind.value == "word"]
    if not (len(wi) >= 3 and sum(1 for i in wi if i + 1 < len(T) and T[i + 1].kind.value == "numeral") >= len(wi) / 2): continue
    docs += 1
    for i in wi:
        x = T[i]
        if i + 1 < len(T) and T[i + 1].kind.value == "numeral" and (clean(x.text) or x.text in TOT):
            one = 0 if T[i + 1].text == "1" else 1
            k = "total" if x.text in TOT else "crib" if x.text in cribs else "other"; t[k][one] += 1; per[x.text][one] += 1
pa = fisher_exact([t["crib"], t["other"]], alternative="greater").pvalue
tot1 = t["total"][0] / max(1, sum(t["total"]))
out = dict(documents=docs, crib_one_vs_more=t["crib"], other_one_vs_more=t["other"], totals_one_vs_more=t["total"], p_a=round(float(pa), 4), totals_share_one=round(tot1, 3))
out["passes"] = bool(pa < 0.05 and tot1 < 0.20)
out["always_one_2plus_uses_noncrib"] = sorted(w for w, (o, m) in per.items() if o >= 2 and m == 0 and w not in cribs and w not in TOT) if out["passes"] else None
print(json.dumps(out, ensure_ascii=False)); json.dump(out, open(ROOT + "/data/" + ("u9_unit_cue_la" if not _os.environ.get("LASITES") else "u9_unit_cue_la_" + _os.environ["LASITES"].replace(",", "_")) + ".json", "w"), indent=1, ensure_ascii=False)
