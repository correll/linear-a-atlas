"""Owner's to-do B (network): argument frames of transaction words. For each word, over its uses: what stands just
before it (start of document, a quantity, a word, a goods sign) and just after it (a quantity, a goods sign, a word that
is a person/place/other by outside label or list neighbours, the end), and whether it stands in the heading, inside the
list or after the last entry. Linear B words with known meanings (to-so 'so many', o-pe-ro 'owed', a-pu-do-si
'delivery', o-u-di-do-si 'do not give', de-do-me-na 'given', e-ke 'has', pa-ro 'from') give the same profile, and
each Linear A transaction word is set beside its nearest Linear B frame. Check first on Linear B: leave-one-out, does
the nearest frame belong to the same meaning class (total / owed / given / possession)? Writes data/frames.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections
import numpy as np, aegean
FEAT = ["prev:start", "prev:qty", "prev:word", "prev:goods", "next:qty", "next:goods", "next:word", "next:end", "pos:heading", "pos:list", "pos:after_last"]
def frames(corpus, keep, targets):
    C = {w: collections.Counter() for w in targets}; n = collections.Counter()
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]
        def qty(i):
            k = T[i + 1].kind.value if i + 1 < len(T) else "end"
            return k == "numeral" or (k == "logogram" and i + 2 < len(T) and T[i + 2].kind.value == "numeral")
        num = [i for i, t in enumerate(T) if t.kind.value == "word" and qty(i)]
        for i, t in enumerate(T):
            if t.text not in C: continue
            n[t.text] += 1; c = C[t.text]
            p = T[i - 1].kind.value if i > 0 else None
            c["prev:start" if p is None else "prev:qty" if p == "numeral" else "prev:goods" if p == "logogram" else "prev:word"] += 1
            q = T[i + 1].kind.value if i + 1 < len(T) else None
            c["next:end" if q is None else "next:qty" if q == "numeral" else "next:goods" if q == "logogram" else "next:word"] += 1
            c["pos:heading" if not num or i < num[0] else "pos:after_last" if i > num[-1] else "pos:list"] += 1
    return {w: [C[w][f] / n[w] for f in FEAT] for w in targets if n[w] >= 2}, n
LB = {"to-so": "total", "to-sa": "total", "o-pe-ro": "owed", "o-pe-ro-sa": "owed", "a-pu-do-si": "given", "o-u-di-do-si": "given", "de-do-me-na": "given",
      "do-so-mo": "given", "e-ke": "possession", "e-ke-si": "possession", "ki-ti-me-na": "possession", "ke-ke-me-na": "possession", "pa-ro": "possession"}
LA = ["KU-RO", "PO-TO-KU-RO", "KI-RO", "KU-RA", "DA-I", "KA-PA", "A-DU", "KI-RA", "KA-I-RO", "U-MI-NA-SI", "SA-RA₂", "TE", "A-KA-RU", "DA-DU-MA-TA", "QE-RA₂-U", "U-*34-SI", "JE-DI", "A-SI-JA-KA"]
FB, nB = frames("damos", lambda i: i[:2] in ("KN", "PY"), LB); FA, nA = frames("lineara", lambda i: True, LA)
W = sorted(FB); X = np.array([FB[w] for w in W]); Y = [LB[w] for w in W]
D = np.linalg.norm(X[:, None] - X[None], axis=2); np.fill_diagonal(D, np.inf)
nn = [W[j] for j in D.argmin(1)]; acc = np.mean([LB[a] == LB[b] for a, b in zip(W, nn)])
rng = np.random.default_rng(1); null = []
for _ in range(10000):
    y = list(rng.permutation(Y)); null.append(np.mean([y[i] == y[D[i].argmin()] for i in range(len(W))]))
out = dict(features=FEAT, linear_b=dict(words={w: dict(meaning=LB[w], uses=nB[w], nearest=nn[i], frame=[round(v, 2) for v in X[i]]) for i, w in enumerate(W)},
                                         nearest_same_class=round(float(acc), 3), shuffled=round(float(np.mean(null)), 3), p=float((np.sum(np.array(null) >= acc) + 1) / 10001)))
print("Linear B: nearest frame same class", out["linear_b"]["nearest_same_class"], "shuffled", out["linear_b"]["shuffled"], "p", out["linear_b"]["p"])
la = {}
for w, f in FA.items():
    d = {b: float(np.linalg.norm(np.array(f) - np.array(FB[b]))) for b in W}; b = min(d, key=d.get)
    la[w] = dict(uses=nA[w], frame=[round(v, 2) for v in f], nearest_linear_b=b, its_meaning=LB[b], distance=round(d[b], 2))
    print(f"{w:12s} n={nA[w]:3d} nearest {b:12s} ({LB[b]}) d={d[b]:.2f}  ", {FEAT[k]: round(v, 2) for k, v in enumerate(f) if v >= 0.2})
out["linear_a"] = la
json.dump(out, open(ROOT + "/data/frames.json", "w"), indent=1, ensure_ascii=False)
