"""Local search on the per-artifact score (owner's proposal): change the kind of one word at a time whenever that
raises the global score (power mean, exponent -2, of the per-document slot-fit scores of doc_score.py v2, documents
with MINW+ words). Labelled words stay fixed; P(slot | kind) is learned from the labelled words only.
Blind Greek test: slot fit learned from Pylos gold kinds; Knossos words start from random kinds (or from the
commonest kind) and the search runs; recovery is checked against Knossos gold. Linear A: each outside-labelled word
is hidden in turn (slot fit re-learned without it), the search runs from the usage model's kinds, and the hidden
word's final kind is compared with its label. Writes data/score_search.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections, sys, math
import numpy as np
sys.path.insert(0, ROOT + "/analysis")
import doc_score as DS
from lb_gold import GOLD
MINW = 4
def prepare(D, minw):
    """per document: list of (word, slot); index of documents per word"""
    docs = []
    for i, T, vot in D:
        if sum(t.kind.value == "word" for t in T) < minw: continue
        docs.append(DS.slots(T, vot))
    where = collections.defaultdict(set)
    for j, d in enumerate(docs):
        for w, _ in d: where[w].add(j)
    return docs, where
def doc_s(d, kind, P, Ps):
    v = [math.log2(P[kind[w]][s] / Ps[s]) for w, s in d if w in kind and kind[w] in P and s in Ps]
    if len(v) < 2: return None
    m = float(np.mean(v)); return 2 ** m / (1 + 2 ** m)
def gscore(S):
    v = np.array([s for s in S if s is not None]); return float(np.mean(v ** -2) ** -0.5) if len(v) else 0.0
def search(docs, where, kind, free, ks, P, Ps, sweeps=8, rng=None):
    S = [doc_s(d, kind, P, Ps) for d in docs]; cur = gscore(S)
    order = list(free)
    for _ in range(sweeps):
        ch = 0
        if rng: rng.shuffle(order)
        for w in order:
            best_k, best = kind.get(w), cur
            for k in ks:
                if k == kind.get(w): continue
                old = kind.get(w); kind[w] = k
                S2 = list(S)
                for j in where[w]: S2[j] = doc_s(docs[j], kind, P, Ps)
                g = gscore(S2)
                if g > best + 1e-12: best, best_k = g, k
                if old is None: del kind[w]
                else: kind[w] = old
            if best_k != kind.get(w):
                kind[w] = best_k
                for j in where[w]: S[j] = doc_s(docs[j], kind, P, Ps)
                cur = best; ch += 1
        if not ch: break
    return kind, cur
out = {}
rng = random.Random(3)
# ---- blind Greek: slot fit from Pylos gold, search on Knossos
PY = DS.docs("damos", lambda i: i[:2] == "PY"); KN = DS.docs("damos", lambda i: i[:2] == "KN")
P, Ps = DS.learn_slots(PY, GOLD); ks = list(P)
docs, where = prepare(KN, MINW)
kn_words = sorted(w for w in where if w in GOLD)
for start in ("random kinds", "commonest kind"):
    accs = []
    for r in range(5):
        kind = {w: (rng.choice(ks) if start == "random kinds" else collections.Counter(GOLD.values()).most_common(1)[0][0]) for w in kn_words}
        a0 = np.mean([kind[w] == GOLD[w] for w in kn_words])
        kind, g = search(docs, where, kind, kn_words, ks, P, Ps, rng=random.Random(r))
        accs.append((float(a0), float(np.mean([kind[w] == GOLD[w] for w in kn_words])), g))
    gg = gscore([doc_s(d, {w: GOLD[w] for w in kn_words}, P, Ps) for d in docs])
    out[f"Pylos -> Knossos, start from {start}"] = dict(words=len(kn_words), start_accuracy=round(float(np.mean([a[0] for a in accs])), 3),
        after_search=round(float(np.mean([a[1] for a in accs])), 3), score_after=round(float(np.mean([a[2] for a in accs])), 3), score_of_gold_kinds=round(gg, 3))
    print(start, out[f"Pylos -> Knossos, start from {start}"])
# ---- Linear A, leave one labelled word out
LAB = json.load(open(ROOT + "/data/roles3.json"))["labelled"]
lex = json.load(open(ROOT + "/data/combined_kinds.json"))["lexicon"]
DA = DS.docs("lineara"); docsA, whereA = prepare(DA, MINW)
base = {w: k for w, k in lex.items() if k != "unknown"}
hits, n, rows = 0, 0, {}
for w in sorted(LAB):
    if w not in whereA: continue
    lab = {v: k for v, k in LAB.items() if v != w}
    P, Ps = DS.learn_slots(DA, lab); ks = list(P)
    kind = dict(base); kind.update(lab); kind[w] = kind.get(w, "person")
    free = [v for v in whereA if v not in lab]
    kind, g = search(docsA, whereA, kind, free, ks, P, Ps, sweeps=4)
    rows[w] = (LAB[w], kind.get(w)); n += 1; hits += kind.get(w) == LAB[w]
acc = hits / n; G = [a for a, _ in rows.values()]; Pp = [b for _, b in rows.values()]; nl = []
for _ in range(10000): rng.shuffle(Pp); nl.append(np.mean([a == b for a, b in zip(G, Pp)]))
out["Linear A, leave-one-out (labelled words in documents of 4+ words)"] = dict(words=n, accuracy=round(acc, 3), shuffled=round(float(np.mean(nl)), 3),
    p=float((sum(x >= acc for x in nl) + 1) / 10001), predictions=rows)
print(out["Linear A, leave-one-out (labelled words in documents of 4+ words)"])
json.dump(out, open(ROOT + "/data/score_search.json", "w"), indent=1, ensure_ascii=False)
