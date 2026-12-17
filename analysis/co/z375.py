"""Z375 (key data/z375_key.json): are the two provinces of Pylos recovered from shared tablets if the tablets that list the districts are left out?
Own code: towns and provinces from net/territory_py.py; towns are linked by the number of tablets that name both; split by the second eigenvector of
the normalised Laplacian at its median, as in answer/answerability.py. A district list is a tablet that names eight or more of the sixteen towns.
Writes data/z375_result.json. 'dry': numbers of tablets only."""
import os, sys, json, random, collections, itertools
import numpy as np, aegean
ROOT = os.environ["ATLAS_ROOT"]; ONLY_SIZES = "dry" in sys.argv[1:]; T = {"__name__": "t"}; exec(open(ROOT + "/analysis/net/territory_py.py").read().split("tabs = collections")[0], T)
D = []; TOK = 0
for d in aegean.load("damos"):
    if d.id.startswith("PY"): w = [t.text for t in d.tokens if t.kind.value == "word"]; D.append((d.id, {T["town"](x) for x in w} - {None}, len(w)))
LATOK = json.load(open(ROOT + "/data/answerability.json"))["linear_a_word_tokens"]; LIST = [i for i, t, n in D if len(t) >= 8]; TOWNS = sorted(T["TRUE"])
if ONLY_SIZES: print("tablets", len(D), "naming a town", sum(bool(t) for _, t, _ in D), "two or more", sum(len(t) > 1 for _, t, _ in D), "| lists", LIST, "| words", sum(n for *_, n in D)); sys.exit()
def right(docs):
    M = np.zeros((16, 16)); seen = set()
    for _, t, _ in docs:
        seen |= t
        for a, b in itertools.combinations(sorted(t), 2): i, j = TOWNS.index(a), TOWNS.index(b); M[i, j] += 1; M[j, i] += 1
    ix = [i for i, t in enumerate(TOWNS) if t in seen]; n = len(ix)
    if n < 10: return n, 0, 0
    M = M[np.ix_(ix, ix)]; s = M.sum(1); linked = int((s > 0).sum()); s[s == 0] = 1e-9; f = np.linalg.eigh(np.eye(n) - M / np.sqrt(np.outer(s, s)))[1][:, 1]; l = (f > np.median(f)).astype(int); y = np.array([T["TRUE"][TOWNS[i]] for i in ix])
    return n, linked, max(int((l == y).sum()), n - int((l == y).sum()))
def cut(docs, size, g):
    docs = docs[:]; g.shuffle(docs); out = []; k = 0
    for d in docs:
        if k >= size: break
        out.append(d); k += d[2]
    return out
out = dict(test="Z375", district_lists=LIST, cells={}); R = random.Random(375); nolist = [d for d in D if d[0] not in LIST]
null = [max(k, 16 - k) for k in (sum(a == b for a, b in zip(R.sample([0] * 8 + [1] * 8, 16), [T["TRUE"][t] for t in TOWNS])) for _ in range(10000))]
for name, docs in (("all tablets", D), ("without the district lists", nolist)):
    n, linked, r = right(docs); out["cells"][name] = dict(towns=n, towns_linked=linked, right=r, p=round((1 + sum(x >= r for x in null)) / 10001, 4) if n == 16 else None, recovered={f"{m:g}": round(float(np.mean([right(cut(docs, m * LATOK, random.Random(f"375/{name}/{m}/{s}")))[2] >= 14 for s in range(1000)])), 3) for m in (1, 2, 4)})
    q = lambda m, s: right(cut(docs, m * LATOK, random.Random(f"375/{name}/{m}/{s}")))   # added after the run: the line of answer/answerability.py is seven eighths of the towns named (ten or more), not 14 of 16
    out["cells"][name]["recovered_of_towns_named"] = {f"{m:g}": round(float(np.mean([t >= 10 and round(16 * r / t) >= 14 for t, _, r in (q(m, s) for s in range(1000))])), 3) for m in (1, 2, 4)}
w = out["cells"]["without the district lists"]; out["verdict"] = "ONLY THROUGH THE LISTS" if w["right"] < 14 else "ALSO WITHOUT THEM"; out["predictions"] = dict(P1=w["right"] < 14, P2=max(w["recovered"].values()) < .1)
json.dump(out, open(ROOT + "/data/z375_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
