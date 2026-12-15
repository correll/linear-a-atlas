"""Z317 (key data/z317_key.json): does the entry-slot rate transfer between Knossos and Pylos? Writes data/z317_result.json."""
import os, sys, json, collections
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from entry_slot import entrywords, NAME; from lb_gold import GOLD
res = {}
for site in ("KN", "PY"):
    keep = lambda i, site=site: i[:2] == site; M = collections.Counter()
    for m in range(2, 60):
        E, _ = entrywords("damos", keep, m)
        if not E: break
        for w in E: M[w] = m
    r = {}
    for name, lo, hi in (("5", 5, 5), ("6+", 6, 999)):
        W = sorted(w for w in M if w in GOLD and lo <= M[w] <= hi); k = sum(GOLD[w] in NAME for w in W)
        r[name] = dict(key_words=len(W), person_title_or_place=round(k / len(W), 3) if W else None)
    res[site] = r; print(site, r, flush=True)
a, b = res["KN"]["6+"], res["PY"]["6+"]; gap = round(a["person_title_or_place"] - b["person_title_or_place"], 3)
verdict = "UNDERPOWERED" if min(a["key_words"], b["key_words"]) < 15 else "TRANSFERS" if abs(gap) <= 0.10 else "FAILS" if abs(gap) > 0.20 else "PARTLY"
out = dict(test="Z317", sites=res, gap_6plus_kn_minus_py=gap, verdict=verdict); print(gap, verdict)
json.dump(out, open(os.environ.get("Z317_OUT", ROOT + "/data/z317_result.json"), "w"), indent=1)
