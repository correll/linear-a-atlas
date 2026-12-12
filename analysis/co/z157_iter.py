"""Z157 iterations (development on Girsu only; z157.py stays as pre-registered). Knobs by environment:
  BG=emp|flat     background for the per-use likelihood ratio (Z157 used emp)
  NCAP=n          cap a word's evidence at n goods-slot uses (0 = no cap)
  ABW=x           weight of the abundance term
  REL=x           weight of the relational lore (data/lore/sumerian/goods_relations.json); 0 = unary only
  T=n             candidates per concept for the relational program
Usage: z157_iter.py dev|test [sizes] ; prints hit / family hit for the full arm and the shuffled control."""
import os, sys, json, math, random, collections
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z157 as Z
E = lambda k, d: type(d)(os.environ.get(k, d))
BG, NCAP, ABW, REL, T = E("BG", "flat"), E("NCAP", 20), E("ABW", 1.0), E("REL", 0.0), E("T", 20)
RELS = [tuple(p) for p in json.load(open(Z.ROOT + "/data/lore/sumerian/goods_relations.json"))["pairs"]]

def unary(occ, concepts, use_profile=True, use_abund=True):
    g = [o for o in occ if o["gslot"]]
    bg = collections.Counter((o["meas"], o["size"]) for o in g); nbg = sum(bg.values())
    if BG == "flat": pbg = lambda m, s: 1.0 / (len(Z.MEAS) * len(Z.SIZES))
    else: pbg = lambda m, s: (bg[(m, s)] + 1) / (nbg + len(Z.MEAS) * len(Z.SIZES))
    pcs = len(g) / max(1, len(occ))
    by = collections.defaultdict(list)
    for o in occ: by[o["w"]].append(o)
    docs = {w: {o["doc"] for o in L} for w, L in by.items()}
    gs = {w: sum(o["gslot"] for o in L) for w, L in by.items()}
    words = sorted(w for w in by if len(docs[w]) >= 2 and gs[w] >= 2)
    names = sorted(concepts); Sm = np.zeros((len(words), len(names))); prof = {c: Z.profile(concepts[c]) for c in names}
    for i, w in enumerate(words):
        L = by[w]; ng = gs[w]; nn = len(L) - ng; sc = min(1.0, NCAP / ng) if NCAP else 1.0
        slot = sc * (ng * math.log(Z.P_SLOT / pcs) + nn * math.log((1 - Z.P_SLOT) / (1 - pcs)))
        share = ng / max(1, len(g)); band = 2 if share >= 0.02 else 1 if share >= 0.002 else 0
        for j, c in enumerate(names):
            pm, ps = prof[c]; s = slot
            if use_profile: s += sc * sum(math.log(pm[o["meas"]] * ps[o["size"]] / pbg(o["meas"], o["size"])) for o in L if o["gslot"])
            if use_abund and "abundance" in concepts[c]:
                d = abs(band - Z.BANDS.index(concepts[c]["abundance"])); s += ABW * math.log([0.7, 0.25, 0.05][d])
            Sm[i, j] = s
    ndoc = len({o["doc"] for o in occ})
    return words, names, Sm, docs, ndoc

def assoc(w1, w2, docs, ndoc):
    a, b = docs[w1], docs[w2]; sh = len(a & b); ex = len(a) * len(b) / ndoc
    return max(0.0, min(3.0, math.log((sh + 0.5) / (ex + 0.5))))

