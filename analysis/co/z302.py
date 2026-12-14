"""Z302 (data/z302_key.json): Linear B gate, kinds of first entries that break the larger-first rule. PYTHONHASHSEED=0. Run with analysis/ on sys.path."""
import os, sys, json, statistics, aegean
from math import comb
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
src = open(ROOT + "/analysis/co/z298.py").read(); g = {"__name__": "z"}; exec(compile(src[:src.index("LA = lists(")], "z298", "exec"), g); entries = g["entries"]
def lists(corpus, keep):
    L = []
    for d in aegean.load(corpus):
        if not keep(d): continue
        run = []
        for e in entries(d.tokens, corpus) + [None]:
            if e is not None and (not run or run[-1][1] == e[1]): run.append(e); continue
            if len(run) >= 3 and len({x[2] for x in run}) > 1: L.append(run)
            run = [e] if e is not None else []
    return L
def fisher(a, b, c, d):   # one-sided: P(X >= a) with margins fixed; a = non-person in group 1
    n = a + b + c + d; r = a + b; k = a + c; den = comb(n, r); return sum(comb(k, x) * comb(n - k, r - x) for x in range(a, min(r, k) + 1)) / den if den else 1.0
L = lists("damos", lambda d: d.id.startswith(("KN", "PY"))); br, kp, later = [], [], []
for run in L:
    (br if run[0][2] < statistics.median(x[2] for x in run[1:]) else kp).append(run[0][0]); later += [x[0] for x in run[1:]]
def tab(ws): c = [GOLD[w] for w in ws if w in GOLD]; return sum(k != "person" for k in c), sum(k == "person" for k in c), c
a, b, cb = tab(br); c, d, ck = tab(kp); e, f, cl = tab(later)
res = dict(lists=len(L), rule_breakers=dict(n=len(br), classed=a + b, non_person=a, classes=sorted(cb), words=sorted(br)), rule_keepers=dict(n=len(kp), classed=c + d, non_person=c, classes=sorted(ck)),
           later_entries=dict(n=len(later), classed=e + f, non_person=e))
ok = a + b >= 8 and c + d >= 8
res["P1"] = dict(testable=ok, p=round(fisher(a, b, c, d), 4) if ok else None, holds=bool(ok and fisher(a, b, c, d) < 0.05))
ok2 = a + b + c + d >= 8 and e + f >= 8; p2 = fisher(a + c, b + d, e, f) if ok2 else None
res["P2"] = dict(testable=ok2, p=round(p2, 4) if ok2 else None, holds=bool(ok2 and p2 < 0.05))
_p = os.environ.get("OUT") or ROOT + "/data/z302_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
