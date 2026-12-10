"""Owner (9 Dec): crack the accounting terms through the numbers around them. Arithmetic alone reaches only KU-RO
(co/term_arithmetic.py), because the other terms rarely stand on an intact tablet. Here each term gets a positional
fingerprint that does not need an intact tablet, and the fingerprint is matched to Linear B terms of known meaning.
Linear B groups (standard readings): total (to-so, to-sa, to-so-de, to-sa-de); owed or not delivered (o-pe-ro,
o-u-di-do-si, a-ta-ra-si-jo); delivered or given (a-pu-do-si, de-do-me-na, do-so-mo); assessed or due (ta-ra-si-ja,
qe-te-o, o-pa); land and payment (o-na-to, o-na-ta, e-to-ni-jo, o-no, o-na). a-ko-ra left out (one of a kind).
Features per occurrence (shares or medians over a term's occurrences): followed directly by a number; followed by a
logogram; first word of its document; numbered entries stand before it; relative position in the document; numbered
entries after it (capped at 10); its number over the largest other number of the document; its number equals the sum
of the numbered entries before it. Gate (Linear B): leave one term out, nearest group centroid of the others
(features z-scored on Linear B); accuracy against the majority group and against NPERM label shuffles. Then every
Linear A transaction word with 2+ occurrences is placed by the same rule, with its distance to each group.
Writes data/term_fingerprint.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, random, sys, re
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
NPERM = int(_os.environ.get("NPERM", 10000))
G = {"total": ["to-so", "to-sa", "to-so-de", "to-sa-de"], "owed or not delivered": ["o-pe-ro", "o-u-di-do-si", "a-ta-ra-si-jo"],
     "delivered or given": ["a-pu-do-si", "de-do-me-na", "do-so-mo"], "assessed or due": ["ta-ra-si-ja", "qe-te-o", "o-pa"],
     "land and payment": ["o-na-to", "o-na-ta", "e-to-ni-jo", "o-no", "o-na"]}
FR = {"¹⁄₂": .5, "¹⁄₄": .25, "¹⁄₃": 1 / 3, "¹⁄₈": .125, "³⁄₄": .75, "¹⁄₁₆": 1 / 16, "¹⁄₅": .2, "≈ ¹⁄₆": 1 / 6, "³⁄₈": .375}
def val(T, j):
    v, ok = 0.0, False
    while j < len(T) and T[j].kind.value == "numeral":
        x = T[j].text
        if x.isdigit(): v += int(x); ok = True
        elif x in FR: v += FR[x]; ok = True
        j += 1
    return (v if ok else None), j
def occ_features(docs, targets):
    F = collections.defaultdict(list)
    for d in docs:
        T = [t for t in d.tokens if t.kind.value not in ("separator", "unknown")]
        words = [i for i, t in enumerate(T) if t.kind.value == "word"]
        nums = []   # (token index, value) of numbered entries
        for i, t in enumerate(T):
            if t.kind.value == "word":
                j = i + 1 + (i + 1 < len(T) and T[i + 1].kind.value == "logogram")
                v, _ = val(T, j)
                if v is not None: nums.append((i, v))
        for i, t in enumerate(T):
            if t.kind.value != "word" or t.text not in targets: continue
            nxt = T[i + 1] if i + 1 < len(T) else None
            j = i + 1 + (nxt is not None and nxt.kind.value == "logogram"); v, _ = val(T, j)
            before = [x for (k, x) in nums if k < i]; after = [x for (k, x) in nums if k > i]; others = [x for (k, x) in nums if k != i]
            F[t.text].append([float(nxt is not None and nxt.kind.value == "numeral"), float(nxt is not None and nxt.kind.value == "logogram"),
                              float(words and i == words[0]), float(len(before) > 0), i / max(1, len(T) - 1), min(len(after), 10),
                              float(np.log10(min(max(v / max(others), 1e-2), 1e2))) if v is not None and others and max(others) > 0 else np.nan,
                              float(v is not None and len(before) >= 2 and abs(sum(before) - v) < .01)])
    return {w: np.nanmedian(np.array(x), 0) if len(x) else None for w, x in F.items()}, {w: len(x) for w, x in F.items()}
NAMES = ["number follows", "logogram follows", "first word", "entries before", "relative position", "entries after", "log10 number / largest other", "= sum before"]
lbw = {w: g for g, L in G.items() for w in L}
LBF, LBN = occ_features([d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")], set(lbw))
terms = [w for w in lbw if w in LBF]
X = np.array([np.nan_to_num(LBF[w], nan=0.0) for w in terms]); mu, sd = X.mean(0), X.std(0) + 1e-9; Z = (X - mu) / sd
y = [lbw[w] for w in terms]
def loo(labels):
    ok = 0
    for i in range(len(terms)):
        C = {g: Z[[j for j in range(len(terms)) if j != i and labels[j] == g]].mean(0) for g in set(labels) if any(labels[j] == g for j in range(len(terms)) if j != i)}
        ok += min(C, key=lambda g: np.linalg.norm(Z[i] - C[g])) == labels[i]
    return ok / len(terms)
acc = loo(y); rng = random.Random(7); null = []
for _ in range(NPERM):
    yy = y[:]; rng.shuffle(yy); null.append(loo(yy))
maj = collections.Counter(y).most_common(1)[0][1] / len(y)
gate = dict(terms=len(terms), groups={g: [w for w in L if w in LBF] for g, L in G.items()}, loo_accuracy=round(acc, 3), majority=round(maj, 3),
            shuffled_mean=round(float(np.mean(null)), 3), p=round((1 + sum(n >= acc for n in null)) / (1 + NPERM), 4), occurrences={w: LBN[w] for w in terms})
print(json.dumps(gate))
# Linear A
L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
la_terms = {w for w, x in L.items() if x.get("kind") == "transaction" or x.get("label") == "transaction"} | {"KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA₂", "KA-PA", "QA-*310-I"}
LAF, LAN = occ_features(load_lineara(), la_terms)
C = {g: Z[[i for i, w in enumerate(terms) if lbw[w] == g]].mean(0) for g in G if any(lbw[w] == g for w in terms)}
rows = []
for w, f in LAF.items():
    if LAN[w] < 2: continue
    z = (np.nan_to_num(f, nan=0.0) - mu) / sd; dist = {g: round(float(np.linalg.norm(z - c)), 2) for g, c in C.items()}
    best = min(dist, key=dist.get); rows.append(dict(word=w, occurrences=LAN[w], nearest=best, distances=dist, features={n: round(float(x), 3) for n, x in zip(NAMES, f) if x == x}))
rows.sort(key=lambda r: -r["occurrences"])
for r in rows: print(r["word"], r["occurrences"], r["nearest"], r["distances"])
json.dump(dict(gate=gate, linear_b_features={w: {n: round(float(x), 3) for n, x in zip(NAMES, LBF[w]) if x == x} for w in terms}, linear_a=rows),
          open(ROOT + "/data/term_fingerprint.json", "w"), indent=1, ensure_ascii=False)
