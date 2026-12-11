"""Z144 (pre-registered in CLAUDE.md before this code): the corpus-wide joint reading, learned on Linear A alone.
Hidden kind per word type; occurrences and types emit observed features; list-mates coupled by beta; mean-field
variational EM; leave-one-out on the 42 labelled Linear A words. CORPUS=lb runs the same pipeline on Linear B (reported only).
Writes data/z144_corpus_em_<corpus>.json and data/_scratch/z144_map_input_<corpus>.json (for the CP-SAT step)."""
import os, sys, re, json, collections
import numpy as np, aegean
from scipy import sparse
from scipy.stats import binomtest
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"; HERE = ROOT + "/analysis"; sys.path.insert(0, HERE)
CORPUS = os.environ.get("CORPUS", "la")
K = ["person", "place", "transaction", "religious", "goods"]; KI = {k: i for i, k in enumerate(K)}
src = open(HERE + "/kind_calibration.py").read(); g = {"__name__": "z144", "__file__": HERE + "/kind_calibration.py"}
exec(src[:src.index("if __name__")], g)
# ---------- corpus, labels, clamps
if CORPUS == "la":
    _, Y, W = g["la_data"](); LABEL = dict(zip(W, Y))
    SETTLED = {"KU-RO": "transaction", "PO-TO-KU-RO": "transaction", "KI-RO": "transaction"}
    for p in ["PA-I-TO", "SU-KI-RI-TA", "TU-RU-SA", "A-DI-KI-TE", "A-DI-KI-TE-TE", "I-DA", "SE-TO-I-JA", "PA-SE-JA", "KU-PA-RI", "RI-RU-MA"]: SETTLED[p] = "place"
    OBJ = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
    def register(d):
        o = OBJ.get(d.id) or {}; obj = (o.get("object") or "").lower()
        return "relig" if o.get("group") == "Religious / votive" or re.search(r"libation|stone vessel|ladle|figurine", obj) else "admin"
    docs = [d for d in aegean.load("lineara")]
    def fam(t):
        b = re.split(r"[+:;\[\]]", t)[0].strip()
        if re.match(r"^(GRA|VIN|OLE|\*?OLIV|NI)$", b): return "food"
        if re.match(r"^\*?(21|22|23|85)[FM]?$|^CAP$", b): return "livestock"
        if re.match(r"^VIR|^MUL", b): return "people"
        return "commodities"
else:
    _, Y, W = g["lb_data"](); LABEL = dict(zip(W, Y)); SETTLED = {}
    def register(d): return "admin"
    docs = [d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY") and (d.meta.support or "") == "tablet"]
    FOOD = {"GRA", "HORD", "FAR", "VIN", "OLE", "OLIV", "NI"}; LIVE = {"OVIS", "CAP", "BOS", "SUS", "EQU"}
    def fam(t):
        b = re.split(r"[+:;\[\]]", t)[0].strip()
        return "food" if b in FOOD else "livestock" if b in LIVE else "people" if b in ("VIR", "MUL") else "commodities"
ok = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
def nb(v): return "none" if v is None else "1" if v <= 1 else "2-9" if v < 10 else "10-99" if v < 100 else "100+"
occ, pairs = [], collections.Counter(); tdocs, tsites, tscr = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set)
for d in docs:
    T = [t for t in d.tokens if t.kind.value in ("word", "numeral", "logogram")]
    WI = [i for i, t in enumerate(T) if t.kind.value == "word" and ok(t.text)]
    if not WI: continue
    reg = register(d); prev_entry = None
    for n, i in enumerate(WI):
        w = T[i].text; nx = T[i + 1] if i + 1 < len(T) else None
        lg = fam(nx.text) if nx is not None and nx.kind.value == "logogram" else "none"
        j = i + 1 + (lg != "none"); v = None
        while j < len(T) and T[j].kind.value == "numeral":
            m = re.match(r"\d+", T[j].text)
            if m: v = (v or 0) + int(m.group())
            j += 1
        entry = v is not None
        slot = "entry" if entry else "heading" if n == 0 else "beforelogo" if lg != "none" else "last" if n == len(WI) - 1 else "other"
        occ.append((w, slot, nb(v), lg, reg))
        if entry and prev_entry is not None and prev_entry != w: pairs[tuple(sorted((prev_entry, w)))] += 1
        prev_entry = w if entry else None
        tdocs[w].add(d.id); tsites[w].add(d.meta.site); (tscr[w].add(d.meta.scribe) if d.meta.scribe else None)
