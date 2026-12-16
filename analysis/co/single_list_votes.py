"""Residual risk from the lexicon review (9 Dec): a goods or term word that stands, once, inside a list of names (as
KI-KI-NA after NI on HT 88). Linear B test: take every key word that is NOT a name (goods, qualifier, function,
transaction, religious; k5 'other'/'transaction'/'religious') and every name (person, title, place), and pretend it
was seen in ONE list only: for each list it stands in, the neighbour votes from that list alone (55 random anchors per
draw, as in second_evidence.py). Reported: the share of such one-list cases whose winning vote is 'name' (person or
place), for non-names (the false-name rate) and for names (the hit rate), by vote strength. Writes
data/single_list_votes.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, random, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from second_evidence import NAME, LR, GOLD, SERIES_GOLD, strength
from lb_gold_series import RARE_OTHER
NDRAW = int(_os.environ.get("NDRAW", 100))
import known_noise as KN_; NOISY = not __import__("os").environ.get("CLEANKNOWN")   # Z352: known words as uncertain as Linear A's
K = {w: LR.k5(k) for w, k in {**({} if _os.environ.get('HANDONLY') else SERIES_GOLD), **({} if _os.environ.get('HANDONLY') else RARE_OTHER), **GOLD}.items()}   # HANDONLY=1 hand key
D = LR.lists("damos", lambda i: i[:2] in ("KN", "PY")); present = sorted({w for E in D for w in E if w in K})
R = collections.defaultdict(lambda: [0, 0])
for s in range(NDRAW):
    anc = {w: K[w] for w in random.Random(s).sample(present, 55)}; anc = KN_.noisy(anc, {w: K[w] for w in present}, s, also_person=()) if NOISY else anc
    for E in D:
        for i, w in enumerate(E):
            if w not in K or w in KN_.drawn(anc): continue
            L = [anc[v] for j, v in enumerate(E) if j != i and v != w and v in anc and anc[v] != "transaction"]
            if not L: continue
            top, st = strength(L); grp = "name" if K[w] in NAME else "non-name"
            R[(grp, st)][0] += top in NAME; R[(grp, st)][1] += 1
out = {f"{g} | {st}": dict(cases=n, voted_name=round(a / n, 3)) for (g, st), (a, n) in sorted(R.items())}
for g in ("name", "non-name"):
    a = sum(v[0] for (gg, _), v in R.items() if gg == g); n = sum(v[1] for (gg, _), v in R.items() if gg == g); out[f"{g} | all"] = dict(cases=n, voted_name=round(a / n, 3))
# P(name | the one list votes 'name'), Linear B base rates of list occurrences; used by evidence.py for words seen 1-2 times
out["p_name_given_vote"] = {}
for st in sorted({st for (_, st) in R}):
    a = R.get(("name", st)); b = R.get(("non-name", st))
    if a and b and a[0] + b[0] >= 10: out["p_name_given_vote"][st] = round(a[0] / (a[0] + b[0]), 3)
print(json.dumps(out, indent=0)); json.dump(out, open(ROOT + "/data/single_list_votes" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1)
