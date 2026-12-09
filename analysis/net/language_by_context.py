"""Combined test, part B (Linear A only): across all Linear A documents with words, which archaeological links explain
how alike two documents are in language? Links: same site, same object type, same genre (accounts: tablets, nodules,
roundels, sealings, labels; formulae and other inscribed objects), same scribe (where attributed). Similarity: share a
content word (the corpus's five commonest words and ties excluded), Jaccard of word-initial signs, Jaccard of
word-final signs. Linear model on all pairs; node-label permutations (NPERM) for each link's p. There is no Linear B
counterpart with formula inscriptions, so this part has no matched known answer; it is reported as exploratory
unless its contrasts are large. Writes data/language_by_context.json."""
import os, sys, re, json, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
sys.path.insert(0, ROOT + "/analysis"); from support import support
import aegean
nrng = np.random.default_rng(101); NPERM = int(os.environ.get("NPERM", 2000))
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
ACC = {"Tablet", "Nodule", "Roundel", "Sealing", "Label", "Page tablet"}
def clean(w): return "-" in w and not any(c in w for c in "[]?⌞⌟̣")
D = []
for d in aegean.load("lineara"):
    ws = {x.text for x in d.tokens if x.kind.value == "word" and clean(x.text)}
    if not ws: continue
    o = O.get(d.id, {}); st = o.get("site") or d.meta.site; ob = support(d)
    D.append(dict(id=d.id, site=st, obj=ob, genre="accounts" if ob in ACC else "formulae", scribe=(o.get("scribe") or d.meta.scribe or None), words=ws))
n = len(D); iu = np.triu_indices(n, 1)
c = collections.Counter(w for x in D for w in x["words"]); s = sorted(c.items(), key=lambda kv: (-kv[1], kv[0])); drop = {w for w, k in s if k >= s[4][1]}
def incidence(sets):
    V = {v: i for i, v in enumerate(sorted({v for S in sets for v in S}))}; M = np.zeros((len(sets), len(V)), np.float32)
    for i, S in enumerate(sets):
        for v in S: M[i, V[v]] = 1
    return M
Mw = incidence([x["words"] - drop for x in D]); Mi = incidence([{w.split("-")[0] for w in x["words"]} for x in D]); Mf = incidence([{w.split("-")[-1] for w in x["words"]} for x in D])
def jac(M):
    inter = M @ M.T; sz = M.sum(1); uni = sz[:, None] + sz[None, :] - inter; return np.where(uni > 0, inter / np.maximum(uni, 1), 0)[iu]
Y = {"words": ((Mw @ Mw.T) > 0)[iu].astype(float), "initial": jac(Mi), "final": jac(Mf)}
def same(lab):
    ids = {v: i + 1 for i, v in enumerate(sorted({x for x in lab if x}))}; a = np.array([ids.get(x, 0) for x in lab])
    return ((a[:, None] == a[None, :]) & (a[:, None] > 0))[iu].astype(float)
LAB = {k: [x[k] for x in D] for k in ("site", "obj", "genre", "scribe")}; NAMES = list(LAB)
def fit(X):
    A = np.column_stack([np.ones(len(iu[0]))] + X); return {k: np.linalg.lstsq(A, y, rcond=None)[0][1:] for k, y in Y.items()}
X = [same(LAB[k]) for k in NAMES]; b0 = fit(X)
res = dict(documents=n, genres=dict(collections.Counter(LAB["genre"])), sites=len(set(LAB["site"])), dropped_words=sorted(drop),
           coef={k: dict(zip(NAMES, [round(float(x), 4) for x in v])) for k, v in b0.items()},
           pairs_with_link={k: int(same(LAB[k]).sum()) for k in NAMES})
ge = {k: {nm: 0 for nm in NAMES} for k in Y}
for _ in range(NPERM):
    for i, nm in enumerate(NAMES):
        Xp = list(X); p = nrng.permutation(n); Xp[i] = same([LAB[nm][j] for j in p]); b = fit(Xp)
        for k in Y:
            if b[k][i] >= b0[k][i]: ge[k][nm] += 1
res["perm_p"] = {k: {nm: round((1 + v) / (1 + NPERM), 4) for nm, v in d.items()} for k, d in ge.items()}
print(json.dumps(res["coef"]), json.dumps(res["perm_p"]), res["documents"], res["genres"], flush=True)
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/language_by_context.json", "w"), indent=1)