if os.environ.get("REPEATED"):   # Z145: only word types on 2+ documents
    keep = {w for w in tdocs if len(tdocs[w]) >= 2}
    occ = [o for o in occ if o[0] in keep]; pairs = collections.Counter({p: c for p, c in pairs.items() if p[0] in keep and p[1] in keep})
    tdocs = {w: v for w, v in tdocs.items() if w in keep}
TYPES = sorted(tdocs); TI = {w: i for i, w in enumerate(TYPES)}; N = len(TYPES)
OF = [("slot", ["entry", "heading", "beforelogo", "last", "other"]), ("nb", ["none", "1", "2-9", "10-99", "100+"]),
      ("fam", ["food", "livestock", "commodities", "people", "none"]), ("reg", ["admin", "relig"])]
O_t = np.array([TI[o[0]] for o in occ]); O_v = [np.array([vals.index(o[1 + f]) for o in occ]) for f, (_, vals) in enumerate(OF)]
def b3(n, cuts): return 0 if n <= cuts[0] else 1 if n <= cuts[1] else 2
T_v = [np.array([b3(len(tdocs[w]), (1, 3)) for w in TYPES]), np.array([b3(len(tsites[w]), (1, 2)) for w in TYPES]),
       np.array([0 if not tscr[w] else 1 if len(tscr[w]) == 1 else 2 for w in TYPES])]
A = sparse.lil_matrix((N, N))
for (a, b), c in pairs.items(): A[TI[a], TI[b]] += c; A[TI[b], TI[a]] += c
A = A.tocsr()
OCC_M = sparse.csr_matrix((np.ones(len(occ)), (np.arange(len(occ)), O_t)), shape=(len(occ), N))
def run(clamp, beta, seed, iters=40):
    rng = np.random.default_rng(seed); q = rng.dirichlet(np.ones(len(K)), N)
    cl = np.array([TI[w] for w in clamp]); cq = np.zeros((len(cl), len(K)))
    for r, w in enumerate(clamp): cq[r, KI[clamp[w]]] = 1
    if len(cl): q[cl] = cq
    for _ in range(iters):
        qo = OCC_M @ q   # per occurrence
        LL = np.zeros((N, len(K)))
        for f, (_, vals) in enumerate(OF):
            cnt = np.zeros((len(K), len(vals)))
            for v in range(len(vals)): cnt[:, v] = qo[O_v[f] == v].sum(0)
            th = np.log((cnt + 1) / (cnt.sum(1, keepdims=True) + len(vals)))
            LL += (OCC_M.T @ th[:, O_v[f]].T)
        for f, arr in enumerate(T_v):
            cnt = np.zeros((len(K), 3))
            for v in range(3): cnt[:, v] = q[arr == v].sum(0)
            th = np.log((cnt + 1) / (cnt.sum(1, keepdims=True) + 3)); LL += th[:, arr].T
        LL += np.log((q.sum(0) + 1) / (N + len(K)))
        for _ in range(5):
            Z = LL + beta * (A @ q); Z -= Z.max(1, keepdims=True); qn = np.exp(Z); qn /= qn.sum(1, keepdims=True)
            if len(cl): qn[cl] = cq
            q = qn
    ent = -(q * np.log(q + 1e-12)).sum()
    elbo = float((q * LL).sum() + .5 * beta * (q * (A @ q)).sum() + ent)
    return q, elbo, LL