def solve_rel(words, names, Sm, docs, ndoc, require, rels, k=Z.K):
    """unary + relational program over the top-T candidates of each concept"""
    nc = len(names); cand = set()
    for j in range(nc):
        for i in np.argsort(-Sm[:, j])[:T]: cand.add((int(i), j))
    cand = sorted(cand); idx = {p: n for n, p in enumerate(cand)}; obj = [Sm[i, j] for i, j in cand]
    ys = []
    if REL > 0:
        jn = {c: j for j, c in enumerate(names)}
        for c1, c2 in rels:
            if c1 not in jn or c2 not in jn: continue
            j1, j2 = jn[c1], jn[c2]
            for (i1, a) in [p for p in cand if p[1] == j1]:
                for (i2, b) in [p for p in cand if p[1] == j2]:
                    if i1 == i2: continue
                    r = assoc(words[i1], words[i2], docs, ndoc)
                    if r > 0: ys.append((idx[(i1, a)], idx[(i2, b)], REL * r))
    nx, ny = len(cand), len(ys); n = nx + ny; c = -np.array(obj + [y[2] for y in ys])
    wi = sorted({i for i, _ in cand}); rows = len(wi) + 2 * nc + 2 * ny
    A = lil_matrix((rows, n)); lo = np.zeros(rows); hi = np.zeros(rows); r = 0
    for i in wi:
        for jj in range(nc):
            if (i, jj) in idx: A[r, idx[(i, jj)]] = 1
        lo[r], hi[r] = 0, 1; r += 1
    for jj in range(nc):
        for (i, j2) in cand:
            if j2 == jj: A[r, idx[(i, j2)]] = 1
        lo[r], hi[r] = (1 if require[jj] else 0), k; r += 1
    for m, (p, q, _) in enumerate(ys):
        A[r, nx + m] = 1; A[r, p] = -1; lo[r], hi[r] = -np.inf, 0; r += 1
        A[r, nx + m] = 1; A[r, q] = -1; lo[r], hi[r] = -np.inf, 0; r += 1
    A = A[:r]; lo = lo[:r]; hi = hi[:r]
    res = milp(c, constraints=LinearConstraint(A.tocsr(), lo, hi), integrality=np.r_[np.ones(nx), np.zeros(ny)],
               bounds=Bounds(0, 1), options=dict(time_limit=120))
    x = np.zeros_like(Sm)
    if res.x is not None:
        for (i, j), v in zip(cand, res.x[:nx]):
            if v > 0.5: x[i, j] = 1
    return x, res.status

def run_arm(occ, G, name, rng=None, rels=None):
    rels = RELS if rels is None else rels
    if name == "full": C = Z.PRES
    elif name == "nopres": C = {**Z.PRES, **Z.ABS}
    elif name == "shuffled":
        keys = sorted(Z.PRES); specs = [Z.PRES[k] for k in keys]; rng.shuffle(specs)
        C = {k: dict(s, family=Z.PRES[k]["family"]) for k, s in zip(keys, specs)}
    w, n, Sm, docs, ndoc = unary(occ, C, use_abund=(name != "nopres"))
    req = [name != "nopres"] * len(n)
    if name == "greedy": x, st = Z.greedy(Sm), 0
    else: x, st = solve_rel(w, n, Sm, docs, ndoc, req, rels)
    r = Z.evaluate(w, n, Sm, x, G, Z.FAM, set(Z.PRES)); r["status"] = int(st); return r

if __name__ == "__main__":
    which = sys.argv[1]; sizes = [int(s) if s != "all" else None for s in (sys.argv[2] if len(sys.argv) > 2 else "34,all").split(",")]
    arms = os.environ.get("ARMS", "full,nopres,shuffled").split(","); nsh = E("NSH", 20)
    occ, lem = Z.build(); G = Z.gold(lem)
    O = [o for o in occ if (o["archive"] == "Girsu") == (which == "dev")]; docs = sorted({o["doc"] for o in O}); res = {}
    for n in sizes:
        R = collections.defaultdict(list)
        for seed in ([0] if n is None else range(5)):
            rng = random.Random(1000 * (n or 0) + seed); keep = set(docs) if n is None else set(rng.sample(docs, n))
            Os = [o for o in O if o["doc"] in keep]
            for a in arms:
                if a == "shuffled": R[a].append(np.mean([run_arm(Os, G, a, rng)["hit"] for _ in range(nsh if n is None else 5)])); continue
                r = run_arm(Os, G, a); R[a].append(r["hit"]); R[a + "_fam"].append(r["fam_hit"])
                if a == "full" and n is None: res["per"] = r["per"]
        res[str(n or "all")] = {a: round(float(np.mean(v)), 3) for a, v in R.items()}
        print(which, n or "all", res[str(n or "all")], flush=True)
    if os.environ.get("OUT"): json.dump(dict(knobs=dict(BG=BG, NCAP=NCAP, ABW=ABW, REL=REL, T=T), which=which, res=res), open(os.environ["OUT"], "w"), ensure_ascii=False, indent=1)
    if os.environ.get("PER"): print(res.get("per"))

