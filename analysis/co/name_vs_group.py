"""Plan P1, finer class inside 'person': a personal name or a designation (a title, an occupational or recipient group)?
Features per word, from its uses: share followed directly by a goods sign; median quantity; number of tablets; share of
uses at the start of a document. Linear B (Knossos + Pylos, hand key): persons against titles. A one-rule classifier per
feature, leave-one-out; then the best rule on Linear A, checked on Linear A's own words: names = anchors matched to
Linear B names; designations = words published as groups or recipients or grain-linked (SA-RA2, DI-NA-U, MA-I-MI,
KU-NI-SU, DA-ME, QE-RA2-U, KI-KI-NA, U-TI, A-DU). Writes data/name_vs_group.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re, sys, statistics
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD; from anchors import anchors
def feats(corpus, keep):
    S = collections.defaultdict(lambda: dict(n=0, logo=0, q=[], tabs=set(), first=0))
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        tab = re.sub(r"[a-e]$", "", d.id.split("+")[0]); T = [t for t in d.tokens if t.kind.value != "separator"]
        W = [i for i, t in enumerate(T) if t.kind.value == "word"]
        for i in W:
            t = T[i]
            if "-" not in t.text: continue
            s = S[t.text]; s["n"] += 1; s["tabs"].add(tab); s["first"] += i == W[0]
            j = i + 1
            if j < len(T) and T[j].kind.value == "logogram": s["logo"] += 1; j += 1
            if j < len(T) and T[j].kind.value == "numeral" and T[j].text.isdigit(): s["q"].append(int(T[j].text))
    return {w: dict(goods_after=s["logo"] / s["n"], median_q=statistics.median(s["q"]) if s["q"] else 0, tablets=len(s["tabs"]), first=s["first"] / s["n"], n=s["n"]) for w, s in S.items()}
FN = ["goods_after", "median_q", "tablets", "first"]
def best_rules(F, pos, neg):
    """for each feature: threshold and direction with the best balanced accuracy (in-sample), and its leave-one-out value"""
    out = {}
    for f in FN:
        xs = [(F[w][f], 1) for w in pos] + [(F[w][f], 0) for w in neg]
        def fit(data):
            best = (0, None, None)
            for th in sorted({x for x, _ in data}):
                for sign in (1, -1):
                    tp = sum(1 for x, y in data if y == 1 and (x >= th if sign == 1 else x < th)); tn = sum(1 for x, y in data if y == 0 and not (x >= th if sign == 1 else x < th))
                    ba = (tp / max(sum(y for _, y in data), 1) + tn / max(sum(1 - y for _, y in data), 1)) / 2
                    if ba > best[0]: best = (ba, th, sign)
            return best
        ba, th, sign = fit(xs); hits = [0, 0, 0, 0]
        for i, (x, y) in enumerate(xs):
            _, t2, s2 = fit(xs[:i] + xs[i + 1:]); pred = (x >= t2) if s2 == 1 else (x < t2)
            hits[y * 2 + int(pred == bool(y))] += 1
        loo = ((hits[3] / max(hits[2] + hits[3], 1)) + (hits[1] / max(hits[0] + hits[1], 1))) / 2
        out[f] = dict(threshold=th, designation_if="at or above" if sign == 1 else "below", balanced_accuracy=round(ba, 3), leave_one_out=round(loo, 3))
    return out
if __name__ == "__main__":
    FB = feats("damos", lambda i: i[:2] in ("KN", "PY"))
    P = [w for w, k in GOLD.items() if k == "person" and w in FB]; T = [w for w, k in GOLD.items() if k == "title" and w in FB]
    rb = best_rules(FB, T, P); out = {"Linear B": dict(persons=len(P), titles=len(T), rules=rb)}
    for f, r in rb.items(): print("LB", f, r)
    FA = feats("lineara", lambda i: True)
    names = [w for w, (k, s) in anchors().items() if k == "person" and w in FA]
    desig = [w for w in ["SA-RA₂", "DI-NA-U", "MA-I-MI", "KU-NI-SU", "DA-ME", "QE-RA₂-U", "KI-KI-NA", "U-TI", "A-DU"] if w in FA]
    out["Linear A check"] = {}
    for f, r in rb.items():
        pred = lambda w: (FA[w][f] >= r["threshold"]) if r["designation_if"] == "at or above" else (FA[w][f] < r["threshold"])
        a = sum(pred(w) for w in desig); b = sum(not pred(w) for w in names)
        out["Linear A check"][f] = dict(designations_right=f"{a} of {len(desig)}", names_right=f"{b} of {len(names)}", balanced=round((a / len(desig) + b / len(names)) / 2, 3))
        print("LA", f, out["Linear A check"][f])
    out["Linear A features"] = {w: FA[w] for w in names + desig}
    json.dump(out, open(ROOT + "/data/name_vs_group.json", "w"), indent=1, ensure_ascii=False)
