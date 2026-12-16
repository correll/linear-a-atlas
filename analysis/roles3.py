"""Direction 3, third pass: can a word's kind (person, place, transaction term, religious word) be predicted from how
it is used, with labels taken only from outside evidence? Labels: persons = Linear A words whose exact or -o/-a
adapted form is a Linear B name (KN personnel and shepherd series); places = names of places in the literature
or matched to Linear B place names; transaction terms and religious words = published readings. Features (all from
the Linear A corpus): share followed by a number / by a commodity sign, share of first and last position, share of
'1' among its numbers, number of sites, share on offering objects, word length, final -RE/-RU. Leave-one-out
nearest-centroid classification against labels shuffled (5,000 draws). Writes data/roles3.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, collections, random, math
import numpy as np, aegean
rng = random.Random(3)
K = json.load(open(ROOT + "/data/knowledge.json"))
F = K["facts"]
lab = {}
for f in F:
    s = f["s"]
    if not s.startswith("w:"): continue
    if f["p"] in ("adapted_in_linear_b_as",) or (f["p"] == "in_linear_b_as" and any(k in f["o"] for k in ("name", "man", "woman"))) or (f["p"] == "function" and "personal name" in str(f["o"])):
        lab.setdefault(s[2:], "person")
    if f["p"] == "names_place": lab[s[2:]] = "place"
    if f["layer"] == "literature" and f["p"] == "means" and any(k in str(f["o"]) for k in ("total", "deficit", "owed", "balance", "assessment")): lab[s[2:]] = "transaction"
    if f["layer"] == "literature" and f["p"] == "function" and "libation" in str(f["o"]): lab[s[2:]] = "religious"
for _w in (_os.environ.get("KNOWNDROP") or "").split(): lab.pop(_w, None)   # add_artifact.py --without-known and co/z358.py only: known words left out
for _x in (_os.environ.get("KNOWNADD") or "").split(): lab[_x.split("=")[0]] = _x.split("=")[1]   # add_artifact.py --known only: a new identification tried out
# features from the corpus
docs = list(aegean.load("lineara")); O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
st = collections.defaultdict(lambda: dict(n=0, num=0, log=0, first=0, last=0, ones=0, nums=0, sites=set(), vot=0))
for d in docs:
    toks = [t for t in d.tokens if t.kind.value != "separator"]
    wi = [i for i, t in enumerate(toks) if t.kind.value == "word"]
    for i in wi:
        w = toks[i].text; s = st[w]; s["n"] += 1
        nx = toks[i + 1] if i + 1 < len(toks) else None
        if nx is not None and nx.kind.value == "numeral":
            s["num"] += 1; s["nums"] += 1; s["ones"] += nx.text == "1"
        if nx is not None and nx.kind.value == "logogram": s["log"] += 1
        s["first"] += i == wi[0]; s["last"] += i == wi[-1]
        s["sites"].add(d.meta.site); s["vot"] += O.get(d.id, {}).get("group") == "Religious / votive"
def feat(w):
    s = st[w]; n = max(s["n"], 1)
    return [s["num"] / n, s["log"] / n, s["first"] / n, s["last"] / n, s["ones"] / max(s["nums"], 1), min(len(s["sites"]), 4) / 4, s["vot"] / n,
            *([] if _os.environ.get("NOLEN") else [min(w.count("-") + 1, 6) / 6]), float(w.split("-")[-1] in ("RE", "RU"))]   # NOLEN: length feature removed (G30)
X = [(w, k) for w, k in lab.items() if st[w]["n"] >= 1]
print(collections.Counter(k for _, k in X))
M = np.array([feat(w) for w, _ in X]); Y = [k for _, k in X]
M = (M - M.mean(0)) / (M.std(0) + 1e-9)
def loo(Y):
    """leave-one-out nearest centroid, vectorised (same result as the loop version)"""
    ks = sorted(set(Y)); y = np.array([ks.index(k) for k in Y]); n = len(Y)
    S = np.array([M[y == c].sum(0) for c in range(len(ks))]); N = np.array([(y == c).sum() for c in range(len(ks))], float)
    C = S[None, :, :].repeat(n, 0); Nn = N[None, :].repeat(n, 0)
    C[np.arange(n), y] -= M; Nn[np.arange(n), y] -= 1
    ok = Nn > 0; C = C / np.where(ok, Nn, 1)[:, :, None]
    D = np.linalg.norm(C - M[:, None, :], axis=2); D[~ok] = np.inf
    return float((D.argmin(1) == y).mean())
acc = loo(Y); null = []
for _ in range(10000):
    y = Y[:]; rng.shuffle(y); null.append(loo(y))
p = (sum(x >= acc for x in null) + 1) / 10001
base = max(collections.Counter(Y).values()) / len(Y)
print("accuracy", round(acc, 3), "shuffled", round(float(np.mean(null)), 3), "majority", round(base, 3), "p", p)
# predictions for unlabelled words with 3+ occurrences
cents = {k: M[[j for j in range(len(Y)) if Y[j] == k]].mean(0) for k in set(Y)}
mu = np.array([feat(w) for w, _ in X]).mean(0); sd = np.array([feat(w) for w, _ in X]).std(0) + 1e-9
pred = {}
for w, s in st.items():
    if w in lab or s["n"] < 3 or "-" not in w: continue
    v = (np.array(feat(w)) - mu) / sd
    d = sorted((float(np.linalg.norm(v - c)), k) for k, c in cents.items())
    pred[w] = dict(kind=d[0][1], margin=round(d[1][0] - d[0][0], 2), uses=s["n"])
json.dump(dict(labels=dict(collections.Counter(Y)), accuracy=round(acc, 3), shuffled=round(float(np.mean(null)), 3), majority=round(base, 3), p=round(p, 4),
               labelled=dict(X), predictions=dict(sorted(pred.items(), key=lambda x: -x[1]["margin"]))), open(ROOT + "/data/" + _os.environ.get("OUTF", "roles3") + ".json", "w"), indent=1, ensure_ascii=False)
print(sorted(pred.items(), key=lambda x: -x[1]["margin"])[:25])
