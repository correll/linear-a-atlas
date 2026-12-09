"""Combined test (owner, 9 Dec 07:35): which archaeological links explain how alike two documents are in language?
Part A, tablets, both scripts. Units: tablets (faces merged) with hand, findspot (room), words and goods classes.
For every pair of tablets, linguistic similarity is one of
  words     share a content word (the archive's or sample's five commonest words and any tied with the fifth excluded)
  initial   Jaccard similarity of the sets of word-initial signs
  final     Jaccard similarity of the sets of word-final signs
and the archaeological links are
  same_hand, same_room (same findspot), same_goods (share a commodity class).
A linear model on all pairs, y = b0 + b_hand*same_hand + b_room*same_room + b_goods*same_goods, gives each link's
partial effect. Haghia Triada is compared with Knossos and Pylos tablets sampled to Haghia Triada's exact hand profile
(DRAWS draws); within Haghia Triada each coefficient also gets a node-label permutation p (hands, rooms or goods
shuffled among tablets, NPERM times). Writes data/language_by_layer.json."""
import os, re, json, random, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
src = open(ROOT + "/analysis/net/specialisation.py").read(); exec(src[:src.index("LA = {")])
rng = random.Random(97); nrng = np.random.default_rng(97)
DRAWS = int(os.environ.get("DRAWS", 500)); NPERM = int(os.environ.get("NPERM", 2000))
def seqs(d):
    out = []
    for x in d.tokens:
        if x.kind.value == "word" and clean(x.text): out.append(x.text)
    return out
def load(corpus, keep, hand_of, room_of):
    T = collections.defaultdict(lambda: dict(hand=None, room=None, words=set(), goods=set()))
    for d in aegean.load(corpus):
        if not keep(d): continue
        k = re.sub(r"[a-e]$", "", d.id.split("+")[0].strip()); t = T[k]
        t["hand"] = hand_of(d) or t["hand"]; t["room"] = room_of(d) or t["room"]
        t["words"] |= set(seqs(d)); t["goods"] |= {coarse(x.text) for x in d.tokens if x.kind.value == "logogram"} - {None}
    return [t for t in T.values() if t["hand"] and t["words"]]
lbroom = lambda d: (d.meta.findspot or "").split(",")[-1].strip().split(":")[0] or None
lbhand = lambda d: d.meta.scribe.replace("?", "").strip() or None
DATA = {"HT": load("lineara", lambda d: d.id.startswith("HT") and tab_kind(d), lambda d: d.meta.scribe, lambda d: d.meta.findspot or None)}
for a in ("KN", "PY"): DATA[a] = load("damos", lambda d, a=a: d.id.startswith(a), lbhand, lbroom)
def topk(c, k=5):
    s = sorted(c.items(), key=lambda kv: (-kv[1], kv[0])); return frozenset(w for w, n in s if n >= s[min(k, len(s)) - 1][1]) if s else frozenset()
def design(T):
    n = len(T); iu = np.triu_indices(n, 1)
    drop = topk(collections.Counter(w for t in T for w in t["words"]))
    W = [t["words"] - drop for t in T]; I = [{w.split("-")[0] for w in t["words"]} for t in T]; F = [{w.split("-")[-1] for w in t["words"]} for t in T]
    def pairmat(fn):
        M = np.zeros((n, n)); 
        for i in range(n):
            for j in range(i + 1, n): M[i, j] = fn(i, j)
        return M[iu]
    jac = lambda A, B: len(A & B) / len(A | B) if (A | B) else 0.0
    Y = {"words": pairmat(lambda i, j: float(bool(W[i] & W[j]))), "initial": pairmat(lambda i, j: jac(I[i], I[j])), "final": pairmat(lambda i, j: jac(F[i], F[j]))}
    lab = {k: [t[k] for t in T] for k in ("hand", "room")}; goods = [t["goods"] for t in T]
    return Y, lab, goods, iu
def same(lab, iu):
    a = np.array([hash(x) if x is not None else 0 for x in lab]); none = np.array([x is None for x in lab])
    return ((a[:, None] == a[None, :]) & ~none[:, None] & ~none[None, :])[iu].astype(float)
def samegoods(goods, iu):
    n = len(goods); M = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n): M[i, j] = float(bool(goods[i] & goods[j]))
    return M[iu]
def fit(Y, X):
    A = np.column_stack([np.ones(len(X[0]))] + X); out = {}
    for k, y in Y.items(): out[k] = np.linalg.lstsq(A, y, rcond=None)[0][1:]
    return out
NAMES = ["hand", "room", "goods"]
def coefs(T):
    Y, lab, goods, iu = design(T)
    X = [same(lab["hand"], iu), same(lab["room"], iu), samegoods(goods, iu)]
    return fit(Y, X), (Y, lab, goods, iu, X)
res = {"tablets": {k: len(v) for k, v in DATA.items()}}
ht, (Y, lab, goods, iu, X) = coefs(DATA["HT"])
res["HT"] = {k: dict(zip(NAMES, [round(float(x), 4) for x in v])) for k, v in ht.items()}
# node-label permutations within Haghia Triada
perm = {k: {n: 0 for n in NAMES} for k in Y}
for _ in range(NPERM):
    for idx, nm in enumerate(NAMES):
        Xp = list(X)
        if nm == "goods": Xp[2] = samegoods([goods[i] for i in nrng.permutation(len(goods))], iu)
        else: Xp[idx] = same([lab[nm][i] for i in nrng.permutation(len(lab[nm]))], iu)
        b = fit(Y, Xp)
        for k in Y:
            if b[k][idx] >= ht[k][idx]: perm[k][nm] += 1
res["HT_perm_p"] = {k: {n: round((1 + v) / (1 + NPERM), 4) for n, v in d.items()} for k, d in perm.items()}
print("HT", res["HT"], res["HT_perm_p"], flush=True)
prof = sorted(collections.Counter(t["hand"] for t in DATA["HT"]).values(), reverse=True)
def matched_T(T):
    by = collections.defaultdict(list)
    for t in T: by[t["hand"]].append(t)
    out, used = [], set()
    for k in prof:
        c = sorted(h for h, v in by.items() if len(v) >= k and h not in used)
        if not c: return None
        h = rng.choice(c); used.add(h); out += rng.sample(by[h], k)
    return out
for a in ("KN", "PY"):
    vals = collections.defaultdict(list)
    for _ in range(DRAWS):
        M = matched_T(DATA[a])
        if not M: continue
        b, _ = coefs(M)
        for k, v in b.items():
            for i, nm in enumerate(NAMES): vals[(k, nm)].append(v[i])
    res[a] = {k: {nm: dict(mean=round(float(np.mean(vals[(k, nm)])), 4), p5=round(float(np.percentile(vals[(k, nm)], 5)), 4), p95=round(float(np.percentile(vals[(k, nm)], 95)), 4),
                         share_at_or_below_HT=round(float(np.mean(np.array(vals[(k, nm)]) <= res["HT"][k][nm])), 4)) for nm in NAMES} for k in Y}
    print(a, res[a], flush=True)
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/language_by_layer.json", "w"), indent=1)
