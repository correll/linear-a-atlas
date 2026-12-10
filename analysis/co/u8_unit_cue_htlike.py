"""Plan P25 U8 (pre-registered 07:55Z): inside the Haghia-Triada-like Linear B documents of U7 (3+ words, half or more of
word uses followed directly by a number), entries followed by exactly 1 vs by a larger number: persons (wide key) vs
classed non-persons, per site; Fisher exact one-sided (persons more often 1). Power-limited; counts reported whatever
the p. U12 (added 08:01Z): the same counts split by a crude list-type rule (no logogram anywhere = head-count,
any logogram = amount). Writes data/u8_unit_cue_htlike.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, sys
sys.path.insert(0, ROOT + "/analysis"); import aegean
from scipy.stats import fisher_exact
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = GOLD if _os.environ.get("HANDONLY") else {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}   # P27 W3: HANDONLY=1 uses the hand key alone
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
out = {}
for site in ("KN", "PY"):
    t = {"person": [0, 0], "other": [0, 0]}; ty = {"headcount": {"person": [0, 0], "other": [0, 0]}, "amount": {"person": [0, 0], "other": [0, 0]}}   # U12
    for d in aegean.load("damos"):
        if d.id[:2] != site: continue
        T = [x for x in d.tokens if x.kind.value != "separator"]; wi = [i for i, x in enumerate(T) if x.kind.value == "word"]
        if not (len(wi) >= 3 and sum(1 for i in wi if i + 1 < len(T) and T[i + 1].kind.value == "numeral") >= len(wi) / 2): continue
        for i in wi:
            x = T[i]
            if i + 1 < len(T) and T[i + 1].kind.value == "numeral" and clean(x.text) and x.text in GOLD:
                k = "person" if GOLD[x.text] == "person" else "other"; t[k][0 if T[i + 1].text == "1" else 1] += 1
                ty["amount" if any(y.kind.value == "logogram" for y in T) else "headcount"][k][0 if T[i + 1].text == "1" else 1] += 1
    p = fisher_exact([t["person"], t["other"]], alternative="greater").pvalue
    out[site] = dict(person_one_vs_more=t["person"], other_one_vs_more=t["other"], p=round(float(p), 4), by_list_type_U12=ty); print(site, out[site])
out["same_direction"] = all((r["person_one_vs_more"][0] / max(1, sum(r["person_one_vs_more"]))) > (r["other_one_vs_more"][0] / max(1, sum(r["other_one_vs_more"]))) for r in [out["KN"], out["PY"]])
print(out["same_direction"]); json.dump(out, open(ROOT + "/data/" + ("w3_u8_handkey" if _os.environ.get("HANDONLY") else "u8_unit_cue_htlike") + ".json", "w"), indent=1)