POS = {"entry": {"person": .45, "place": .25, "goods": .15, "transaction": .15}, "heading": {"place": .3, "transaction": .3, "person": .2, "goods": .2}}
def posprior(w):
    s = collections.Counter()
    for o in occ:
        if o[0] != w: continue
        p = POS.get(o[1], {k: .25 for k in ("person", "place", "transaction", "goods")})
        for k, v in p.items(): s[k] += np.log(v)
    return max(s, key=s.get)
LABW = [w for w in W if w in TI]
SL = os.environ.get("SLICE"); LOOW = LABW[slice(*map(int, SL.split(":")))] if SL else LABW
import time as _t; _t0 = _t.time()
res = {"beta0.8": [], "beta0": []}; B0, B1, agree = [], [], []
for h in LOOW:
    clamp = {**{w: LABEL[w] for w in LABW if w != h}, **{w: k for w, k in SETTLED.items() if w in TI and w != h}}
    for beta, key in ((0.8, "beta0.8"), (0.0, "beta0")):
        outs = [run(clamp, beta, 1440 + s) for s in range(5)]
        preds = [K[int(o[0][TI[h]].argmax())] for o in outs]; best = max(outs, key=lambda o: o[1])
        res[key].append(K[int(best[0][TI[h]].argmax())])
        if key == "beta0.8": agree.append(len(set(preds)) == 1)
    oth = collections.Counter(LABEL[w] for w in LABW if w != h); B0.append(oth.most_common(1)[0][0]); B1.append(posprior(h))
truth = [LABEL[w] for w in LOOW]
acc = lambda P: float(np.mean([a == b for a, b in zip(P, truth)]))
out = dict(corpus=CORPUS, types=N, occurrences=len(occ), list_mate_pairs=len(pairs), labelled=len(LABW),
           acc_model=acc(res["beta0.8"]), acc_beta0=acc(res["beta0"]), acc_B0_majority=acc(B0), acc_B1_position=acc(B1),
           starts_all_agree=float(np.mean(agree)))
better = "B0" if out["acc_B0_majority"] >= out["acc_B1_position"] else "B1"; BB = B0 if better == "B0" else B1
b = sum(m == t and x != t for m, x, t in zip(res["beta0.8"], BB, truth)); c = sum(m != t and x == t for m, x, t in zip(res["beta0.8"], BB, truth))
out.update(better_baseline=better, model_only_right=b, baseline_only_right=c, p_mcnemar=float(binomtest(b, b + c, .5, alternative="greater").pvalue) if b + c else 1.0)
out["PASS"] = out["acc_model"] >= max(out["acc_B0_majority"], out["acc_B1_position"]) + .05 and out["p_mcnemar"] < .05 and out["starts_all_agree"] >= .8
out["per_word"] = [dict(word=w, truth=t, model=m, beta0=z, majority=x0, position=x1) for w, t, m, z, x0, x1 in zip(LOOW, truth, res["beta0.8"], res["beta0"], B0, B1)]
json.dump(out, open(ROOT + (f"/data/_scratch/z144_{CORPUS}_slice_{SL.replace(':','_')}.json" if SL else (f"/data/z145_recurring_em_{CORPUS}.json" if os.environ.get("REPEATED") else f"/data/z144_corpus_em_{CORPUS}.json")), "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "per_word"}, indent=1))
if SL: sys.exit(0)
# full fit with every label clamped: marginals and the MAP input for CP-SAT
clamp = {**{w: LABEL[w] for w in LABW}, **{w: k for w, k in SETTLED.items() if w in TI}}
outs = [run(clamp, 0.8, 1440 + s) for s in range(5)]; q, elbo, LL = max(outs, key=lambda o: o[1])
json.dump(dict(kinds=K, types=TYPES, unary=LL.round(4).tolist(), beta=0.8, pairs=[[TI[a], TI[b], c] for (a, b), c in pairs.items()],
               clamp={TI[w]: KI[k] for w, k in clamp.items()}, q=q.round(4).tolist()), open(ROOT + (f"/data/_scratch/z145_map_input_{CORPUS}.json" if os.environ.get("REPEATED") else f"/data/_scratch/z144_map_input_{CORPUS}.json"), "w"))
