"""Z321 (key data/z321_key.json): usage-clue rates with titles, goods words and qualifiers among the targets.
Writes data/z321_result.json."""
import os, sys, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; os.environ["NOLEN"] = "1"; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import kind_calibration as KC
from lb_gold import GOLD
K4 = KC.K4; Fb, Yb, Wb = KC.lb_data(); lab = dict(zip(Wb, Yb)); Fla, Yla, Wla = KC.la_data(); mix = collections.Counter(Yla)
KC.K4 = K4 + ["title", "goods", "qualifier"]; Fx, Yx, Wx = KC.lb_data(); KC.K4 = K4
base = {w: Fx[i] for i, w in enumerate(Wx)}; assert all(np.allclose(base[w], Fb[i]) for i, w in enumerate(Wb)) and all(w in base for w in Wb)
X = [w for w in sorted(Wx) if w not in lab]; KX = {w: k for w, k in zip(Wx, Yx)}; assert all(KX[w] in ("title", "goods", "qualifier") for w in X)
FX = np.array([base[w] for w in X]); by = collections.defaultdict(list)
for i, k in enumerate(Yb): by[k].append(i)
weight = 42 / len(Wb); rng = np.random.default_rng(321); rows = []
for s in range(30):
    r = random.Random(100 + s); idx = [i for k, m in mix.items() for i in r.sample(by[k], min(m, len(by[k])))]
    mu, sd = Fb[idx].mean(0), Fb[idx].std(0) + 1e-9; Z, ZX = (Fb[idx] - mu) / sd, (FX - mu) / sd; y = np.array([K4.index(Yb[i]) for i in idx]); n = len(idx); V = np.zeros((len(X), 4))
    for _ in range(100):
        bi = rng.integers(0, n, n); cols = rng.random(Z.shape[1]) < 0.7
        if cols.sum() < 3: cols[rng.choice(Z.shape[1], 3, replace=False)] = True
        D = np.full((len(X), 4), np.inf)
        for c in range(4):
            q = bi[y[bi] == c]
            if len(q): D[:, c] = np.linalg.norm(ZX[:, cols] - Z[q][:, cols].mean(0), axis=1)
        V[np.arange(len(X)), D.argmin(1)] += 1
    for i, w in enumerate(X): rows.append((w, KX[w], float(V[i].max() / 100), K4[int(V[i].argmax())]))
st = json.load(open(ROOT + "/data/kind_calibration_nolen.json"))["results"]["Linear B, subsets of Linear A's size and mix"]["bins"]; bins = {}
for b, v in st.items():
    lo, hi = map(float, b.split("-")); R = [x for x in rows if lo <= x[2] and (x[2] < hi or hi == 1.0)]
    ok = sum(k == "title" and t == "person" for _, k, _, t in R); n0 = v["words"]
    bins[b] = dict(stored_cases=n0, stored=v["accuracy"], added_cases=len(R), added_words=len({x[0] for x in R}), added_right=ok, added_by_class=dict(collections.Counter(x[1] for x in R)), added_votes=dict(collections.Counter(x[3] for x in R)),
                   incl=round((v["accuracy"] * n0 + weight * ok) / (n0 + weight * len(R)), 3))
U = [r for r in json.load(open(ROOT + "/data/evidence.json"))["rows"] if r["factor"] == "usage"]; m = {v["stored"]: v["incl"] for v in bins.values()}; assert all(r["hit_rate"] in m for r in U)
drop = float(np.mean([r["hit_rate"] - m[r["hit_rate"]] for r in U])); verdict = "HOLDS" if drop <= .03 else "LOWER"
out = dict(test="Z321", key_words_four_classes=len(Wb), added_words=len(X), added_by_class=dict(collections.Counter(KX[w] for w in X)), weight=round(weight, 4), bins=bins, usage_rows=len(U), drop=round(drop, 4), verdict=verdict)
json.dump(out, open(ROOT + "/data/z321_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
