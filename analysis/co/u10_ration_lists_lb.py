"""Plan P25 U10 (pre-registered 07:58Z): Linear B lists that give amounts of a commodity to entries - documents with 3+
entries of the form word + commodity logogram + number (people signs VIR/MUL excluded, so heads counted are not
included). Per site: person entries (wide key) followed by 1 vs more, against other classed entries; Fisher one-sided
(persons more often 1). If persons are NOT more often 1 here, mixed numbers are what lists of amounts to persons look
like and U9 says nothing against the Linear A cribs. Writes data/u10_ration_lists_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, sys
sys.path.insert(0, ROOT + "/analysis"); import aegean
from scipy.stats import fisher_exact
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = GOLD if _os.environ.get('HANDONLY') else {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}   # P27 W8
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
out = {}
for site in ("KN", "PY"):
    t = {"person": [0, 0], "other": [0, 0]}; nd = 0
    for d in aegean.load("damos"):
        if d.id[:2] != site: continue
        T = [x for x in d.tokens if x.kind.value != "separator"]
        E = [(T[i].text, T[i + 2].text) for i in range(len(T) - 2) if T[i].kind.value == "word" and clean(T[i].text)
             and T[i + 1].kind.value == "logogram" and not re.match(r"(VIR|MUL)", T[i + 1].text) and T[i + 2].kind.value == "numeral"]
        if len(E) < 3: continue
        nd += 1
        for w, v in E:
            if w in GOLD: t["person" if GOLD[w] == "person" else "other"][0 if v == "1" else 1] += 1
    p = fisher_exact([t["person"], t["other"]], alternative="greater").pvalue
    out[site] = dict(documents=nd, person_one_vs_more=t["person"], other_one_vs_more=t["other"], p=round(float(p), 4),
                     person_share_one=round(t["person"][0] / max(1, sum(t["person"])), 3), other_share_one=round(t["other"][0] / max(1, sum(t["other"])), 3))
    print(site, out[site])
json.dump(out, open(ROOT + "/data/u10_ration_lists_lb" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1)
