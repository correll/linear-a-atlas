"""Plan P15 G12 gate: can the word-class layer be learned INSIDE one archive from a Linear A-sized set of anchors?
Inside one Linear B archive, keep only an anchor set shaped like the Linear A anchors (20 persons, 10 places,
3 transaction words, 6 religious words, drawn at random from the wide key), hide every other label, learn slot tables
and P(inferred genre | class) from the anchors, then run EM over ALL unlabelled word types of the archive (soft counts
weighted ALPHA; anchors fixed; classes limited to the four anchor classes). Scored on the hidden key words of those four
classes, as accuracy and as balanced accuracy (mean recall over the four classes; chance 0.25, commonest-class rule 0.25). Compared: commonest class among them; anchors only (no EM); EM; EM without the genre factor. 5 anchor draws
per archive. Writes data/fg_anchor_em_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, math, random, collections, sys, io, contextlib
_os.environ["GOLDSET"] = "hand" if _os.environ.get("HANDONLY") else "wide"; _os.environ["KEEP"] = "1"   # P27 W4: HANDONLY=1 uses the hand key
src = open(ROOT + "/analysis/co/factor_graph_words_lb.py").read().split("folds = [gold_types")[0]
ns = {"__name__": "fgw", "__file__": ROOT + "/analysis/co/factor_graph_words_lb.py"}
sys.path.insert(0, ROOT + "/analysis/co")
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "fgw", "exec"), ns)
D, GOLD, GEN = ns["D"], ns["GOLD"], ns["GEN"]
if _os.environ.get("NOLEN"):   # P23 R4: drop the word-length slot feature everywhere
    for _x in D: _x["occ"] = [(w, tuple(f for f in fs if not f.startswith("l:"))) for w, fs in _x["occ"]]
ALPHA = float(_os.environ.get("ALPHA", 0.2)); MEANEV = float(_os.environ.get("MEANEV", 0)); ITERS = int(_os.environ.get("ITERS", 6)); DRAWS = int(_os.environ.get("DRAWS", 5))
SHAPE = json.loads(_os.environ.get("SHAPE", '{"person": 20, "place": 10, "transaction": 3, "religious": 6}')); C4 = list(SHAPE)
CAL = []  # (stated probability, correct, predicted class) of the anchors-only model, for G13 calibration
QS = bool(_os.environ.get("QSPREAD")); QVAL = {"KN": collections.defaultdict(set), "PY": collections.defaultdict(set)}
if QS:
    for _d in _ae_q.load("damos") if (_ae_q := __import__("aegean")) else []:
        if _d.id[:2] not in QVAL: continue
        _T = [x for x in _d.tokens if x.kind.value != "separator"]
        for _i, _x in enumerate(_T[:-1]):
            if _x.kind.value != "word": continue
            _a = _T[_i + 1]; _b = _T[_i + 2] if _i + 2 < len(_T) else None
            _v = _a.text if _a.kind.value == "numeral" else _b.text if (_a.kind.value == "logogram" and _b is not None and _b.kind.value == "numeral") else None
            if _v: QVAL[_d.id[:2]][_x.text].add(_v)
DROPATYP = int(_os.environ.get("DROPATYP", 0))
HW = float(_os.environ.get("HANDF", 0))   # P18 L2: weight of the hand-spread type feature (persons are written by more hands per document)
import aegean as _ae
SCR = {d.id: str(d.meta.scribe) for d in _ae.load("damos") if d.id[:2] in ("KN", "PY") and getattr(d.meta, "scribe", None)}
by_site = collections.defaultdict(list)
for i, x in enumerate(D): by_site[x["site"]].append(i)
G0 = [None] * len(D)
for s, idx in by_site.items():
    for i, k in zip(idx, ns["infer_genres"]([D[i] for i in idx])): G0[i] = k
def run(site, seed, em=True, genre=True):
    rng = random.Random(seed); idx = by_site[site]
    occ = collections.defaultdict(list)
    for i in idx:
        for w, fs in D[i]["occ"]: occ[w].append((i, fs))
    keyed = [w for w in occ if GOLD.get(w) in C4]
    def hf(w):
        if QS:   # P23 R19: the type feature is the R13 quantity spread instead of hand spread (h:hi = varies, h:lo = one value, h:na = no number)
            v = QVAL[site].get(w); return "h:na" if not v else "h:hi" if len(v) > 1 else "h:lo"
        ds = {D[i]["id"] for i, _ in occ[w]}; hs = [SCR[x] for x in ds if x in SCR]
        if len(hs) < 3: return "h:na"
        return "h:hi" if len(set(hs)) / len(hs) >= 0.5 else "h:lo"
    anchors = {}
    for c, n in SHAPE.items():
        pool = [w for w in keyed if GOLD[w] == c]; rng.shuffle(pool)
        for w in pool[:n]: anchors[w] = c
    test = [w for w in keyed if w not in anchors]
    if DROPATYP:   # P24 S14: drop the k least typical person anchors (positive-unlabelled held-out score, as S10 in co/pu_persons.py)
        pa = [w for w, c in anchors.items() if c == "person"]
        call = collections.Counter(f for v in occ.values() for _, fs in v for f in fs); nall = sum(call.values()); V = len(call)
        def held(w):
            ca = collections.Counter(f for x in pa if x != w for _, fs in occ[x] for f in fs); na = sum(ca.values())
            return sum(math.log((ca[f] + 1) / (na + V)) - math.log((call[f] + 1) / (nall + V)) for _, fs in occ[w] for f in fs) / len(occ[w])
        for w in sorted(pa, key=held)[:DROPATYP]: anchors.pop(w)
    post = {w: {c: float(c == anchors[w]) for c in C4} for w in anchors}
    def mstep(post):
        slot = collections.defaultdict(collections.Counter); gen = collections.defaultdict(collections.Counter); pri = collections.Counter(); hcnt = collections.defaultdict(collections.Counter)
        for w, p in post.items():
            wt = 1.0 if w in anchors else ALPHA
            for c, q in p.items():
                if q <= 0: continue
                pri[c] += wt * q; hcnt[c][hf(w)] += wt * q
                for i, fs in occ[w]:
                    gen[c][G0[i]] += wt * q
                    for f in fs: slot[c][f] += wt * q
        V = {f for c in slot for f in slot[c]}
        LS = {c: {f: math.log((slot[c][f] + 1) / (sum(slot[c].values()) + len(V))) for f in V} for c in C4}
        for c in C4:
            for h in ("h:hi", "h:lo", "h:na"): LS[c][h] = math.log((hcnt[c][h] + 1) / (sum(hcnt[c].values()) + 3))
        LG = {c: {g: math.log((gen[c][g] + 1) / (sum(gen[c].values()) + len(GEN))) for g in GEN} for c in C4}
        LP = {c: math.log((pri[c] + 1) / (sum(pri.values()) + len(C4))) for c in C4}
        return LS, LG, LP
    def estep(LS, LG, LP, words):
        out = {}
        for w in words:
            k = (MEANEV / len(occ[w])) if MEANEV else 1.0   # G28: mean evidence per use (times MEANEV), so frequent words do not pile up evidence
            sc = {c: LP[c] + (HW * LS[c][hf(w)] if HW else 0) + k * sum(sum(LS[c].get(f, 0) for f in fs) + (LG[c][G0[i]] if genre else 0) for i, fs in occ[w]) for c in C4}
            z = max(sc.values()); e = {c: math.exp(v - z) for c, v in sc.items()}; s = sum(e.values()); out[w] = {c: v / s for c, v in e.items()}
        return out
    tabs = mstep(post); unl = [w for w in occ if w not in anchors]
    if em:
        for _ in range(ITERS):
            post = {**{w: {c: float(c == anchors[w]) for c in C4} for w in anchors}, **estep(*tabs, unl)}; tabs = mstep(post)
    pred = estep(*tabs, test)
    hit = sum(max(pred[w], key=pred[w].get) == GOLD[w] for w in test)
    base = collections.Counter(GOLD[w] for w in test).most_common(1)[0]
    rec = [sum(1 for w in test if GOLD[w] == c and max(pred[w], key=pred[w].get) == c) / n for c in C4 if (n := sum(GOLD[w] == c for w in test))]
    CAL.extend((max(pred[w].values()), max(pred[w], key=pred[w].get) == GOLD[w], max(pred[w], key=pred[w].get)) for w in test) if (em is False and genre) else None
    return dict(test=len(test), acc=hit / len(test), commonest=base[1] / len(test), balanced=sum(rec) / len(rec),
                pshare=sum(max(pred[w], key=pred[w].get) == "person" for w in test) / len(test))
out = {}
for site in ("PY", "KN"):
    rows = {m: [run(site, s, **kw) for s in range(DRAWS)] for m, kw in (("anchors only", dict(em=False)), ("EM", {}), ("EM, no genre factor", dict(genre=False)))}
    out[site] = {m: dict(mean_acc=round(sum(r["acc"] for r in v) / len(v), 3), balanced=round(sum(r["balanced"] for r in v) / len(v), 3), person_share=round(sum(r["pshare"] for r in v) / len(v), 3), per_draw=[round(r["acc"], 3) for r in v]) for m, v in rows.items()}
    out[site]["commonest"] = round(rows["EM"][0]["commonest"], 3); out[site]["test_words"] = rows["EM"][0]["test"]
# G13: isotonic calibration (pool adjacent violators) of stated probability -> hit rate, per predicted class
def pav(pts):
    pts = sorted(pts); blocks = [[p, int(c), 1] for p, c in pts]; out = []
    for b in blocks:
        out.append(b)
        while len(out) > 1 and out[-2][1] / out[-2][2] > out[-1][1] / out[-1][2]:
            a, c = out.pop(), out.pop(); out.append([c[0], a[1] + c[1], a[2] + c[2]])
    return [[round(b[0], 4), round(b[1] / b[2], 3), b[2]] for b in out]
calib = {c: pav([(p, ok) for p, ok, k in CAL if k == c]) for c in C4}
print(json.dumps(out, indent=1)); json.dump(dict(calibration_isotonic=calib, alpha=ALPHA, iters=ITERS, anchor_shape=SHAPE, results=out), open(ROOT + "/data/" + _os.environ.get("OUTF", "fg_anchor_em_lb") + ".json", "w"), indent=1)
