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
