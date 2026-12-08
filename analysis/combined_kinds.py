"""Meaning search, step 6: one combined score for word kinds over the whole Linear A corpus, improved by local search.
Score of a kind k for word w = usage fit (distance to the labelled words' centroid of k on the roles3 features,
which include the hard checks: quantities, position, findspot) + lam x list fit (log share of k among the current
kinds of the words in the same lists). Labelled words are fixed; all other words are updated in sweeps until
nothing changes. Evaluation: each labelled word is hidden in turn (leave-one-out), against kinds shuffled among the
labelled words (10,000); and the whole procedure on a scrambled corpus (word tokens shuffled among word slots).
Kinds: person, place, transaction, religious (the kinds with outside labels). Writes data/combined_kinds.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections, sys
import numpy as np
src = open(ROOT + "/analysis/roles3.py").read(); PRE = src[:src.index("X = [(w, k) for w, k in lab.items()")]
K = ["person", "place", "transaction", "religious"]
def build(scramble=False, seed=7):
    g = {"__name__": "x"}
    def SCR(docs):
        if not scramble: return docs
        r = random.Random(seed); ws = [t.text for d in docs for t in d.tokens if t.kind.value == "word"]; r.shuffle(ws); it = iter(ws)
        for d in docs:
            for t in d.tokens:
                if t.kind.value == "word": object.__setattr__(t, "text", next(it))
        return docs
    g["SCR"] = SCR
    exec(PRE.replace('docs = list(aegean.load("lineara"));', 'docs = SCR(list(aegean.load("lineara")));'), g)
    st, feat, lab, docs = g["st"], g["feat"], g["lab"], g["docs"]
    W = sorted(w for w in st if "-" in w); F = np.array([feat(w) for w in W]); F = (F - F.mean(0)) / (F.std(0) + 1e-9)
    idx = {w: i for i, w in enumerate(W)}
    lists = []                                                   # entry words (followed by a number) per document
    for d in docs:
        T = [t for t in d.tokens if t.kind.value != "separator"]
        E = [T[i].text for i in range(len(T) - 1) if T[i].kind.value == "word" and T[i + 1].kind.value == "numeral" and T[i].text in idx]
        if len(E) >= 2: lists.append(E)
    mates = collections.defaultdict(list)
    for E in lists:
        for w in E:
            mates[w].extend(v for v in E if v != w)
    global NUSE; NUSE = {w: st[w]["n"] for w in W}
    return W, F, idx, mates, {w: k for w, k in lab.items() if w in idx}
def solve(W, F, idx, mates, train, lam=1.0, sweeps=15, nuse=None):
    C = {k: F[[idx[w] for w, kk in train.items() if kk == k]].mean(0) for k in K if any(kk == k for kk in train.values())}
    ks = list(C)
    rel = {w: (nuse[w] / (nuse[w] + 2.0)) if nuse else 1.0 for w in W}          # a profile from 1 use is weak evidence
    U = {w: {k: -0.5 * rel[w] * float(np.sum((F[idx[w]] - C[k]) ** 2)) / F.shape[1] for k in ks} for w in W}
    cur = {w: train.get(w, max(ks, key=lambda k: U[w][k])) for w in W}
    for _ in range(sweeps):
        ch = 0
        for w in W:
            if w in train: continue
            m = [cur[v] for v in mates.get(w, []) if v not in ("KU-RO", "PO-TO-KU-RO", "KI-RO")]
            cnt = collections.Counter(m); n = len(m)
            best = max(ks, key=lambda k: U[w][k] + lam * (np.log((cnt[k] + 0.5) / (n + 0.5 * len(ks))) if n else 0.0))
            if best != cur[w]: cur[w] = best; ch += 1
        if not ch: break
    return cur
def evaluate(W, F, idx, mates, lab, lam, rng, n=10000):
    L = sorted(lab); pred = {}
    for w in L:
        pred[w] = solve(W, F, idx, mates, {v: lab[v] for v in L if v != w}, lam, nuse=NUSE)[w]
    acc = float(np.mean([pred[w] == lab[w] for w in L])); P = [pred[w] for w in L]; G = [lab[w] for w in L]; nl = np.empty(n)
    for i in range(n): rng.shuffle(P); nl[i] = np.mean([a == b for a, b in zip(P, G)])
    return dict(words=len(L), accuracy=round(acc, 3), shuffled=round(float(nl.mean()), 3), p=float(((nl >= acc).sum() + 1) / (n + 1))), pred
rng = random.Random(2); out = {}
W, F, idx, mates, lab = build()
for lam in (0.0, 0.5, 1.0, 2.0):
    r, pred = evaluate(W, F, idx, mates, lab, lam, rng); out[f"real corpus, lam {lam}"] = r; print("real", lam, r)
Ws, Fs, idxs, matess, labs = build(scramble=True)
for lam in (0.0, 1.0):
    r, _ = evaluate(Ws, Fs, idxs, matess, labs, lam, rng); out[f"scrambled corpus, lam {lam}"] = r; print("scrambled", lam, r)
W, F, idx, mates, lab = build()
full = solve(W, F, idx, mates, lab, 1.0, nuse=NUSE)
VOT = {w for w in W if F[idx[w]][6] > 0}   # standardised offering-object share above zero = found on offering objects
def evidence(w): return NUSE[w] >= 2 or bool(mates.get(w))
lex = {w: (full[w] if evidence(w) else "unknown") for w in W if w not in lab}
out["kinds, all words (lam 1)"] = dict(collections.Counter(lex.values()))
out["kinds, words with evidence (2+ uses or list mates)"] = dict(collections.Counter(v for v in lex.values() if v != "unknown"))
out["words used once on offering objects, kind left open"] = sum(1 for w in lex if lex[w] == "unknown" and w in VOT)
out["lexicon"] = lex
print(out["kinds, all words (lam 1)"]); print(out["kinds, words with evidence (2+ uses or list mates)"])
json.dump(out, open(ROOT + "/data/combined_kinds.json", "w"), indent=1, ensure_ascii=False)
