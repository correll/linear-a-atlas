"""How stable is a word's role across documents? Roles per occurrence: heads the document, closes a numbered list,
an entry followed by a quantity, or other. For random half-splits of the documents (faces merged), each word on 2+
training documents gets its commonest role; the guess is scored on its held-out occurrences. Null: guesses
shuffled among the guessed words (10,000 draws per split). Linear A vs Linear B (Knossos + Pylos) cut to the same
number of documents. Writes data/role_cv.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, collections, random
import numpy as np, aegean
N = 10000; SPLITS = 100; ROLES = ["head", "close", "entry", "other"]
tab = lambda i: re.sub(r"[a-e]$", "", i.split("+")[0])
def load(corpus, keep):
    D = collections.defaultdict(list)
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        k = tab(d.id) if corpus == "lineara" else d.id
        T = [t for t in d.tokens if t.kind.value != "separator"]
        q = lambda i: i + 1 < len(T) and (T[i + 1].kind.value == "numeral" or (T[i + 1].kind.value == "logogram" and i + 2 < len(T) and T[i + 2].kind.value == "numeral"))
        W = [i for i, t in enumerate(T) if t.kind.value == "word"]
        num = [i for i in W if q(i)]
        for i in W:
            w = T[i].text
            if "-" not in w or any(ch in w for ch in "[]?"): continue
            r = "head" if i == W[0] and not q(i) else "close" if num and i == num[-1] and len(num) >= 3 else "entry" if q(i) else "other"
            D[k].append((w, r))
    return {k: v for k, v in D.items() if v}
def run(D, rng):
    keys = sorted(D); rng.shuffle(keys); A, B = keys[: len(keys) // 2], keys[len(keys) // 2:]
    ra = collections.defaultdict(collections.Counter); da = collections.defaultdict(set); rb = collections.defaultdict(collections.Counter)
    for k in A:
        for w, r in D[k]: ra[w][r] += 1; da[w].add(k)
    for k in B:
        for w, r in D[k]: rb[w][r] += 1
    G = [(w, ra[w].most_common(1)[0][0]) for w in ra if len(da[w]) >= 2 and w in rb]
    if len(G) < 3: return None
    M = np.array([[rb[w][r] / sum(rb[w].values()) for r in ROLES] for w, _ in G]); g = np.array([ROLES.index(r) for _, r in G])
    obs = float(M[np.arange(len(g)), g].mean()); nr = np.random.default_rng(rng.randrange(1 << 30))
    null = np.array([M[np.arange(len(g)), nr.permutation(g)].mean() for _ in range(N)])
    return dict(words=len(G), accuracy=round(obs, 3), null=round(float(null.mean()), 3), p=float(((null >= obs).sum() + 1) / (N + 1)))
def summ(R): return dict(splits=len(R), median_words=float(np.median([r["words"] for r in R])), median_accuracy=float(np.median([r["accuracy"] for r in R])),
                         median_null=float(np.median([r["null"] for r in R])), median_p=float(np.median([r["p"] for r in R])), significant=sum(r["p"] < 0.05 for r in R))
LA = load("lineara", lambda i: True); rng = random.Random(5)
out = {"Linear A": summ([r for r in (run(LA, rng) for _ in range(SPLITS)) if r])}
LB = load("damos", lambda i: i[:2] in ("KN", "PY")); keys = sorted(LB); rr = []
for s in range(SPLITS):
    r2 = random.Random(200 + s); r = run({k: LB[k] for k in r2.sample(keys, len(LA))}, r2)
    if r: rr.append(r)
out["Linear B, same number of documents"] = summ(rr); out["documents"] = len(LA)
for k, v in out.items(): print(k, v)
# per-word role profile over all documents, for the knowledge graph (words on 3+ documents)
prof = collections.defaultdict(collections.Counter); nd = collections.defaultdict(set)
for k, v in LA.items():
    for w, r in v: prof[w][r] += 1; nd[w].add(k)
out["word_roles"] = {w: dict(documents=len(nd[w]), uses=sum(c.values()), role=c.most_common(1)[0][0], share=round(c.most_common(1)[0][1] / sum(c.values()), 2))
                     for w, c in prof.items() if len(nd[w]) >= 3}
json.dump(out, open(ROOT + "/data/role_cv.json", "w"), indent=1)
