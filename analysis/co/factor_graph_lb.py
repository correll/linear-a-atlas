"""Plan P15 G1: a factor graph over document genres, gated on Linear B (owner, 9 Dec 20:37 local: many clues in one
probabilistic graphical model). Hidden: genre g_d of every document; a 'home genre' h_w for every word found on two or
more documents; a 'room genre' r_f for every findspot. Factors: a * log P(true genre | signature) (calibrated on the
TRAINING site only, add-one); c * [g_d == h_w] for each word occurrence (documents sharing words pull together);
e * [g_d == r_f] (documents in one room pull together). No true genre is used at the test site: everything there is
unsupervised, as it must be for Linear A. Inference: iterated conditional modes from the signature start, with
annealed random sweeps (several restarts, best energy kept). Weights (c, e) are chosen on one site and tested on the
other (Knossos -> Pylos and Pylos -> Knossos). Baselines: signature alone; signature + room tie only (e > 0, c = 0);
words only. Writes data/factor_graph_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, math, random, collections, sys, io, contextlib
sys.path.insert(0, ROOT + "/analysis/co")
with contextlib.redirect_stdout(io.StringIO()): import story_genres_lb as SLB
import aegean
RESTARTS = int(_os.environ.get("RESTARTS", 3)); SWEEPS = int(_os.environ.get("SWEEPS", 12))
def room(f):
    if not f: return None
    m = re.match(r"(PY|KN),?\s*([^—\-]+)", f); return (m.group(1) + " " + m.group(2).strip().rstrip(",")) if m else None
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
D = []
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    t = SLB.truth(d.id)
    if not t or not any(x.kind.value in ("logogram", "word") for x in d.tokens): continue
    D.append(dict(site=d.id[:2], truth=t, sig=SLB.guess(d), room=(("hand " + str(getattr(d.meta, "scribe", ""))) if getattr(d.meta, "scribe", None) else None) if _os.environ.get("TIEKEY") == "scribe" else room(getattr(d.meta, "findspot", None)),  # K4: TIEKEY=scribe ties documents by hand instead of room
                  words={x.text for x in d.tokens if x.kind.value == "word" and clean(x.text)}))
GEN = sorted({x["truth"] for x in D})
def calib(train):
    c = collections.defaultdict(collections.Counter)
    for x in train: c[x["sig"]][x["truth"]] += 1
    return {s: {g: math.log((c[s][g] + 1) / (sum(c[s].values()) + len(GEN))) for g in GEN} for s in GEN}
def infer(docs, L, a, c, e, seed):
    rng = random.Random(seed); occ = collections.defaultdict(list); inroom = collections.defaultdict(list)
    for i, x in enumerate(docs):
        for w in x["words"]: occ[w].append(i)
        if x["room"]: inroom[x["room"]].append(i)
    HUB = int(_os.environ.get("HUB", 0))  # G33: words on more than HUB documents are left out of the tie (0 = keep all)
    CONC = float(_os.environ.get("CONC", 0))  # G34: keep words whose documents concentrate in one SIGNATURE genre (share >= CONC)
    conc = lambda v: max(collections.Counter(docs[i]["sig"] for i in v).values()) / len(v)
    occ = {w: v for w, v in occ.items() if len(v) >= 2 and (not HUB or len(v) <= HUB) and (not CONC or conc(v) >= CONC)}; wof = [[w for w in x["words"] if w in occ] for x in docs]
    g = [max(GEN, key=lambda k: L[x["sig"]][k]) for x in docs]
    def maj(idx):
        cc = collections.Counter(g[i] for i in idx); return cc.most_common(1)[0][0]
    best = None
    for r in range(RESTARTS):
        if r: g = [max(GEN, key=lambda k: L[x["sig"]][k]) if rng.random() < 0.7 else rng.choice(GEN) for x in docs]
        for s in range(SWEEPS):
            T = max(0.0, 1.0 - s / (SWEEPS * 0.6))
            h = {w: maj(v) for w, v in occ.items()}; rr = {f: maj(v) for f, v in inroom.items()}
            order = list(range(len(docs))); rng.shuffle(order)
            for i in order:
                x = docs[i]
                sc = {k: a * L[x["sig"]][k] + c * sum(h[w] == k for w in wof[i]) + (e * (rr.get(x["room"]) == k) if x["room"] else 0) for k in GEN}
                if T > 0 and rng.random() < 0.15 * T:
                    z = max(sc.values()); ps = {k: math.exp((v - z) / max(T, 0.05)) for k, v in sc.items()}; u = rng.random() * sum(ps.values())
                    for k, v in ps.items():
                        u -= v
                        if u <= 0: g[i] = k; break
                else: g[i] = max(sc, key=sc.get)
        h = {w: maj(v) for w, v in occ.items()}; rr = {f: maj(v) for f, v in inroom.items()}
        E = sum(a * L[x["sig"]][g[i]] + c * sum(h[w] == g[i] for w in wof[i]) + (e * (rr.get(x["room"]) == g[i]) if x["room"] else 0) for i, x in enumerate(docs))
        if best is None or E > best[0]: best = (E, list(g))
    return best[1]
acc = lambda docs, g: sum(x["truth"] == k for x, k in zip(docs, g)) / len(docs)
def recall(docs, g, genres=("people", "offerings")):
    return {k: round(sum(1 for x, y in zip(docs, g) if x["truth"] == k and y == k) / max(1, sum(x["truth"] == k for x in docs)), 3) for k in genres}
GRID_C = [float(x) for x in _os.environ.get("GRID_C", "0,0.25,0.5,1,2").split(",")]; GRID_E = [float(x) for x in _os.environ.get("GRID_E", "0,0.5,1,2,4").split(",")]
out = {}
for tr, te in [tuple(x.split(">")) for x in _os.environ.get("DIRS", "KN>PY,PY>KN").split(",")]:
    TR = [x for x in D if x["site"] == tr]; TE = [x for x in D if x["site"] == te]
    Ltr = calib(TR)  # tuning on the training site uses its own calibration (in-sample, as any tuning does)
    grid = {(c, e): acc(TR, infer(TR, Ltr, 1.0, c, e, 1)) for c in GRID_C for e in GRID_E}
    cb, eb = max(grid, key=grid.get)
    Lte = Ltr  # calibration transferred from the training site, as it will be to Linear A
    runs = {"signature only": (0, 0), "signature + room": (0, max(GRID_E, key=lambda e: grid[(0, e)])), "signature + words": (max(GRID_C, key=lambda c: grid[(c, 0)]), 0), "full (tuned)": (cb, eb)}
    res = {}
    for name, (c, e) in runs.items():
        gg = infer(TE, Lte, 1.0, c, e, 2); res[name] = dict(c=c, e=e, accuracy=round(acc(TE, gg), 3), recall=recall(TE, gg))
    out[f"{tr} -> {te}"] = dict(train_documents=len(TR), test_documents=len(TE), tuned=dict(c=cb, e=eb, train_accuracy=round(grid[(cb, eb)], 3)), test=res)
    print(tr, "->", te, json.dumps(res))
json.dump(out, open(ROOT + "/data/" + _os.environ.get("OUTF", "factor_graph_lb") + ".json", "w"), indent=1)
