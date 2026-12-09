"""Plan P2 gate for the concept prior: does knowing how often a word is used tell us its semantic field, on documents
it was not fitted to? Linear B Knossos + Pylos documents like Linear A's (farm goods and people; concept_prior.LIKE)
are split at random into halves by document (NSPLIT splits). On half A, P(field | frequency band) is fitted from the
hand-key words (fields from concept_prior.F; bands: 1, 2-3, 4-7, 8-15, 16+ occurrences in that half; add-one
smoothing). On half B, every key word gets its band in half B and is scored: bits gained per word over the base rate
P(field) of half A, and accuracy of the most likely field against the base-rate guess. A prior that only helps on the
documents it was fitted to would show no gain here. Writes data/concept_prior_heldout.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, math, random, collections, re
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis/co"); sys.path.insert(0, ROOT + "/analysis")
from concept_prior import F, LIKE
NSPLIT = int(_os.environ.get("NSPLIT", 1000)); rng = random.Random(61)
def words(d): return [t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text)]
D = [words(d) for d in aegean.load("damos") if d.id[:2] in ("KN", "PY") and any(t.kind.value == "logogram" and LIKE.match(t.text) for t in d.tokens)]
D = [w for w in D if w]
FIELDS = sorted(set(F.values()))
def band(n): return 0 if n <= 1 else 1 if n <= 3 else 2 if n <= 7 else 3 if n <= 15 else 4
def fit(docs):
    c = collections.Counter(w for d in docs for w in d)
    tab = np.ones((5, len(FIELDS))); base = np.ones(len(FIELDS))
    for w, n in c.items():
        if w in F: i = FIELDS.index(F[w]); tab[band(n), i] += 1; base[i] += 1
    return tab / tab.sum(1, keepdims=True), base / base.sum()
gain, acc_p, acc_b, nw = [], [], [], []
for _ in range(NSPLIT):
    idx = list(range(len(D))); rng.shuffle(idx); h = len(idx) // 2
    A = [D[i] for i in idx[:h]]; B = [D[i] for i in idx[h:]]
    P, base = fit(A); cB = collections.Counter(w for d in B for w in d)
    g = []; ap = ab = 0; n = 0
    for w, k in cB.items():
        if w not in F: continue
        i = FIELDS.index(F[w]); row = P[band(k)]
        g.append(math.log2(row[i] / base[i])); ap += int(np.argmax(row) == i); ab += int(np.argmax(base) == i); n += 1
    gain.append(np.mean(g)); acc_p.append(ap / n); acc_b.append(ab / n); nw.append(n)
def s(v): v = np.array(v); return dict(mean=round(float(v.mean()), 4), p5=round(float(np.percentile(v, 5)), 4), p95=round(float(np.percentile(v, 95)), 4))
res = dict(documents=len(D), splits=NSPLIT, fields=len(FIELDS), key_words_per_half=s(nw), bits_gained_per_word=s(gain),
           accuracy_prior=s(acc_p), accuracy_base_rate=s(acc_b), share_of_splits_with_gain=round(float(np.mean(np.array(gain) > 0)), 4))
print(json.dumps(res, indent=0))
json.dump(res, open(ROOT + "/data/concept_prior_heldout.json", "w"), indent=1)
