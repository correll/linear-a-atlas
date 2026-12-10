"""Plan P23 R31 (pre-registered 06:30Z): a fresh test of R29 (quantity spread + final-sign sibling, no length) on a
different split. Pylos, leave-one-SERIES-out: for each series (letters of the document id, e.g. An, Cn, Eb), test words
are wide-key words found only on that series' documents; training words are classed words not found on it, with their
features from the other documents. Naive Bayes (person / place / other), add-one. Compared with each held-out series'
commonest class. Passes if the mean accuracy over series with 10+ test words beats the mean commonest-class rate.
Writes data/series_holdout_py.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, math, collections, sys
sys.path.insert(0, ROOT + "/analysis"); import aegean
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = GOLD if _os.environ.get('HANDONLY') else {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}   # P27 W8
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def cls(w): g = GOLD.get(w); return None if g is None else g if g in ("person", "place") else "other"
def stem(w): return tuple(w.split("-")[:-1])
docs = []
for d in aegean.load("damos"):
    if d.id[:2] != "PY": continue
    m = re.match(r"PY\s*([A-Z][a-z]?)", d.id); 
    if not m: continue
    T = [x for x in d.tokens if x.kind.value != "separator"]; U = []
    for i, x in enumerate(T):
        if x.kind.value != "word" or not clean(x.text): continue
        a = T[i + 1] if i + 1 < len(T) else None; b = T[i + 2] if i + 2 < len(T) else None
        v = a.text if a is not None and a.kind.value == "numeral" else b.text if (a is not None and a.kind.value == "logogram" and b is not None and b.kind.value == "numeral") else None
        U.append((x.text, v))
    docs.append((m.group(1), U))
ALLW = {w for _, U in docs for w, _ in U}; sc = collections.Counter(stem(w) for w in ALLW)
SIB = {w: "yes" if sc[stem(w)] > 1 else "no" for w in ALLW}
def feats(dd):
    V = collections.defaultdict(set); seen = set()
    for _, U in dd:
        for w, v in U:
            seen.add(w)
            if v: V[w].add(v)
    return {w: ("na" if not V[w] else "fixed" if len(V[w]) == 1 else "varies", SIB[w]) for w in seen}
series = sorted({s for s, _ in docs}); out = dict(series={})
for s in series:
    inn = [x for x in docs if x[0] == s]; oth = [x for x in docs if x[0] != s]
    Fi, Fo = feats(inn), feats(oth)
    test = [w for w in Fi if w not in Fo and cls(w)]; train = [w for w in Fo if cls(w)]
    if len(test) < 10: continue
    py = collections.Counter(cls(w) for w in train); J = [collections.Counter((Fo[w][j], cls(w)) for w in train) for j in (0, 1)]
    ok = 0
    for w in test:
        scr = {k: math.log(py[k] + 1) + sum(math.log((J[j][(Fi[w][j], k)] + 1) / (py[k] + 3)) for j in (0, 1)) for k in ("person", "place", "other")}
        ok += max(scr, key=scr.get) == cls(w)
    com = collections.Counter(cls(w) for w in test).most_common(1)[0]
    out["series"][s] = dict(test_words=len(test), accuracy=round(ok / len(test), 3), commonest=[com[0], round(com[1] / len(test), 3)])
    print(s, out["series"][s])
R = out["series"].values()
out["mean_accuracy"] = round(sum(r["accuracy"] for r in R) / len(R), 3); out["mean_commonest"] = round(sum(r["commonest"][1] for r in R) / len(R), 3)
out["passes"] = out["mean_accuracy"] > out["mean_commonest"]; print(out["mean_accuracy"], out["mean_commonest"], out["passes"])
json.dump(out, open(ROOT + "/data/series_holdout_py" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1)
