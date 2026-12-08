"""Blind test of 'assign meanings, score the corpus, improve by local search' (owner's proposal, 8 Dec), at the
level of word kinds. Steps:
  1. Usage profile of every word in a corpus (what follows it, where it stands, the size of its numbers).
     Profiles are standardised within each corpus, so Greek and Minoan archives can be compared.
  2. Kind prototypes learned on a reference archive whose meanings are known (Linear B gold kinds, lb_gold.py).
  3. Words of a target archive get the nearest kind (no labels from the target), then local search improves a
     corpus score: profile fit + how well the sequence of kinds on each document matches the reference
     archive's kind-to-kind transitions (iterated conditional modes, 20 sweeps).
  4. Recovery is checked against the target's own answer key, against predictions shuffled among the
     scored words (10,000 draws).
Blind runs: Pylos -> Knossos and Knossos -> Pylos, targets cut to Linear A's number of documents (20 draws each).
Then Linear B -> Linear A, scored on the 42 Linear A words with outside labels (roles3).
Writes data/meaning_search.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, math, random, collections, re, sys
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
KINDS = sorted(set(GOLD.values()))
FR = {"¹⁄₂": .5, "¹⁄₄": .25, "¹⁄₃": 1 / 3, "¹⁄₈": .125, "³⁄₄": .75}
def docs_of(corpus, keep=lambda i: True):
    out = []
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value not in ("separator",)]
        out.append((d.id, T))
    return out
def ok(w): return "-" in w and not any(ch in w for ch in "[]?⌞⌟̣")
def profiles(D):
    """per word: list of occurrence features; per document: sequence of words (for transitions)"""
    occ = collections.defaultdict(list); seqs = []
    for i_d, T in D:
        W = [i for i, t in enumerate(T) if t.kind.value == "word"]
        def isq(i):
            a = T[i + 1] if i + 1 < len(T) else None; b = T[i + 2] if i + 2 < len(T) else None
            return a is not None and (a.kind.value == "numeral" or (a.kind.value == "logogram" and b is not None and b.kind.value == "numeral"))
        NUMW = [i for i in W if isq(i)]
        seq = []
        for j, i in enumerate(W):
            w = T[i].text
            nx = T[i + 1] if i + 1 < len(T) else None; nx2 = T[i + 2] if i + 2 < len(T) else None
            qty = nx is not None and (nx.kind.value == "numeral" or (nx.kind.value == "logogram" and nx2 is not None and nx2.kind.value == "numeral"))
            num = None
            if qty:
                t = nx if nx.kind.value == "numeral" else nx2
                num = int(t.text) if t.text.isdigit() else FR.get(t.text)
            prev_word = j > 0 and W[j - 1] == i - 1
            next_word = nx is not None and nx.kind.value == "word"
            if ok(w):
                occ[w].append((qty, nx is not None and nx.kind.value == "logogram", j == 0, j == len(W) - 1, num, prev_word, next_word, i_d,
                               bool(NUMW) and i == NUMW[-1] and len(NUMW) >= 3, len(NUMW) >= 3))
            seq.append(w if ok(w) else None)
        seqs.append(seq)
    return occ, seqs
def feats(L, w):
    n = len(L); nums = [x[4] for x in L if x[4] is not None]
    return [sum(x[0] for x in L) / n, sum(x[1] for x in L) / n, sum(x[2] for x in L) / n, sum(x[3] for x in L) / n,
            (sum(v == 1 for v in nums) / len(nums)) if nums else 0.0, math.log1p(np.median(nums)) if nums else 0.0,
            sum(x[5] for x in L) / n, sum(x[6] for x in L) / n, len({x[7] for x in L}) / n, min(w.count("-") + 1, 6) / 6,
            sum(x[8] for x in L) / n, sum(x[9] for x in L) / n]
def table(occ, minuse=2):
    W = sorted(w for w, L in occ.items() if len(L) >= minuse)
    X = np.array([feats(occ[w], w) for w in W]); X = (X - X.mean(0)) / (X.std(0) + 1e-9)    # standardised within the corpus
    return W, X
def learn(ref_docs, gold):
    occ, seqs = profiles(ref_docs); W, X = table(occ)
    idx = {w: i for i, w in enumerate(W)}
    mu, var = {}, {}
    for k in KINDS:
        rows = [idx[w] for w in W if gold.get(w) == k]
        if len(rows) >= 2: mu[k] = X[rows].mean(0); var[k] = X[rows].var(0) + 0.3
    T = collections.defaultdict(collections.Counter)
    for s in seqs:
        ks = ["<s>"] + [gold.get(w, "?") if w else "?" for w in s] + ["</s>"]
        for a, b in zip(ks, ks[1:]):
            if a != "?" and b != "?": T[a][b] += 1
    return mu, var, T
def logem(x, k, mu, var): return float(-0.5 * np.sum((x - mu[k]) ** 2 / var[k] + np.log(var[k])))
def logtr(a, b, T, ks):
    c = T.get(a, {}); n = sum(c.values()); return math.log((c.get(b, 0) + 0.5) / (n + 0.5 * (len(ks) + 1)))
def assign(tgt_docs, mu, var, T, lam=1.0, sweeps=20):
    occ, seqs = profiles(tgt_docs); W, X = table(occ); idx = {w: i for i, w in enumerate(W)}
    ks = [k for k in KINDS if k in mu]
    E = {w: {k: logem(X[idx[w]], k, mu, var) for k in ks} for w in W}
    lab = {w: max(ks, key=lambda k: E[w][k]) for w in W}; init = dict(lab)
    where = collections.defaultdict(list)
    for si, s in enumerate(seqs):
        for j, w in enumerate(s):
            if w in idx: where[w].append((si, j))
    def ctx(w, k):
        tot = 0.0
        for si, j in where[w]:
            s = seqs[si]
            a = "<s>" if j == 0 else (lab.get(s[j - 1]) if s[j - 1] in lab else None)
            b = "</s>" if j == len(s) - 1 else (lab.get(s[j + 1]) if s[j + 1] in lab else None)
            if a: tot += logtr(a, k, T, ks)
            if b: tot += logtr(k, b, T, ks)
        return tot / max(len(where[w]), 1)
    for _ in range(sweeps):
        changed = 0
        for w in W:
            best = max(ks, key=lambda k: E[w][k] + lam * ctx(w, k))
            if best != lab[w]: lab[w] = best; changed += 1
        if not changed: break
    return init, lab
def score(pred, gold, rng, n=10000):
    S = [w for w in pred if w in gold]
    if not S: return None
    acc = float(np.mean([pred[w] == gold[w] for w in S])); P = [pred[w] for w in S]; G = [gold[w] for w in S]; nl = np.empty(n)
    for i in range(n): rng.shuffle(P); nl[i] = np.mean([a == b for a, b in zip(P, G)])
    return dict(words=len(S), accuracy=round(acc, 3), shuffled=round(float(nl.mean()), 3), p=float(((nl >= acc).sum() + 1) / (n + 1)))
COARSE = {"person": "person", "title": "person", "place": "place", "goods": "goods", "transaction": "transaction",
          "function": "other", "qualifier": "other", "religious": "religious"}
def coarse(d): return {w: COARSE.get(k, k) for w, k in d.items()}
rng = random.Random(8)
LA_DOCS = docs_of("lineara"); NLA = len(LA_DOCS)
KN = docs_of("damos", lambda i: i[:2] == "KN"); PY = docs_of("damos", lambda i: i[:2] == "PY")
out = {"kinds": KINDS}
for name, ref, tgt in (("Pylos -> Knossos", PY, KN), ("Knossos -> Pylos", KN, PY)):
    mu, var, T = learn(ref, GOLD); R0, R1, RC = [], [], []
    for s in range(20):
        sub = random.Random(500 + s).sample(tgt, min(NLA, len(tgt)))
        a, b = assign(sub, mu, var, T)
        r0, r1 = score(a, GOLD, rng, 2000), score(b, GOLD, rng, 2000); rc = score(coarse(b), coarse(GOLD), rng, 2000)
        if r0 and r1: R0.append(r0); R1.append(r1); RC.append(rc)
    out[name] = dict(draws=len(R0), words=float(np.median([r["words"] for r in R0])),
                     nearest_prototype=float(np.median([r["accuracy"] for r in R0])), after_search=float(np.median([r["accuracy"] for r in R1])),
                     shuffled=float(np.median([r["shuffled"] for r in R1])), significant_after_search=sum(r["p"] < 0.05 for r in R1),
                     coarse_after_search=float(np.median([r["accuracy"] for r in RC])), coarse_shuffled=float(np.median([r["shuffled"] for r in RC])),
                     coarse_significant=sum(r["p"] < 0.05 for r in RC))
    print(name, out[name])
# Linear B -> Linear A, judged on outside labels
mu, var, T = learn(KN + PY, GOLD)
a, b = assign(LA_DOCS, mu, var, T)
LAB = json.load(open(ROOT + "/data/roles3.json"))["labelled"]
out["Linear B -> Linear A"] = dict(nearest_prototype=score(a, LAB, rng), after_search=score(b, LAB, rng), coarse_after_search=score(coarse(b), LAB, rng),
                                   predicted=collections.Counter(b.values()), labelled_predictions={w: b.get(w) for w in LAB})
print("LB -> LA", out["Linear B -> Linear A"]["nearest_prototype"], out["Linear B -> Linear A"]["after_search"], out["Linear B -> Linear A"]["predicted"])
print({w: (LAB[w], b.get(w)) for w in LAB if w in b})
json.dump(out, open(ROOT + "/data/meaning_search.json", "w"), indent=1, ensure_ascii=False, default=dict)
