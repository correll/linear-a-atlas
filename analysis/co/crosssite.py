"""Plan P1, place factor: are words found at more than one site less often personal names? Linear B: words at both
Knossos and Pylos against words at only one, by kind, on the hand key (lb_gold.py); the format-derived key is all
Knossos names and would make the contrast trivial, so it is reported separately. Linear A: the word types found at
2+ sites and what the evidence store says about them. Writes data/crosssite.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, sys
import aegean
from scipy.stats import fisher_exact
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
sites = collections.defaultdict(set)
for d in aegean.load("damos"):
    if d.id[:2] in ("KN", "PY"):
        for t in d.tokens:
            if t.kind.value == "word" and "-" in t.text: sites[t.text].add(d.id[:2])
out = {}
def contrast(K, kinds, label):
    both = [w for w in K if len(sites[w]) == 2]; one = [w for w in K if len(sites[w]) == 1]
    a = sum(K[w] in kinds for w in both); b = sum(K[w] in kinds for w in one)
    out[label] = dict(cross_site=f"{a} of {len(both)}", one_site=f"{b} of {len(one)}", share_cross=round(a / max(len(both), 1), 3), share_one=round(b / max(len(one), 1), 3),
                      p=float(fisher_exact([[a, len(both) - a], [b, len(one) - b]], alternative="less")[1]),
                      kinds_cross=dict(collections.Counter(K[w] for w in both)), kinds_one=dict(collections.Counter(K[w] for w in one)))
    print(label, {k: v for k, v in out[label].items()})
contrast(GOLD, {"person"}, "Linear B hand key: persons"); contrast(GOLD, {"person", "place"}, "Linear B hand key: persons or places")
K2 = dict(SERIES_GOLD); K2.update(GOLD); contrast(K2, {"person"}, "Linear B hand + format key: persons")
ev = json.load(open(ROOT + "/data/evidence.json"))["ledger"]; sa = collections.defaultdict(set)
for d in aegean.load("lineara"):
    for t in d.tokens:
        if t.kind.value == "word" and "-" in t.text: sa[t.text].add(d.meta.site)
cross = sorted(w for w in sa if len(sa[w]) >= 2)
out["Linear A cross-site words"] = {w: dict(sites=sorted(sa[w]), kind=ev.get(w, {}).get("kind"), posterior=ev.get(w, {}).get("posterior")) for w in cross}
print(len(cross), collections.Counter(ev.get(w, {}).get("kind") for w in cross))
json.dump(out, open(ROOT + "/data/crosssite.json", "w"), indent=1, ensure_ascii=False)
