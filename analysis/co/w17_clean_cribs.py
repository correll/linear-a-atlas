"""Plan P27 W17 (pre-registered 10:30Z): U13 (fraction after the entry) and U9 (count of 1) on the Linear A list layout
(3+ words, half or more followed directly by a number), split into the 12 'clean' cribs (Linear B partner scores above
the hand-key person median in W16) and the other 15 cribs, against non-crib entries. Counts only (small).
Writes data/w17_clean_cribs.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
CLEAN = {"KA-TA-RE", "KI-MA-RU", "PA-RA-NE", "KU-RU-KU", "A-PA-RA-NE", "A-TA-NA", "A-KA-TA", "DA-I-PI-TA", "DI-DE-RU", "QA-TI-JU", "SA-MA-RO", "KA-SA-RU"}
cribs = {w for w, c in json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"].items() if c == "person"}
TOT = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}
t = {k: {"one": 0, "frac": 0, "n": 0} for k in ("clean", "other_cribs", "non_crib")}
for d in load_lineara():
    T = [x for x in d.tokens if x.kind.value != "separator"]; wi = [i for i, x in enumerate(T) if x.kind.value == "word"]
    if not (len(wi) >= 3 and sum(1 for i in wi if i + 1 < len(T) and T[i + 1].kind.value == "numeral") >= len(wi) / 2): continue
    for i in wi:
        x = T[i]
        if i + 1 < len(T) and T[i + 1].kind.value == "numeral" and clean(x.text) and x.text not in TOT:
            j = i + 1; nums = []
            while j < len(T) and T[j].kind.value == "numeral": nums.append(T[j].text); j += 1
            k = "clean" if x.text in CLEAN else "other_cribs" if x.text in cribs else "non_crib"
            t[k]["n"] += 1; t[k]["one"] += T[i + 1].text == "1"; t[k]["frac"] += any(not n.strip("[]?").isdigit() for n in nums)
out = {k: dict(entries=v["n"], share_one=round(v["one"] / max(1, v["n"]), 3), share_fraction=round(v["frac"] / max(1, v["n"]), 3), one=v["one"], fraction=v["frac"]) for k, v in t.items()}
print(out); json.dump(out, open(ROOT + "/data/w17_clean_cribs.json", "w"), indent=1)
