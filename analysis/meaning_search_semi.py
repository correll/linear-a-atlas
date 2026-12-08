"""Meaning search, step 2: combine Linear A's own outside labels with Linear B prototypes. For each Linear A word
with an outside label (left out in turn), kinds are scored by (a) nearest centroid of the other labelled Linear A
words for person, place, transaction and religious, and (b) Linear B prototypes for the kinds Linear A has no labels
for (title, goods, qualifier, function). Then local search on kind sequences (Linear B transitions, coarse kinds).
Leave-one-out accuracy against predictions shuffled (10,000). Compared with roles3 (Linear A labels only)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, sys, collections
import numpy as np
src = open(ROOT + "/analysis/meaning_search.py").read(); exec(src[:src.index("rng = random.Random(8)")])
COARSE = {"person": "person", "title": "person", "place": "place", "goods": "goods", "transaction": "transaction", "function": "other", "qualifier": "other", "religious": "religious"}
LAB = json.load(open(ROOT + "/data/roles3.json"))["labelled"]
LA = docs_of("lineara"); occ, seqs = profiles(LA)
W = sorted(w for w, L in occ.items() if len(L) >= 1); X = np.array([feats(occ[w], w) for w in W]); X = (X - X.mean(0)) / (X.std(0) + 1e-9)
idx = {w: i for i, w in enumerate(W)}
mu_b, var_b, T = learn(KN + PY if False else docs_of("damos", lambda i: i[:2] in ("KN", "PY")), GOLD)
L = [w for w in LAB if w in idx]
def predict(train, use_lb=True, search=True, lam=1.0):
    mu, var = {}, {}
    for k in ("person", "place", "transaction", "religious"):
        rows = [idx[w] for w in train if LAB[w] == k]
        if len(rows) >= 2: mu[k] = X[rows].mean(0); var[k] = X[rows].var(0) + 0.3
    if use_lb:
        for k in ("title", "goods", "qualifier", "function"): mu[k], var[k] = mu_b[k], var_b[k]
    ks = list(mu)
    E = {w: {k: logem(X[idx[w]], k, mu, var) for k in ks} for w in W}
    lab = {w: max(ks, key=lambda k: E[w][k]) for w in W}
    for w in train: lab[w] = LAB[w]                           # known labels fixed
    if search:
        TC = collections.defaultdict(collections.Counter)          # Linear B transitions on coarse kinds
        for a, c in T.items():
            for b, n in c.items(): TC[COARSE.get(a, a)][COARSE.get(b, b)] += n
        where = collections.defaultdict(list)
        for si, s in enumerate(seqs):
            for j, w in enumerate(s):
                if w in idx: where[w].append((si, j))
        def ctx(w, k):
            tot = 0.0; kc = COARSE.get(k, k)
            for si, j in where[w]:
                s = seqs[si]
                a = "<s>" if j == 0 else (COARSE.get(lab.get(s[j - 1]), None) if s[j - 1] in lab else None)
                b = "</s>" if j == len(s) - 1 else (COARSE.get(lab.get(s[j + 1]), None) if s[j + 1] in lab else None)
                if a: tot += logtr(a, kc, TC, ks)
                if b: tot += logtr(kc, b, TC, ks)
            return tot / max(len(where[w]), 1)
        free = [w for w in W if w not in train]
        for _ in range(10):
            ch = 0
            for w in free:
                b = max(ks, key=lambda k: E[w][k] + lam * ctx(w, k))
                if b != lab[w]: lab[w] = b; ch += 1
            if not ch: break
    return lab
rng = random.Random(4); res = {}
for name, kw in (("Linear A labels only", dict(use_lb=False, search=False)), ("+ Linear B prototypes", dict(use_lb=True, search=False)),
                 ("+ Linear B prototypes + local search", dict(use_lb=True, search=True))):
    pred = {}
    for w in L:
        pred[w] = predict([x for x in L if x != w], **kw)[w]
    acc = float(np.mean([pred[w] == LAB[w] for w in L])); P = [pred[w] for w in L]; G = [LAB[w] for w in L]; nl = np.empty(10000)
    for i in range(10000): rng.shuffle(P); nl[i] = np.mean([a == b for a, b in zip(P, G)])
    res[name] = dict(words=len(L), accuracy=round(acc, 3), shuffled=round(float(nl.mean()), 3), p=float(((nl >= acc).sum() + 1) / 10001), wrong={w: (LAB[w], pred[w]) for w in L if pred[w] != LAB[w]})
    print(name, {k: v for k, v in res[name].items() if k != "wrong"}); print("   wrong:", res[name]["wrong"])
json.dump(res, open(ROOT + "/data/meaning_search_semi.json", "w"), indent=1, ensure_ascii=False)
