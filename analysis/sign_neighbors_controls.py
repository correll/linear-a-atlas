"""Controls for the sign-company test (analysis/sign_neighbors.py), merged into data/sign_neighbors.json.
Rebuilt on 7 Dec 2026: the committed file carried these results, but the code that made them had not been saved.
(1) Linear A and Linear B (all sites), with and without the pure vowel signs; (2) frequency-stratified shuffles
(labels permuted only among signs of similar frequency, bins of 6), vowel signs left out; (3) Linear B (all sites) cut to Linear
A's number of words, 20 runs; (4) series fit: for each sign, the mean rank of its same-consonant siblings among all
signs by company (0 = closest)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, collections, random
import numpy as np
import aegean
def split(s):
    m = re.match(r"^([A-Z]*?)([AEIOU])(\d?)$", s.replace('₂', '2').replace('₃', '3'))
    return (m.group(1) + m.group(3), m.group(2)) if m else None
def words(corpus, pref=None):
    W = []
    for d in aegean.load(corpus):
        if pref and not d.id.startswith(pref): continue
        for w in d.words:
            s = [x.upper().strip('[]?') for x in (w.signs or w.text.split('-'))]
            if len(s) >= 2 and all(s): W.append(s)
    return W
def model(W, minc=12):
    cnt = collections.Counter(x for w in W for x in w)
    signs = [s for s, c in cnt.items() if c >= minc]; idx = {s: i for i, s in enumerate(signs)}
    F = np.zeros((len(signs), 2 * len(signs) + 3))
    for w in W:
        for i, x in enumerate(w):
            if x not in idx: continue
            r = idx[x]
            if i > 0 and w[i - 1] in idx: F[r, idx[w[i - 1]]] += 1
            if i < len(w) - 1 and w[i + 1] in idx: F[r, len(signs) + idx[w[i + 1]]] += 1
            F[r, 2 * len(signs) + (0 if i == 0 else 2 if i == len(w) - 1 else 1)] += 1
    P = np.sqrt(F / F.sum(1, keepdims=True)); return signs, idx, P @ P.T, cnt
def loo(known, idx, S, lab):
    hv = hc = 0
    for s in known:
        best = max((t for t in known if t != s), key=lambda t: S[idx[s], idx[t]])
        hv += lab[s][1] == lab[best][1]; hc += lab[s][0] == lab[best][0]
    return hv / len(known), hc / len(known)
def test(W, novowel, n=10000, strat=False, seed=2):
    signs, idx, S, cnt = model(W)
    known = [s for s in signs if split(s) and not (novowel and split(s)[0] == "")]
    lab = {s: split(s) for s in known}; ov, oc = loo(known, idx, S, lab)
    rng = random.Random(seed); nv, nc = [], []
    order = sorted(known, key=lambda s: -cnt[s]); bins = [order[i:i + 6] for i in range(0, len(order), 6)]
    for _ in range(n):
        if strat:
            l2 = {}
            for b in bins:
                v = [lab[s] for s in b]; rng.shuffle(v); l2.update(zip(b, v))
        else:
            v = list(lab.values()); rng.shuffle(v); l2 = dict(zip(known, v))
        a, b = loo(known, idx, S, l2); nv.append(a); nc.append(b)
    nv, nc = np.array(nv), np.array(nc)
    return dict(signs=len(known), vowel_match=round(ov, 3), vowel_null=round(float(nv.mean()), 3), p_vowel=round(float(((nv >= ov).sum() + 1) / (n + 1)), 4),
                consonant_match=round(oc, 3), consonant_null=round(float(nc.mean()), 3), p_consonant=round(float(((nc >= oc).sum() + 1) / (n + 1)), 4))
LA = words("lineara"); KN = words("damos")   # all Linear B, as in the original run
out = {"controls": []}
for name, W in (("Linear A", LA), ("Linear B", KN)):
    for nv in (False, True):
        r = test(W, nv); r.update(corpus=name, exclude_pure_vowels=nv); out["controls"].append(r); print(r)
fs = test(LA, True, strat=True)
out["frequency_stratified"] = {"consonant": {"observed": fs["consonant_match"], "null": fs["consonant_null"], "p": fs["p_consonant"]},
                               "vowel": {"observed": fs["vowel_match"], "null": fs["vowel_null"], "p": fs["p_vowel"]}}
print("stratified", out["frequency_stratified"])
nw = sum(len(w) for w in LA); runs = []
for i in range(20):
    rng = random.Random(100 + i); K = KN[:]; rng.shuffle(K); sub = []; c = 0
    for w in K:
        if c >= nw: break
        sub.append(w); c += len(w)
    signs, idx, S, cnt = model(sub); known = [s for s in signs if split(s) and split(s)[0] != ""]
    runs.append(loo(known, idx, S, {s: split(s) for s in known}))
out["linear_b_subsampled_to_linear_a_size"] = dict(runs=20, consonant_mean=round(float(np.mean([r[1] for r in runs])), 3), consonant_min=round(float(min(r[1] for r in runs)), 3),
                                                   vowel_mean=round(float(np.mean([r[0] for r in runs])), 3), vowel_min=round(float(min(r[0] for r in runs)), 3))
print(out["linear_b_subsampled_to_linear_a_size"])
signs, idx, S, cnt = model(LA); known = [s for s in signs if split(s)]
fit = []
for s in known:
    sib = [t for t in known if t != s and split(t)[0] == split(s)[0]]
    if not sib: continue
    order = sorted((t for t in signs if t != s), key=lambda t: -S[idx[s], idx[t]])
    ranks = [order.index(t) / (len(order) - 1) for t in sib]
    fit.append(dict(sign=s, count=cnt[s], siblings=sib, mean_rank=round(float(np.mean(ranks)), 3), closest=order[:3]))
out["series_fit"] = sorted(fit, key=lambda r: r["mean_rank"])
P = ROOT + "/data/sign_neighbors.json"
D = json.load(open(P)); D.update(out); json.dump(D, open(P, "w"), indent=1, ensure_ascii=False)
