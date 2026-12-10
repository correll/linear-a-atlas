"""Plan S10b (pre-registered 11:36Z): G5's leave-one-anchor-out (co/factors.py, m = 10, hand key, offering objects
excluded) with each held-out anchor's spread bin; hit rate of 0.8+ calls on 1-document vs 2+-document anchors.
Writes data/s10b_anchor_calibration_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean, factors as F
from lb_gold import GOLD
from anchors import anchors
lb_docs = [d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")]
FB = F.extract(lb_docs, lambda i: i[:2], lambda i: " Z" in i)
gold = {w: F.MAP_LB[k] for w, k in GOLD.items() if k in F.MAP_LB}
OB = {o["id"]: str(o.get("object", "")) for o in json.load(open(ROOT + "/data/objects.json"))}
ADM = ("Tablet", "Nodule", "Roundel", "Sealing", "Lames", "3-sided bar", "4-sided bar", "Label")
la_docs = [d for d in aegean.load("lineara") if OB.get(d.id, "").startswith(ADM)]
O = {o["id"]: o["site"] for o in json.load(open(ROOT + "/data/objects.json"))}
FA = F.extract(la_docs, lambda i: O.get(i, re.match(r"[A-Z]+", i).group(0)), lambda i: re.search(r"[A-Z]Z[a-g]", i) is not None)
anc = {w: k for w, (k, s) in anchors().items() if w in FA}
values = {f: sorted({F_[w][f] for F_ in (FA, FB) for w in F_}) for f in F.FACTORS}
T_lb, n_lb = F.table(FB, gold); rows = []
for w, k in anc.items():
    rest = {x: y for x, y in anc.items() if x != w}; T_la, n_la = F.table(FA, rest); P = F.probs(T_lb, n_lb, T_la, n_la, 10, values)
    nn = collections.Counter(rest.values()); prior = {kk: (nn[kk] + 1) / (len(rest) + len(F.KINDS)) for kk in F.KINDS}
    po = F.posterior(FA[w], P, prior); b = max(po, key=po.get); rows.append((w, FA[w]["spread"], k, b, round(po[b], 3)))
def rate(R):
    hi = [r for r in R if r[4] >= 0.8]
    return dict(anchors=len(R), at_80=len(hi), right_at_80=round(sum(r[2] == r[3] for r in hi) / len(hi), 3) if hi else None, accuracy_all=round(sum(r[2] == r[3] for r in R) / len(R), 3) if R else None)
out = dict(one_document=rate([r for r in rows if r[1] == "1"]), two_plus=rate([r for r in rows if r[1] != "1"]), all=rate(rows),
           majority=round(max(collections.Counter(anc.values()).values()) / len(anc), 3), rows=rows)
print(json.dumps({k: v for k, v in out.items() if k != "rows"})); json.dump(out, open(ROOT + "/data/s10b_anchor_calibration_la.json", "w"), indent=1, ensure_ascii=False)
