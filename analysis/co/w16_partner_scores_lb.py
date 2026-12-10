"""Plan P27 W16 (pre-registered 10:25Z): score the Linear B partners of the crib persons (data/w15_crib_partner_classes.json)
by where they stand in Linear B: slot features per occurrence (next token kind, previous token kind, first word), naive-
Bayes log-likelihood ratio person vs non-person learned on the HAND key only (both sites pooled, add-one), mean per use.
Reliability: hand-key leave-one-word-out AUC of the same score (W2 found about 0.6 by site). Report only.
Writes data/w16_partner_scores_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, math, collections, sys
sys.path.insert(0, ROOT + "/analysis"); import aegean
from lb_gold import GOLD
def kind(t): return "num" if t.kind.value == "numeral" else "logo" if t.kind.value == "logogram" else "word" if t.kind.value == "word" else "other"
O = collections.defaultdict(list)
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    T = [x for x in d.tokens if x.kind.value != "separator"]; first = True
    for i, x in enumerate(T):
        if x.kind.value != "word": continue
        if not re.search(r"[\[\]̣?]", x.text): O[x.text].append(("n:" + (kind(T[i + 1]) if i + 1 < len(T) else "end"), "p:" + (kind(T[i - 1]) if i else "start"), "f:" + str(first)))
        first = False
lab = {w: GOLD[w] == "person" for w in O if w in GOLD}
def fit(excl=None):
    c = {True: collections.Counter(), False: collections.Counter()}
    for w, y in lab.items():
        if w == excl: continue
        for fs in O[w]: c[y].update(fs)
    V = len(set(c[True]) | set(c[False])) + 1; t = {y: sum(c[y].values()) for y in c}
    return lambda w: sum(math.log((c[True][f] + 1) / (t[True] + V)) - math.log((c[False][f] + 1) / (t[False] + V)) for fs in O[w] for f in fs) / len(O[w])
sc_loo = {w: fit(w)(w) for w in lab}
pos = [sc_loo[w] for w in lab if lab[w]]; neg = [sc_loo[w] for w in lab if not lab[w]]
auc = sum(1 if a > b else 0.5 if a == b else 0 for a in pos for b in neg) / (len(pos) * len(neg))
sc = fit(); P = json.load(open(ROOT + "/data/w15_crib_partner_classes.json"))
rows = {}
for la, d in P.items():
    for lb, k in d.items():
        rows[f"{la} ~ {lb}"] = dict(linear_b_class=k, uses=len(O.get(lb, [])), score=round(sc(lb), 3) if O.get(lb) else None)
persons_median = sorted(sc(w) for w in lab if lab[w])[len(pos) // 2]; non_median = sorted(sc(w) for w in lab if not lab[w])[len(neg) // 2]
out = dict(hand_key_loo_auc=round(auc, 3), hand_key_persons=len(pos), hand_key_nonpersons=len(neg), median_score_persons=round(persons_median, 3), median_score_nonpersons=round(non_median, 3),
           partners=dict(sorted(rows.items(), key=lambda kv: -(kv[1]["score"] if kv[1]["score"] is not None else -9))))
print(json.dumps({k: v for k, v in out.items() if k != "partners"})); [print(k, v) for k, v in out["partners"].items()]
json.dump(out, open(ROOT + "/data/w16_partner_scores_lb.json", "w"), indent=1, ensure_ascii=False)
