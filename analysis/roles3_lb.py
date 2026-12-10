"""Positive control for roles3 on Linear B (Knossos + Pylos), where word kinds are known from the standard
Mycenaean readings. Same features (minus offering objects, which Linear B lacks), same nearest-centroid
leave-one-out, then subsets of Linear A's size and mix (16 persons where 18, 10 places, 9 transaction, 5 religious).
Writes data/roles3_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, random
import numpy as np, aegean
rng = random.Random(7)
LAB = {
 "person": "we-da-ne-wo a-ko-so-ta a-pi-me-de-o a-ke-o-jo o-na-se-u a-ka-ma-wo pa-qo-si-jo re-u-ka-ta da-*83-jo u-ta-jo we-we-si-jo a-pi-qo-ta ko-ma-we-to di-wi-je-we a-pi-a2-ro ke-re-te-u".split(),
 "place": "pa-i-to ku-ta-to da-*22-to ru-ki-to su-ri-mo ra-su-to tu-ri-so ku-do-ni-ja a-mi-ni-so me-ta-pa ro-u-so pi-*82 ka-ra-do-ro pu-ro ko-no-so se-to-i-ja u-ta-no pe-to-no a-ke-re-wa ri-jo-no".split(),
 "transaction": "to-so to-sa o-pe-ro a-pu-do-si o-na-to ke-ke-me-na ki-ti-me-na de-do-me-na o-u-di-do-si qe-te-o e-ke-qe pa-ro do-so-mo e-to-ni-jo".split(),
 "religious": "po-ti-ni-ja pa-si-te-o-i po-se-da-o-ne i-je-re-ja te-o-jo di-wo te-o-i i-je-re-u di-we".split()}
lab = {w: k for k, L in LAB.items() for w in L}
st = collections.defaultdict(lambda: dict(n=0, num=0, log=0, first=0, last=0, ones=0, nums=0, sites=set()))
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    toks = [t for t in d.tokens if t.kind.value != "separator"]
    wi = [i for i, t in enumerate(toks) if t.kind.value == "word"]
    for i in wi:
        w = toks[i].text
        if w not in lab: continue
        s = st[w]; s["n"] += 1; nx = toks[i + 1] if i + 1 < len(toks) else None
        if nx is not None and nx.kind.value == "numeral": s["num"] += 1; s["nums"] += 1; s["ones"] += nx.text == "1"
        if nx is not None and nx.kind.value == "logogram": s["log"] += 1
        s["first"] += i == wi[0]; s["last"] += i == wi[-1]; s["sites"].add(d.id[:2])
def feat(w):
    s = st[w]; n = max(s["n"], 1)
    return [s["num"] / n, s["log"] / n, s["first"] / n, s["last"] / n, s["ones"] / max(s["nums"], 1), len(s["sites"]) / 2] + ([] if __import__("os").environ.get("NOLEN") else [min(w.count("-") + 1, 6) / 6])   # evidence update 10 Dec: NOLEN=1 drops length
X = [(w, k) for w, k in lab.items() if st[w]["n"] >= 3]
print(collections.Counter(k for _, k in X))
def loo(M, Y):
    ks = sorted(set(Y)); y = np.array([ks.index(k) for k in Y]); n = len(Y)
    S = np.array([M[y == c].sum(0) for c in range(len(ks))]); N = np.array([(y == c).sum() for c in range(len(ks))], float)
    C = S[None].repeat(n, 0); Nn = N[None].repeat(n, 0)
    C[np.arange(n), y] -= M; Nn[np.arange(n), y] -= 1
    ok = Nn > 0; C = C / np.where(ok, Nn, 1)[:, :, None]
    D = np.linalg.norm(C - M[:, None, :], axis=2); D[~ok] = np.inf
    return float((D.argmin(1) == y).mean())
def run(sub, nperm=300):
    M = np.array([feat(w) for w, _ in sub]); M = (M - M.mean(0)) / (M.std(0) + 1e-9); Y = [k for _, k in sub]
    a = loo(M, Y); nl = []
    for _ in range(nperm):
        y = Y[:]; rng.shuffle(y); nl.append(loo(M, y))
    return a, float(np.mean(nl)), (sum(x >= a for x in nl) + 1) / (nperm + 1)
full = run(X, 10000); print("full", full)
mix = dict(person=16, place=10, transaction=9, religious=5)
by = collections.defaultdict(list)
for w, k in X: by[k].append((w, k))
subs = []
for _ in range(200):
    sub = [x for k, n in mix.items() for x in rng.sample(by[k], min(n, len(by[k])))]
    subs.append(run(sub, 2000))
acc = [s[0] for s in subs]; nul = [s[1] for s in subs]; sig = sum(s[2] < 0.05 for s in subs)
print("matched: mean acc", np.mean(acc), "range", min(acc), max(acc), "shuffled", np.mean(nul), "p<0.05 in", sig, "of 200")
json.dump(dict(labels=dict(collections.Counter(k for _, k in X)), full=dict(accuracy=full[0], shuffled=full[1], p=full[2]),
               matched=dict(mean_accuracy=float(np.mean(acc)), min=min(acc), max=max(acc), shuffled=float(np.mean(nul)), significant_of_200=sig)),
          open(ROOT + "/data/roles3_lb.json", "w"), indent=1)
