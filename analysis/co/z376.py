"""Z376 (key data/z376_key.json): how many words of known meaning detect the relation between Linear B and later Greek if several candidate languages
are tried? The test of co/language_test.py (a word counts if a Greek word of its written shape has a gloss in its field; fields shuffled among the
words), on 1,000 random sets of words per size, with the line at p < 0.05 for one candidate and p < 0.05/c for c candidates. Writes data/z376_result.json."""
import os, sys, json, random, io, contextlib
import numpy as np, re
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co"); import language_test as L
I = L.greek_index(); T = {w: f for f, s in L.FIELD.items() for w in s.split()}; W = sorted(T); F = list(L.KEYS); N = 1999
H = np.zeros((len(W), len(F)), bool)
for i, w in enumerate(W):
    g = [x for k in L.keys_of(w) for _, x in I.get(k, [])]
    for j, f in enumerate(F): H[i, j] = any(re.search(L.KEYS[f], x, re.I) for x in g)
form = np.array([any(k in I for k in L.keys_of(w)) for w in W]); fi = np.array([F.index(T[w]) for w in W])
if "dry" in sys.argv[1:]: print("words", len(W), "with a form match", int(form.sum())); sys.exit()
out = dict(test="Z376", words=len(W), with_form_match=int(form.sum()), sets=1000, shuffles=N, detected={})
for m in (20, 40, 80, 120):
    P = []
    for s in range(1000):
        ix = np.array(random.Random(f"376/{m}/{s}").sample(range(len(W)), m)); ix = ix[form[ix]]; g = np.random.default_rng([376, m, s])
        if not len(ix): P.append(1.0); continue
        h, f = H[ix], fi[ix]; r = np.arange(len(ix)); o = h[r, f].sum(); q = np.argsort(g.random((N, len(ix))), axis=1); P.append((1 + int((h[r[None, :], f[q]].sum(1) >= o).sum())) / (N + 1))
    P = np.array(P); out["detected"][str(m)] = {str(c): round(float((P < .05 / c).mean()), 3) for c in (1, 5, 10)}
d = out["detected"]; out["verdict"] = {c: next((m for m in ("20", "40", "80", "120") if d[m][c] >= .8), "none") for c in ("1", "5", "10")}; out["predictions"] = dict(P1=d["40"]["5"] < .5, P2=d["80"]["5"] >= .8)
json.dump(out, open(ROOT + "/data/z376_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