def solve_qap(words, names, Sm, docs, ndoc, rels, lam, T=15, time_limit=120):
    """each concept exactly one word, words distinct; objective unary + lam * assoc over related concept pairs.
    Tight linearisation: for related (c, c') and candidate p of c, sum_q y_pq <= x_p and sum_p y_pq <= x_q."""
    nc = len(names); jn = {c: j for j, c in enumerate(names)}
    cand = {j: [int(i) for i in np.argsort(-Sm[:, j])[:T]] for j in range(nc)}
    X = [(i, j) for j in range(nc) for i in cand[j]]; xi = {p: n for n, p in enumerate(X)}
    Y = []
    for c1, c2 in rels:
        if c1 not in jn or c2 not in jn or lam <= 0: continue
        j1, j2 = jn[c1], jn[c2]
        for i1 in cand[j1]:
            for i2 in cand[j2]:
                if i1 != i2: Y.append((xi[(i1, j1)], xi[(i2, j2)], lam * assoc(words[i1], words[i2], docs, ndoc), (j1, j2)))
    Y = [y for y in Y if y[2] > 0]
    nx, ny = len(X), len(Y); c = -np.array([Sm[i, j] for i, j in X] + [y[2] for y in Y])
    rows = []; lo = []; hi = []
    for j in range(nc): rows.append({xi[(i, j)]: 1 for i in cand[j]}); lo.append(1); hi.append(1)
    for i in sorted({i for i, _ in X}):
        rows.append({xi[(i, j)]: 1 for j in range(nc) if (i, j) in xi}); lo.append(0); hi.append(1)
    agg = collections.defaultdict(dict)
    for m, (p, q, _, (j1, j2)) in enumerate(Y):
        agg[(p, j2)][nx + m] = 1; agg[(q, j1)][nx + m] = 1
    for (p, _), d in agg.items():
        d = dict(d); d[p] = d.get(p, 0) - 1; rows.append(d); lo.append(-np.inf); hi.append(0)
    A = lil_matrix((len(rows), nx + ny))
    for r, d in enumerate(rows):
        for k, v in d.items(): A[r, k] = v
    res = milp(c, constraints=LinearConstraint(A.tocsr(), np.array(lo), np.array(hi)), integrality=np.r_[np.ones(nx), np.zeros(ny)],
               bounds=Bounds(0, 1), options=dict(time_limit=time_limit))
    x = np.zeros_like(Sm)
    if res.x is not None:
        for (i, j), v in zip(X, res.x[:nx]):
            if v > 0.5: x[i, j] = 1
    return x, res.status, ny

# ---------------- iteration 2: lore groups matched to distributional similarity
def tablets():
    import z156_sux_corpus as S
    cat = json.load(open(S.SRC + "/catalogue.json"))["members"]; out = {}
    for f in sorted(os.listdir(S.SRC + "/corpusjson")):
        J = json.load(open(S.SRC + "/corpusjson/" + f)); m = cat.get(J["textid"], {})
        if m.get("object_type") != "tablet": continue
        lines, cur = [], []
        for t in S.walk({"cdl": J["cdl"]}, []):
            if t == "LINE":
                if cur: lines.append(cur)
                cur = []; continue
            x = t["f"]; p = x.get("pos") or ""
            if p == "n": cur.append("#NUM")
            elif p == "N" and x.get("gw") == "unit": cur.append("#U:" + Z.unitclass(x.get("cf")))
            elif p in S.WORDPOS or p.startswith("V"): cur.append(x.get("form"))
        if cur: lines.append(cur)
        out[J["textid"]] = lines
    return out

