"""Plan P15 G1b/G6/G7 (owner, 9 Dec 20:54 local: "word type should also be part of it"). Adds a hidden CLASS for every
word type to the document-genre factor graph of co/factor_graph_lb.py, gated on Linear B gold classes (lb_gold: place,
person, title, function, goods, transaction, qualifier, religious).
Factors on a word type w with class c:
  slot:   sum over its occurrences of log P(slot features | c)  (next token: number / logogram / word / end; previous
          token; first word of the document; length in signs) - naive Bayes, add-one;
  genre:  LAM * sum over occurrences of log P(genre of that document | c);
  prior:  log P(c).
Documents: genre from the signature (calibrated on the OTHER site), the shared-word and room ties of G1 (c=2, e=0.5,
the weights tuned on Knossos), and, in the joint model, MU * sum over its labelled-or-predicted words of
log P(genre | class of the word).
Evaluation: 5 folds over gold word types (held-out types get no label anywhere; their documents keep everything else).
Models: slot only (the local baseline); slot + TRUE genres (upper bound); slot + inferred genres (G6); joint, two rounds
of genre <-> class updates (G6/G7). Reported: class accuracy (overall, per class) and genre accuracy and offering
recall at each site. Writes data/factor_graph_words_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, math, random, collections, sys, io, contextlib
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
with contextlib.redirect_stdout(io.StringIO()): import story_genres_lb as SLB
from lb_gold import GOLD
if _os.environ.get("GOLDSET") == "wide":   # hand key + series-format persons and places (lb_gold_series) + rare descriptive words; hand key wins
    import lb_gold_series as _S
    GOLD = {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}
import aegean
LAM = float(_os.environ.get("LAM", 1.0)); TYPEF = [f for f in _os.environ.get("TYPEF", "").split(",") if f]; SLOTW = float(_os.environ.get("SLOTW", 1.0)); NORM = float(_os.environ.get("NORM", 0)); MU = float(_os.environ.get("MU", 0.5)); C_W, E_R = 2.0, 0.5; C_W, E_R = (0.0, 0.0) if _os.environ.get("NOTIES") else (C_W, E_R)   # NOTIES=1 (Z380): kinds from the commodity signs alone, the setting the paper uses
rng = random.Random(11)
def room(f):
    if not f: return None
    m = re.match(r"(PY|KN),?\s*([^—\-]+)", f); return (m.group(1) + " " + m.group(2).strip().rstrip(",")) if m else None
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def kind(t): return "num" if t.kind.value == "numeral" else "logo" if t.kind.value == "logogram" else "word" if t.kind.value == "word" else "other"
D = []
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    t = SLB.truth(d.id)
    if not t or not any(x.kind.value in ("logogram", "word") for x in d.tokens): continue
    T = [x for x in d.tokens if x.kind.value != "separator"]; occ = []; firstw = True
    _ne = sum(1 for _i, _x in enumerate(T) if _x.kind.value == "word" and any(_u.kind.value == "numeral" for _u in T[_i + 1:_i + 3]))
    _lst = ("e:" + ("1" if _ne <= 1 else "2-3" if _ne <= 3 else "4-6" if _ne <= 6 else "7+"),) if _os.environ.get("LISTF") else ()  # G26: entries on the document
    for i, x in enumerate(T):
        if x.kind.value != "word" or not clean(x.text): continue
        nx = kind(T[i + 1]) if i + 1 < len(T) else "end"; pv = kind(T[i - 1]) if i else "start"
        L = min(len(x.text.split("-")), 4)
        occ.append((x.text, ("n:" + nx, "p:" + pv, "f:" + str(firstw), "l:" + str(L)) + _lst)); firstw = False
    # K6: TIEKEY=scribe ties documents by hand instead of room
    D.append(dict(id=d.id, site=d.id[:2], truth=t, sig=SLB.guess(d), room=(("hand " + str(getattr(d.meta, "scribe", ""))) if getattr(d.meta, "scribe", None) else None) if _os.environ.get("TIEKEY") == "scribe" else room(getattr(d.meta, "findspot", None)), occ=occ, words={w for w, _ in occ}))
GEN_ALL = sorted({x["truth"] for x in D} | {x["sig"] for x in D})
KEEP = float(_os.environ.get("KEEP", 1.0))  # G8: keep this share of documents (random, seed SEED) to thin Linear B
if KEEP < 1:
    _r = random.Random(int(_os.environ.get("SEED", 1))); D = [x for x in D if _r.random() < KEEP]
def density(docs):
    c = collections.Counter(w for x in docs for w in x["words"]); n = len(c)
    return dict(documents=len(docs), word_types=n, mean_docs_per_type=round(sum(c.values()) / max(1, n), 2), share_types_on_one_doc=round(sum(v == 1 for v in c.values()) / max(1, n), 3))
GEN = GEN_ALL; CLS = sorted(set(GOLD.values()))
# per-type features (G2/G10): sites (one or both), documents (1, 2-3, 4+), share of occurrences inside one-each runs
_tsites = collections.defaultdict(set); _tdocs = collections.Counter(); _trun = collections.Counter(); _tocc = collections.Counter()
for x in D:
    for w in x["words"]: _tsites[w].add(x["site"]); _tdocs[w] += 1
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    T = [t for t in d.tokens if t.kind.value != "separator"]; ent = []
    for i, t in enumerate(T):
        if t.kind.value == "word" and clean(t.text):
            one = any(u.kind.value == "numeral" and u.text == "1" for u in T[i + 1:i + 3]) and all(u.kind.value != "word" for u in T[i + 1:i + 2])
            ent.append((t.text, one))
    for j, (w, one) in enumerate(ent):
        _tocc[w] += 1
        if one and sum(o for _, o in ent[max(0, j - 2):j + 3]) >= 3: _trun[w] += 1
def tfeats(w):
    f = []
    if "xsite" in TYPEF: f.append("x:" + ("both" if len(_tsites[w]) > 1 else "one"))
    if "freq" in TYPEF: f.append("d:" + ("1" if _tdocs[w] <= 1 else "2-3" if _tdocs[w] <= 3 else "4+"))
    if "run" in TYPEF: f.append("r:" + ("yes" if _trun[w] * 2 >= max(1, _tocc[w]) else "no"))
    return f
gold_types = sorted(w for w in {w for x in D for w in x["words"]} if w in GOLD)
def calib(train):
    c = collections.defaultdict(collections.Counter)
    for x in train: c[x["sig"]][x["truth"]] += 1
    return {s: {g: math.log((c[s][g] + 1) / (sum(c[s].values()) + len(GEN))) for g in GEN} for s in GEN}
CAL = {"KN": calib([x for x in D if x["site"] == "PY"]), "PY": calib([x for x in D if x["site"] == "KN"])}
def infer_genres(docs, wclass=None, PGC=None, sweeps=8):
    """G1 inference (signature + shared-word + room ties) plus, if given, the class->genre factor."""
    occ = collections.defaultdict(list); inroom = collections.defaultdict(list)
    for i, x in enumerate(docs):
        for w in x["words"]: occ[w].append(i)
        if x["room"]: inroom[x["room"]].append(i)
    occ = {w: v for w, v in occ.items() if len(v) >= 2}; wof = [[w for w in x["words"] if w in occ] for x in docs]
    g = [max(GEN, key=lambda k: CAL[x["site"]][x["sig"]][k]) for x in docs]
    maj = lambda idx: collections.Counter(g[i] for i in idx).most_common(1)[0][0]
    for s in range(sweeps):
        h = {w: maj(v) for w, v in occ.items()}; rr = {f: maj(v) for f, v in inroom.items()}
        for i, x in enumerate(docs):
            sc = {}
            for k in GEN:
                v = CAL[x["site"]][x["sig"]][k] + C_W * sum(h[w] == k for w in wof[i]) + (E_R * (rr.get(x["room"]) == k) if x["room"] else 0)
                if wclass and PGC: v += MU * sum(PGC[wclass[w]][k] for w in x["words"] if w in wclass)
                sc[k] = v
            g[i] = max(sc, key=sc.get)
    return g
def tables(train_types, genre_of):
    slot = collections.defaultdict(collections.Counter); gen = collections.defaultdict(collections.Counter); pri = collections.Counter()
    tt = set(train_types)
    for i, x in enumerate(D):
        for w, fs in x["occ"]:
            if w in tt:
                c = GOLD[w]; pri[c] += 1
                for f in fs: slot[c][f] += 1
                gen[c][genre_of[i]] += 1
    tf = collections.defaultdict(collections.Counter)
    for w in tt:
        for f in tfeats(w): tf[GOLD[w]][f] += 1
    TV = {f for c in tf for f in tf[c]}
    TF = {c: {f: math.log((tf[c][f] + 1) / (sum(tf[c].values()) + max(1, len(TV)))) for f in TV} for c in CLS}
    V = {f for c in slot for f in slot[c]}
    LS = {c: {f: math.log((slot[c][f] + 1) / (sum(slot[c].values()) + len(V))) for f in V} for c in CLS}
    LG = {c: {g: math.log((gen[c][g] + 1) / (sum(gen[c].values()) + len(GEN))) for g in GEN} for c in CLS}
    LP = {c: math.log((pri[c] + 1) / (sum(pri.values()) + len(CLS))) for c in CLS}
    PGC = {c: {g: math.log((gen[c][g] + 1) / (sum(gen[c].values()) + len(GEN))) - math.log((sum(gen[k][g] for k in CLS) + 1) / (sum(sum(gen[k].values()) for k in CLS) + len(GEN))) for g in GEN} for c in CLS}
    return (LS, TF), LG, LP, PGC
def classify(types, LSTF, LG, LP, genre_of, lam):
    LS, TF = LSTF
    occs = collections.defaultdict(list)
    for i, x in enumerate(D):
        for w, fs in x["occ"]:
            if w in types: occs[w].append((i, fs))
    out = {}
    for w in types:
        n = len(occs[w]); scale = (NORM * math.log(1 + n) / n) if NORM else 1.0  # NORM: evidence grows with log(1+n), not n
        sc = {c: LP[c] + sum(TF[c].get(f, 0) for f in tfeats(w)) + scale * sum(SLOTW * sum(LS[c].get(f, 0) for f in fs) + (lam * LG[c][genre_of[i]] if lam else 0) for i, fs in occs[w]) for c in CLS}
        out[w] = max(sc, key=sc.get)
    return out
folds = [gold_types[k::5] for k in range(5)]
truth_g = [x["truth"] for x in D]
by_site = collections.defaultdict(list)
for i, x in enumerate(D): by_site[x["site"]].append(i)
def genres_all(wclass=None, PGC=None):
    g = [None] * len(D)
    for s, idx in by_site.items():
        gg = infer_genres([D[i] for i in idx], wclass, PGC)
        for i, k in zip(idx, gg): g[i] = k
    return g
G0 = genres_all()
res = collections.defaultdict(dict); preds = {m: {} for m in ("slot only", "slot + true genre", "slot + inferred genre", "joint")}
G_joint_all = []
for k, test in enumerate(folds):
    train = [w for w in gold_types if w not in set(test)]
    LS, LG, LP, PGC = tables(train, G0 if _os.environ.get("LGFROM") == "inferred" else truth_g)  # LGFROM=inferred: learn P(genre|class) on inferred genres, as at test time
    preds["slot only"].update(classify(test, LS, LG, LP, G0, 0))
    preds["slot + true genre"].update(classify(test, LS, LG, LP, truth_g, LAM))
    preds["slot + inferred genre"].update(classify(test, LS, LG, LP, G0, LAM))
    # joint: genres use training labels + current predictions for test words; two rounds
    wc = {w: GOLD[w] for w in train}; cur = classify(test, LS, LG, LP, G0, LAM); g = G0
    for _ in range(2):
        g = genres_all({**wc, **cur}, PGC); cur = classify(test, LS, LG, LP, g, LAM)
    preds["joint"].update(cur); G_joint_all.append(g)
out = dict(lg_from=_os.environ.get("LGFROM", "true"), goldset=_os.environ.get("GOLDSET", "hand"), keep=KEEP, density=density(D), gold_word_types=len(gold_types), lam=LAM, mu=MU, type_features=TYPEF, slot_weight=SLOTW, class_accuracy={}, per_class={}, genres={})
for m, p in preds.items():
    out["class_accuracy"][m] = round(sum(p[w] == GOLD[w] for w in p) / len(p), 3)
    out["per_class"][m] = {c: round(sum(1 for w in p if GOLD[w] == c and p[w] == c) / max(1, sum(GOLD[w] == c for w in p)), 3) for c in CLS}
def paired(a, b, n=10000):
    """sign-flip test on per-word differences in correctness (b minus a), 10,000 flips"""
    d = [(preds[b][w] == GOLD[w]) - (preds[a][w] == GOLD[w]) for w in preds[a]]; obs = sum(d); r = random.Random(5); ge = 0
    nz = [x for x in d if x]
    for _ in range(n): ge += sum(x if r.random() < 0.5 else -x for x in nz) >= obs
    return dict(gain_words=obs, changed_words=len(nz), p=round((ge + 1) / (n + 1), 4))
out["paired_tests"] = {"inferred genre vs slot only": paired("slot only", "slot + inferred genre"), "joint vs slot only": paired("slot only", "joint"), "true genre vs slot only": paired("slot only", "slot + true genre")}
base = collections.Counter(GOLD[w] for w in gold_types).most_common(1)[0]; out["commonest_class"] = [base[0], round(base[1] / len(gold_types), 3)]
def gstats(g):
    return {s: dict(accuracy=round(sum(g[i] == truth_g[i] for i in idx) / len(idx), 3), offerings_recall=round(sum(1 for i in idx if truth_g[i] == "offerings" and g[i] == "offerings") / max(1, sum(truth_g[i] == "offerings" for i in idx)), 3)) for s, idx in by_site.items()}
out["genres"]["G1 (no classes)"] = gstats(G0)
out["genres"]["joint (fold 1)"] = gstats(G_joint_all[0])
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/" + _os.environ.get("OUTF", "factor_graph_words_lb") + ".json", "w"), indent=1)
