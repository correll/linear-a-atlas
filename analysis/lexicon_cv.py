"""A cross-validated goods lexicon: can a word's goods be guessed from one half of the documents and confirmed on
the other half? For each random half-split of the documents (faces merged), every word on 2+ training documents
gets the goods category most over-represented on its training documents (share >= 50%); the guess is then scored on
its held-out documents (share carrying that goods sign, minus that sign's base rate there). Null: the same guesses
reassigned at random among the guessed words (10,000 draws per split). Linear B (Knossos + Pylos) is the positive
control, run on random tablet subsets of Linear A's size. Writes data/lexicon_cv.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, collections, random, sys
import numpy as np, aegean
CAT = {"grain": {"GRA", "HORD", "FAR"}, "oil": {"OLE"}, "wine": {"VIN"}, "figs": {"NI"}, "olives": {"OLIV"},
       "cyperus": {"CYP"}, "people": {"VIR", "MUL"}}
CL = sorted(CAT)
N = 10000; SPLITS = 100
tab = lambda i: re.sub(r"[a-e]$", "", i.split("+")[0])
def load(corpus, keep):
    D = collections.defaultdict(lambda: [set(), set()])
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        k = tab(d.id) if corpus == "lineara" else d.id
        L = {re.split(r"[+\s:;\[]", t.text)[0] for t in d.tokens if t.kind.value == "logogram"}
        D[k][0] |= {c for c in CL if L & CAT[c]}
        D[k][1] |= {t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text and not any(ch in t.text for ch in "[]?")}
    return {k: v for k, v in D.items() if v[0]}          # documents that record goods
def run(D, rng):
    keys = sorted(D); rng.shuffle(keys); A, B = set(keys[: len(keys) // 2]), set(keys[len(keys) // 2:])
    def stats(S):
        wd = collections.defaultdict(list)
        for k in sorted(S):                  # sorted: the result must not depend on set (hash) order
            for w in sorted(D[k][1]): wd[w].append(k)
        base = {c: np.mean([c in D[k][0] for k in sorted(S)]) for c in CL}
        return wd, base
    wa, ba = stats(A); wb, bb = stats(B)
    guesses = []
    for w, ks in wa.items():
        if len(ks) < 2 or w not in wb: continue
        sh = {c: np.mean([c in D[k][0] for k in ks]) for c in CL}
        c = max(CL, key=lambda c: sh[c] / max(ba[c], 1e-9))
        if sh[c] >= 0.5: guesses.append((w, c))
    if len(guesses) < 3: return None
    M = np.array([[np.mean([c in D[k][0] for k in wb[w]]) - bb[c] for c in CL] for w, _ in guesses])   # held-out excess, every category
    g = np.array([CL.index(c) for _, c in guesses]); obs = float(M[np.arange(len(g)), g].mean())
    nr = np.random.default_rng(rng.randrange(1 << 30)); null = np.array([M[np.arange(len(g)), nr.permutation(g)].mean() for _ in range(N)])
    return dict(words=len(guesses), excess=round(obs, 3), null=round(float(null.mean()), 3), p=float(((null >= obs).sum() + 1) / (N + 1)),
                examples=[(w, c) for w, c in guesses][:12])
out = {}
LA = load("lineara", lambda i: True)
rng = random.Random(1); R = [r for r in (run(LA, rng) for _ in range(SPLITS)) if r]
out["Linear A"] = dict(documents=len(LA), splits=len(R), median_words=float(np.median([r["words"] for r in R])),
                       median_excess=float(np.median([r["excess"] for r in R])), median_p=float(np.median([r["p"] for r in R])),
                       significant=sum(r["p"] < 0.05 for r in R), runs=R)
print("Linear A", {k: v for k, v in out["Linear A"].items() if k != "runs"})
LB = load("damos", lambda i: i[:2] in ("KN", "PY")); keys = sorted(LB); rr = []
for s in range(SPLITS):
    r2 = random.Random(100 + s); sub = {k: LB[k] for k in r2.sample(keys, len(LA))}
    r = run(sub, r2)
    if r: rr.append(r)
out["Linear B (Knossos + Pylos), subsets of Linear A's size"] = dict(documents=len(LA), splits=len(rr), median_words=float(np.median([r["words"] for r in rr])),
    median_excess=float(np.median([r["excess"] for r in rr])), median_p=float(np.median([r["p"] for r in rr])), significant=sum(r["p"] < 0.05 for r in rr), runs=rr)
print("Linear B", {k: v for k, v in out["Linear B (Knossos + Pylos), subsets of Linear A's size"].items() if k != "runs"})
for r in R[:3]: print(r["examples"])
json.dump(out, open(ROOT + "/data/lexicon_cv.json", "w"), indent=1, ensure_ascii=False)
