"""P30 Z5 (pre-registered 10 Dec 2026 12:50Z; owner's rules 07:33 and 07:34 local): brute-force context-profile alignment
for RECURRING words only (word types in 2+ documents). Each type gets a profile = mean over its uses of 12 binary
context features (no word length). Search all 4,095 non-empty feature subsets for the k-nearest-neighbour (k=5,
leave-one-out) class vote:
  Linear B (evidence, not a gate): choose the subset on Knossos hand-key words, score it on Pylos, and the reverse;
  null = shuffled labels on the scoring archive (10,000).
  Linear A internal check (the minimum): recurring Linear A words with a known kind (green / light green on the Lexicon)
  - choose the subset by leave-one-out within them, with the selection repeated inside each permutation so the null
  carries the same search (1,000 permutations; the full search is in the null).
Then the 98 recurring unknown targets get a class vote from their 5 nearest known Linear A words under the chosen subset.
Writes data/z5_context_profiles.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys as _sys; _sys.path.insert(0, ROOT + "/analysis"); from support import support as _support   # Zakros tablets fix (pyaegean calls them stone vessels)
import json, re, sys, collections, itertools, random
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
FEATS = ["next_number", "next_commodity", "number_1", "number_10plus", "subunit", "people_sign", "livestock_sign",
         "prev_word", "prev_number", "first_word", "total_after", "on_tablet"]
UNITS = {"T", "V", "Z", "S", "M", "N", "P", "Q"}
def fam(x):
    m = re.match(r"\*\d+|[A-Z]+", x); return m.group(0) if m else x
PEOPLE = {"VIR", "MUL"}; LIV = {"OVIS", "CAP", "SUS", "BOS", "EQU", "*21", "*22", "*23", "*85"}
def profiles(docs, totals, isfrac, isunit, clean):
    P = collections.defaultdict(list); D = collections.defaultdict(set)
    for d in docs:
        T = list(d.tokens); W = [i for i, t in enumerate(T) if t.kind.value == "word"]
        tot = [i for i in W if T[i].text in totals]
        for i in W:
            w = T[i].text
            if not clean(w): continue
            f = dict.fromkeys(FEATS, 0)
            nx = T[i + 1] if i + 1 < len(T) else None
            f["next_number"] = int(nx is not None and nx.kind.value == "numeral")
            f["next_commodity"] = int(nx is not None and nx.kind.value == "logogram" and not isunit(nx.text))
            for u in T[i + 1:]:
                if u.kind.value == "word": break
                if u.kind.value == "numeral":
                    v = re.sub(r"[^0-9]", "", u.text)
                    if isfrac(u.text): f["subunit"] = 1
                    elif v: f["number_1"] |= int(v) == 1; f["number_10plus"] |= int(v) >= 10
                if u.kind.value == "logogram":
                    if isunit(u.text): f["subunit"] = 1
                    g = fam(u.text); f["people_sign"] |= g in PEOPLE; f["livestock_sign"] |= g in LIV
            pv = [t for t in T[:i] if t.kind.value in ("word", "numeral", "logogram")]
            f["prev_word"] = int(bool(pv) and pv[-1].kind.value == "word")
            f["prev_number"] = int(bool(pv) and pv[-1].kind.value == "numeral")
            f["first_word"] = int(i == W[0]); f["total_after"] = int(any(j > i for j in tot))
            f["on_tablet"] = int("tablet" in (_support(d) or "").lower())
            P[w].append([f[k] for k in FEATS]); D[w].add(d.id)
    return {w: np.mean(v, axis=0) for w, v in P.items() if len(D[w]) >= 2}, D
def knn_acc(X, y, subset, k=5, labels=None):
    Z = X[:, subset]; d = ((Z[:, None, :] - Z[None, :, :]) ** 2).sum(-1); np.fill_diagonal(d, np.inf)
    nb = np.argsort(d, axis=1, kind="stable")[:, :k]
    return nb
def vote(nb, y):
    out = []
    for row in nb:
        c = collections.Counter(y[row]); out.append(c.most_common(1)[0][0])
    return np.array(out)
# Z6 (DROPFEAT=on_tablet,...): features left out of the search; Z7 (NOCRIB=1): crib anchors left out of the Linear A reference
_DROP = {FEATS.index(f) for f in _os.environ.get("DROPFEAT", "").split(",") if f}
_KEEP = [i for i in range(len(FEATS)) if i not in _DROP]
SUBSETS = [list(s) for r in range(1, len(_KEEP) + 1) for s in itertools.combinations(_KEEP, r)]
def search(X, y):
    best = (-1, None, None)
    for s in SUBSETS:
        nb = knn_acc(X, y, s); a = (vote(nb, y) == y).mean()
        if a > best[0]: best = (a, s, nb)
    return best
lb_clean = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
out = {"features": FEATS}
LBD = list(aegean.load("damos")); ARCH = {}
for site in (() if _os.environ.get("LAONLY") else ("Knossos", "Pylos")):
    P, D = profiles([d for d in LBD if d.meta.site == site], {"to-so", "to-so-de", "to-sa", "to-so-pa"},
                    lambda x: False, lambda x: x in UNITS, lb_clean)
    W = [w for w in P if w in GOLD]; ARCH[site] = (np.array([P[w] for w in W]), np.array([GOLD[w] for w in W]), W)
rng = np.random.default_rng(int(_os.environ.get("SEED", 1))); out["Linear B (evidence)"] = {}
for a, b in (() if _os.environ.get("LAONLY") else (("Knossos", "Pylos"), ("Pylos", "Knossos"))):
    Xa, ya, _ = ARCH[a]; Xb, yb, _ = ARCH[b]
    acc_a, s, _ = search(Xa, ya); nb = knn_acc(Xb, yb, s); acc_b = (vote(nb, yb) == yb).mean()
    null = [(vote(nb, p) == p).mean() for p in (rng.permutation(yb) for _ in range(10000))]
    out["Linear B (evidence)"][f"{a} -> {b}"] = dict(n_choose=len(ya), n_score=len(yb), chosen=[FEATS[i] for i in s],
        acc_choose=round(float(acc_a), 3), acc_score=round(float(acc_b), 3), commonest=round(collections.Counter(yb).most_common(1)[0][1] / len(yb), 3),
        null_95=round(float(np.percentile(null, 95)), 3), p=round((1 + sum(x >= acc_b for x in null)) / 10001, 4))
    print(a, "->", b, out["Linear B (evidence)"][f"{a} -> {b}"], flush=True)
# Linear A
LAD = list(aegean.load("lineara"))
PA, DA = profiles(LAD, {"KU-RO", "PO-TO-KU-RO"}, lambda x: "⁄" in x or "≈" in x, lambda x: False, lb_clean)
LEX = {e["word"]: e for e in json.load(open(ROOT + "/data/lexicon.json"))}
# KNOWN=indep (amendment 12:58Z, before the full null): keep only known words with evidence that does not come from list
# position or usage (anchor, logogram, vessel name, arithmetic, derivation, findspot), since Z5's features are positional
INDEP = {"anchor", "name match", "logogram", "vessel name", "arithmetic", "derivation", "findspot"}
KNOWN = _os.environ.get("KNOWN", "all")
KN = [w for w in PA if LEX.get(w, {}).get("colour") in ("green", "lightgreen") and LEX[w].get("kind")
      and (KNOWN == "all" or INDEP & set(LEX[w].get("evidence") or []))]
if _os.environ.get("NOCRIB"):
    CRIBS = set(json.load(open(ROOT + "/data/w15_crib_defaults.json"))["contexts"]); KN = [w for w in KN if w not in CRIBS]
X = np.array([PA[w] for w in KN]); y = np.array([LEX[w]["kind"] for w in KN])
acc, s, nb = search(X, y); nulls = []
import time; t0 = time.time()
for _ in range(int(_os.environ.get("NPERM", 1000))):
    nulls.append(search(X, rng.permutation(y))[0])
    if time.time() - t0 > float(_os.environ.get("TBUDGET", 1e9)): break
if _os.environ.get("NULLOUT"):
    json.dump(dict(acc=float(acc), nulls=[float(x) for x in nulls]), open(ROOT + "/data/_scratch/" + _os.environ["NULLOUT"], "w")); print("null chunk", len(nulls), round(float(acc), 3)); sys.exit()
NF = _os.environ.get("NULLFILES")
if NF:
    nulls = [x for f in NF.split(",") for x in json.load(open(ROOT + "/data/_scratch/" + f))["nulls"]]
out["Linear A internal check"] = dict(n=len(KN), kinds=dict(collections.Counter(y)), chosen=[FEATS[i] for i in s], acc=round(float(acc), 3),
    commonest=round(collections.Counter(y).most_common(1)[0][1] / len(y), 3), null_95_with_search=round(float(np.percentile(nulls, 95)), 3),
    p=round((1 + sum(x >= acc for x in nulls)) / (1 + len(nulls)), 4), n_perm=len(nulls))
print("LA check", out["Linear A internal check"], flush=True)
TG = [w for w in json.load(open(ROOT + "/data/recurring_unknown_targets.json")) if w in PA]
Zk = X[:, s]; res = {}
for w in TG:
    z = PA[w][s]; d = ((Zk - z) ** 2).sum(1); o = np.argsort(d, kind="stable")[:5]
    c = collections.Counter(y[o]); k, n = c.most_common(1)[0]
    res[w] = dict(vote=k, of5=int(n), neighbours=[KN[i] for i in o], n_docs=len(DA[w]))
out["targets"] = res; out["target_votes"] = dict(collections.Counter(v["vote"] for v in res.values()))
json.dump(out, open(ROOT + "/data/z5_context_profiles" + ("" if KNOWN == "all" else "_" + KNOWN) + ("_nosupport" if _DROP else "") + ("_nocrib" if _os.environ.get("NOCRIB") else "") + ".json", "w"), indent=1, ensure_ascii=False)
print("targets", len(res), out["target_votes"])
