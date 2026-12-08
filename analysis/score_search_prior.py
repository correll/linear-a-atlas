"""Follow-up to score_search: the slot-fit score alone can be gamed (search beats the gold kinds' score while
recovering nothing). Add an anchor the search cannot game: the usage fit of each word to its kind (Gaussian
profiles learned on the reference archive) and the kinds' expected frequencies. Objective = global slot-fit score
+ beta x mean usage log-likelihood + gamma x (minus the distance between the assigned kind mix and the reference
mix). Blind Greek test (Pylos -> Knossos at full size), start from the usage model's nearest kinds."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections, sys, math
import numpy as np
sys.path.insert(0, ROOT + "/analysis")
import doc_score as DS
from lb_gold import GOLD
src = open(ROOT + "/analysis/meaning_search.py").read(); exec(src[:src.index("rng = random.Random(8)")])
exec(open(ROOT + "/analysis/score_search.py").read().split("out = {}")[0].split("from lb_gold import GOLD")[1])
PYd = DS.docs("damos", lambda i: i[:2] == "PY"); KNd = DS.docs("damos", lambda i: i[:2] == "KN")
P, Ps = DS.learn_slots(PYd, GOLD)
mu, var, T = learn(docs_of("damos", lambda i: i[:2] == "PY"), GOLD)
ks = [k for k in P if k in mu]
occ, _ = profiles(docs_of("damos", lambda i: i[:2] == "KN")); W, X = table(occ); idx = {w: i for i, w in enumerate(W)}
docs, where = prepare(KNd, 4)
words = sorted(w for w in where if w in GOLD and w in idx)
EM = {w: {k: logem(X[idx[w]], k, mu, var) for k in ks} for w in words}
ref_mix = collections.Counter(GOLD[w] for w in GOLD); tot = sum(ref_mix.values()); ref = {k: ref_mix[k] / tot for k in ks}
def objective(kind, S, beta, gamma):
    u = np.mean([EM[w][kind[w]] for w in words]) / 10.0
    mix = collections.Counter(kind[w] for w in words); m = {k: mix[k] / len(words) for k in ks}
    d = sum(abs(m[k] - ref[k]) for k in ks)
    return gscore(S) + beta * u - gamma * d
res = {}
for beta, gamma in ((0, 0), (0.5, 0), (1, 0), (1, 1), (2, 1)):
    kind = {w: max(ks, key=lambda k: EM[w][k]) for w in words}; a0 = float(np.mean([kind[w] == GOLD[w] for w in words]))
    S = [doc_s(d, kind, P, Ps) for d in docs]; cur = objective(kind, S, beta, gamma)
    for _ in range(6):
        ch = 0
        for w in words:
            bk, bv = kind[w], cur
            for k in ks:
                if k == kind[w]: continue
                old = kind[w]; kind[w] = k; S2 = list(S)
                for j in where[w]: S2[j] = doc_s(docs[j], kind, P, Ps)
                v = objective(kind, S2, beta, gamma)
                if v > bv + 1e-12: bv, bk = v, k
                kind[w] = old
            if bk != kind[w]:
                kind[w] = bk
                for j in where[w]: S[j] = doc_s(docs[j], kind, P, Ps)
                cur = bv; ch += 1
        if not ch: break
    a1 = float(np.mean([kind[w] == GOLD[w] for w in words]))
    res[f"beta {beta}, gamma {gamma}"] = dict(words=len(words), start=round(a0, 3), after=round(a1, 3), slot_score=round(gscore(S), 3))
    print(beta, gamma, res[f"beta {beta}, gamma {gamma}"])
res["slot score of the gold kinds"] = round(gscore([doc_s(d, {w: GOLD[w] for w in words}, P, Ps) for d in docs]), 3)
print(res["slot score of the gold kinds"])
json.dump(res, open(ROOT + "/data/score_search_prior.json", "w"), indent=1)