def embed(TAB, tids, dim=50, minc=10, nfeat=3000):
    """unsupervised word vectors: PPMI of same-line, next-token and adjacent-line contexts, truncated SVD"""
    ctx = collections.defaultdict(collections.Counter)
    for t in tids:
        lines = TAB[t]
        for li, L in enumerate(lines):
            for a, wa in enumerate(L):
                if wa.startswith("#"): continue
                for b, wb in enumerate(L):
                    if a != b: ctx[wa][("L", wb if b != a + 1 else "NEXT:" + wb)] += 1
                for d in (-1, 1):
                    if 0 <= li + d < len(lines):
                        for wb in lines[li + d]: ctx[wa][("A", wb)] += 1
    W = [w for w in ctx if sum(ctx[w].values()) >= minc]
    if len(W) < 5: return {}
    feats = collections.Counter(k for w in W for k in ctx[w]); F = [k for k, c in feats.most_common(nfeat)]; fi = {k: i for i, k in enumerate(F)}
    M = np.zeros((len(W), len(F)))
    for i, w in enumerate(W):
        for k, c in ctx[w].items():
            if k in fi: M[i, fi[k]] = c
    P = M / M.sum(); pw = P.sum(1, keepdims=True); pf = P.sum(0, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        pm = np.maximum(0, np.log(P / (pw @ pf))); pm[~np.isfinite(pm)] = 0
    U, s, Vt = np.linalg.svd(pm, full_matrices=False); k = min(dim, len(s))
    E = U[:, :k] * s[:k]; E /= np.linalg.norm(E, axis=1, keepdims=True) + 1e-9
    return {w: E[i] for i, w in enumerate(W)}

def unary_mean(occ, concepts, use_profile=True, use_abund=True, abw=1.0):
    """per-use scale: mean log LR over goods-slot uses (flat background) + per-use slot term + abundance term"""
    g = [o for o in occ if o["gslot"]]; pbg = 1.0 / (len(Z.MEAS) * len(Z.SIZES)); pcs = len(g) / max(1, len(occ))
    by = collections.defaultdict(list)
    for o in occ: by[o["w"]].append(o)
    docs = {w: {o["doc"] for o in L} for w, L in by.items()}; gs = {w: sum(o["gslot"] for o in L) for w, L in by.items()}
    words = sorted(w for w in by if len(docs[w]) >= 2 and gs[w] >= 2)
    names = sorted(concepts); Sm = np.zeros((len(words), len(names))); prof = {c: Z.profile(concepts[c]) for c in names}
    for i, w in enumerate(words):
        L = by[w]; ng = gs[w]; fr = ng / len(L)
        slot = fr * math.log(Z.P_SLOT / pcs) + (1 - fr) * math.log((1 - Z.P_SLOT) / (1 - pcs))
        share = ng / max(1, len(g)); band = 2 if share >= 0.02 else 1 if share >= 0.002 else 0
        for j, c in enumerate(names):
            pm, ps = prof[c]; s = slot
            if use_profile: s += np.mean([math.log(pm[o["meas"]] * ps[o["size"]] / pbg) for o in L if o["gslot"]])
            if use_abund and "abundance" in concepts[c]:
                d = abs(band - Z.BANDS.index(concepts[c]["abundance"])); s += abw * math.log([0.7, 0.25, 0.05][d])
            Sm[i, j] = s
    return words, names, Sm, docs, len({o["doc"] for o in occ})

def group_pairs(concepts, use_family=True, use_together=True):
    P = set()
    if use_family:
        fams = collections.defaultdict(list)
        for c, v in concepts.items(): fams[v["family"]].append(c)
        for L in fams.values():
            for a in L:
                for b in L:
                    if a < b: P.add((a, b))
    if use_together:
        for a, b in RELS:
            if a in concepts and b in concepts: P.add(tuple(sorted((a, b))))
    return sorted(P)

def solve_sim(words, names, Sm, Emb, pairs, lam, T=40, time_limit=120):
    """as solve_qap with the pair weight lam * max(0, cos(word vectors))"""
    global assoc
    keep = assoc
    def cos(w1, w2, docs=None, ndoc=None):
        a, b = Emb.get(w1), Emb.get(w2)
        return 0.0 if a is None or b is None else max(0.0, float(a @ b))
    assoc = cos
    try: return solve_qap(words, names, Sm, None, None, pairs, lam, T=T, time_limit=time_limit)
    finally: assoc = keep

def sa_match(Sm, V, pairs_idx, lam, restarts=20, iters=20000, seed=0):
    """local search for the one-word-per-concept, distinct-word program: maximise sum_j Sm[w_j, j] + lam * sum_(j,k) max(0, cos(w_j, w_k)).
    Sm: pool words x concepts; V: unit vectors of pool words (zeros if none); pairs_idx: list of (j, k). Returns best assignment and value."""
    rng = np.random.default_rng(seed); nw, nc = Sm.shape; C = np.maximum(0, V @ V.T); np.fill_diagonal(C, 0)
    nb = [[] for _ in range(nc)]
    for j, k in pairs_idx: nb[j].append(k); nb[k].append(j)
    def total(a): return Sm[a, np.arange(nc)].sum() + lam * sum(C[a[j], a[k]] for j, k in pairs_idx)
    best, bv = None, -np.inf
    for r in range(restarts):
        a = rng.permutation(nw)[:nc] if r else np.argsort(-Sm, axis=0)[0].copy()
        if r == 0:  # make greedy start distinct
            used = set(); 
            for j in range(nc):
                for i in np.argsort(-Sm[:, j]):
                    if i not in used: a[j] = i; used.add(i); break
        used = set(a.tolist()); T0 = 1.0
        for t in range(iters):
            T = T0 * (1 - t / iters) + 1e-3; j = rng.integers(nc)
            if rng.random() < 0.5:   # move concept j to an unused word
                i = rng.integers(nw)
                if i in used: continue
                d = Sm[i, j] - Sm[a[j], j] + lam * sum(C[i, a[k]] - C[a[j], a[k]] for k in nb[j])
                if d > 0 or rng.random() < math.exp(d / T): used.discard(int(a[j])); a[j] = i; used.add(int(i))
            else:                    # swap words of concepts j and k
                k = rng.integers(nc)
                if k == j: continue
                b = a.copy(); b[j], b[k] = a[k], a[j]; d = total(b) - total(a)
                if d > 0 or rng.random() < math.exp(d / T): a = b
        v = total(a)
        if v > bv: best, bv = a.copy(), v
    return best, bv
