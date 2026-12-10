"""Z136 (pre-registered in CLAUDE.md before this code was written): the owner's meaning tree, Linear B gate.
Hidden Linear B words get a leaf of a meaning tree by a Metropolis walk (sibling-biased proposals, 20 restarts), scored
by node likelihoods shrunk toward the parent node (coarse nodes pool data) and a document node (the coarse-class mix of
the other words on each document). Compared on the same splits with flat annealing (meaning_anneal.py, 20 restarts) and
local (unary + visible neighbours). Depth rule for all: the deepest node on which 80%+ of restarts agree (local:
posterior 0.8). Chunked: SPLITS=a:b runs splits a..b-1 and appends to data/_scratch/meaning_tree_lb.jsonl; POOL=1 sums up."""
import os as _os, sys, json, math, random, collections
_os.environ.setdefault("DOCLOGO", "1"); _os.environ.setdefault("RESTARTS", "1")
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
sys.path.insert(0, ROOT + "/analysis/co"); sys.path.insert(0, ROOT + "/analysis")
import numpy as np, aegean
import meaning_anneal as MA
from scipy.stats import wilcoxon
NR = 20; ITERS = int(_os.environ.get("TITERS", 8000)); M = 5.0; WDOC = 1.0
PATH = {"person": ("admin", "party", "person"), "title": ("admin", "party", "title"), "place": ("admin", "party", "place"),
        "total": ("admin", "term", "total"), "owed": ("admin", "term", "owed"), "delivery": ("admin", "term", "delivery"),
        "assessed": ("admin", "term", "assessed"), "land": ("admin", "term", "land"),
        "goods": ("admin", "goods", "goods"), "qualifier": ("admin", "goods", "qualifier"), "religious": ("religious",)}
COARSE = lambda c: PATH[c][1] if len(PATH[c]) > 1 else "religious"
LOG = ROOT + "/data/_scratch/meaning_tree_lb.jsonl"
def setup():
    docs = [d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")]
    C, A = MA.contexts(docs)
    ndoc = collections.Counter(); D = {}
    for d in docs:
        ws = sorted({t.text for t in d.tokens if t.kind.value == "word" and MA.ok(t.text)})
        D[d.id] = ws
        for w in ws: ndoc[w] += 1
    elig = sorted(w for w in MA.LAB if len(C.get(w, [])) >= 2 and ndoc[w] >= 2)
    classes = sorted({MA.LAB[w] for w in elig})
    logos = {l for l, n in collections.Counter(l for w in elig for _, l, _ in C[w] if l != "none").items() if n >= 5}
    WD = collections.defaultdict(list)
    for k, ws in D.items():
        for w in ws: WD[w].append(k)
    return C, A, D, WD, elig, classes, logos
def tree_unary(C, vis, classes, logos):
    """per feature kind, P(value | leaf) shrunk toward P(value | parent) toward root (add-one at root)"""
    kinds = 3; cnt = [collections.defaultdict(collections.Counter) for _ in range(kinds)]
    pri = collections.Counter()
    for w, c in vis.items():
        p = PATH[c]; nodes = [p[:k + 1] for k in range(len(p))]
        pri[c] += 1
        for occ in C.get(w, []):
            f = (occ[0], occ[1] if occ[1] in logos else "other", occ[2])
            for k in range(kinds):
                cnt[k][()][f[k]] += 1
                for n in nodes: cnt[k][n][f[k]] += 1
    vals = [set() for _ in range(kinds)]
    for k in range(kinds):
        for n in cnt[k]: vals[k] |= set(cnt[k][n])
    cache = {}
    def prob(k, node, v):
        key = (k, node, v)
        if key in cache: return cache[key]
        c = cnt[k][node]; N = sum(c.values())
        if node == (): r = (c[v] + 1) / (N + len(vals[k]) + 1)
        else: r = (c[v] + M * prob(k, node[:-1], v)) / (N + M)
        cache[key] = r; return r
    def U(w, c):
        p = PATH[c]; s = math.log((pri[c] + 1) / (sum(pri.values()) + len(classes)))
        for occ in C.get(w, []):
            f = (occ[0], occ[1] if occ[1] in logos else "other", occ[2])
            s += sum(math.log(prob(k, p, f[k])) for k in range(kinds))
        return s
    return U
def walk(hid, vis, classes, U, D, WD, rng):
    H = sorted(hid); un = {w: {c: U(w, c) for c in classes} for w in H}
    sib = {c: [x for x in classes if PATH[x][:-1] == PATH[c][:-1] and x != c] for c in classes}
    up = {c: [x for x in classes if PATH[x][0] == PATH[c][0] and x != c] for c in classes}
    runs = []
    for r in range(NR):
        A = {w: max(classes, key=lambda c: un[w][c]) if r == 0 else rng.choice(classes) for w in H}
        lab = lambda x: A.get(x, vis.get(x))
        mix = {k: collections.Counter(COARSE(lab(x)) for x in ws if lab(x)) for k, ws in D.items()}
        def e(w, c):
            s = un[w][c]; ks = WD[w]; cc = COARSE(c)
            if ks:
                t = 0.0
                for k in ks:
                    m = mix[k]; n = sum(m.values()) - 1; own = m[cc] - (1 if COARSE(A[w]) == cc else 0)
                    t += math.log((own + 1) / (n + 4))
                s += WDOC * t / len(ks)
            return s
        T = 2.0
        for it in range(ITERS):
            w = rng.choice(H); old = A[w]; u = rng.random()
            pool = sib[old] if u < .5 and sib[old] else up[old] if u < .75 and up[old] else classes
            new = rng.choice(pool)
            if new == old: continue
            e0 = e(w, old); e1 = e(w, new)
            if e1 >= e0 or rng.random() < math.exp((e1 - e0) / T):
                A[w] = new
                for k in WD[w]: mix[k][COARSE(old)] -= 1; mix[k][COARSE(new)] += 1
            T = max(.02, T * .9995)
        runs.append(dict(A))
    return runs
def claim_from_runs(w, runs):
    paths = [PATH[r[w]] for r in runs]; best = ()
    for k in range(3):
        c = collections.Counter(p[:k + 1] for p in paths if len(p) > k)
        if not c: break
        node, n = c.most_common(1)[0]
        if n / len(paths) >= .8 and len(node) == k + 1: best = node
        else: break
    return best
def claim_from_post(post):
    best = ()
    for k in range(3):
        m = collections.Counter()
        for c, pr in post.items():
            if len(PATH[c]) > k: m[PATH[c][:k + 1]] += pr
        if not m: break
        node, v = m.most_common(1)[0]
        if v >= .8: best = node
        else: break
    return best
def depth(claim, truth):
    return len(claim) if claim and PATH[truth][:len(claim)] == claim else 0
def one_split(s, C, A, D, WD, elig, classes, logos):
    rng = random.Random(71 + 1000 * s); hid = set(rng.sample(elig, int(len(elig) * .3))); vis = {w: MA.LAB[w] for w in elig if w not in hid}
    Uf, P, pr = MA.learn(C, A, vis, classes, logos)
    nbr = collections.defaultdict(list)
    for u, v in A:
        if u in hid and v in vis: nbr[u].append(("r", vis[v]))
        if v in hid and u in vis: nbr[v].append(("l", vis[u]))
    res = {}
    # local: posterior over leaves
    loc_claim, loc_leaf = {}, {}
    for w in hid:
        sc = {c: Uf(w, c) + MA.LAM * sum(P(c, x) if d == "r" else P(x, c) for d, x in nbr[w]) for c in classes}
        mx = max(sc.values()); z = sum(math.exp(v - mx) for v in sc.values()); post = {c: math.exp(v - mx) / z for c, v in sc.items()}
        loc_claim[w] = claim_from_post(post); loc_leaf[w] = max(sc, key=sc.get)
    # flat annealing: 20 single-restart runs
    E = [(u, v) for u, v in A if (u in hid or u in vis) and (v in hid or v in vis)]
    MA.RESTARTS = 1; MA.ITERS = ITERS; flat = []
    for r in range(NR):
        flat.append(MA.anneal(hid, classes, Uf, P, E, vis, random.Random(7100 + 1000 * s + r)))
    # tree walk
    Ut = tree_unary(C, vis, classes, logos)
    tr = walk(hid, vis, classes, Ut, D, WD, random.Random(7200 + 1000 * s))
    trnd = walk(hid, vis, classes, Ut, {}, collections.defaultdict(list), random.Random(7300 + 1000 * s)) if _os.environ.get("ABLATE") else None
    def leaf_major(runs, w): return collections.Counter(r[w] for r in runs).most_common(1)[0][0]
    for name, claim, leaf in (("local", loc_claim, loc_leaf),
                              ("flat", {w: claim_from_runs(w, flat) for w in hid}, {w: leaf_major(flat, w) for w in hid}),
                              ("tree", {w: claim_from_runs(w, tr) for w in hid}, {w: leaf_major(tr, w) for w in hid})) + \
                             ((("tree_nodoc", {w: claim_from_runs(w, trnd) for w in hid}, {w: leaf_major(trnd, w) for w in hid}),) if trnd else ()):
        dp = [depth(claim[w], MA.LAB[w]) for w in hid]; cl = [w for w in hid if claim[w]]
        res[name] = dict(depth=float(np.mean(dp)), leaf_acc=float(np.mean([leaf[w] == MA.LAB[w] for w in hid])),
                         claims=len(cl), claims_right=sum(depth(claim[w], MA.LAB[w]) > 0 for w in cl),
                         by_level=[sum(len(claim[w]) == k for w in hid) for k in range(4)])
    res["split"] = s; res["hidden"] = len(hid)
    return res

# ---- Z136b (pre-registered in CLAUDE.md before running): posterior sampling at temperature 1 instead of cooled restarts
def sample(H, classes, init, energy, on_accept, propose, rng, chains=4, burn=2000, n=60, thin=100):
    S = []
    for ch in range(chains):
        A = init(ch)
        for it in range(burn + n * thin):
            w = rng.choice(H); old = A[w]; new = propose(old)
            if new != old:
                e0 = energy(w, old, A); e1 = energy(w, new, A)
                if e1 >= e0 or rng.random() < math.exp(e1 - e0):
                    A[w] = new; on_accept(w, old, new)
            if it >= burn and (it - burn) % thin == thin - 1: S.append(dict(A))
    return S
def post_claim(w, S):
    post = collections.Counter(s[w] for s in S); z = sum(post.values())
    return claim_from_post({c: v / z for c, v in post.items()}), post.most_common(1)[0][0]
def split_sampled(s, C, A, D, WD, elig, classes, logos):
    rng = random.Random(71 + 1000 * s); hid = set(rng.sample(elig, int(len(elig) * .3))); vis = {w: MA.LAB[w] for w in elig if w not in hid}
    Uf, P, pr = MA.learn(C, A, vis, classes, logos); H = sorted(hid)
    nbr = collections.defaultdict(list)
    for u, v in A:
        if u in hid and v in vis: nbr[u].append(("r", vis[v]))
        if v in hid and u in vis: nbr[v].append(("l", vis[u]))
    res = {}; loc_claim, loc_leaf = {}, {}
    for w in hid:
        sc = {c: Uf(w, c) + MA.LAM * sum(P(c, x) if d == "r" else P(x, c) for d, x in nbr[w]) for c in classes}
        mx = max(sc.values()); z = sum(math.exp(v - mx) for v in sc.values())
        loc_claim[w] = claim_from_post({c: math.exp(v - mx) / z for c, v in sc.items()}); loc_leaf[w] = max(sc, key=sc.get)
    # flat: meaning_anneal energy, uniform proposals
    E = [(u, v) for u, v in A if (u in hid or u in vis) and (v in hid or v in vis)]
    unf = {w: {c: Uf(w, c) for c in classes} for w in H}; inc = collections.defaultdict(list)
    for u, v in E:
        if u in hid: inc[u].append((u, v))
        if v in hid and v != u: inc[v].append((u, v))
    def ef(w, c, Aa):
        old = Aa[w]; Aa[w] = c; e = unf[w][c]
        for u, v in inc[w]:
            a, b = Aa.get(u, vis.get(u)), Aa.get(v, vis.get(v))
            if a and b: e += MA.LAM * P(a, b)
        Aa[w] = old; return e
    rf = random.Random(7400 + 1000 * s)
    Sf = sample(H, classes, lambda ch: {w: rf.choice(classes) for w in H}, ef, lambda *a: None, lambda old: rf.choice(classes), rf)
    # tree: Z136 energy, sibling-biased proposals
    Ut = tree_unary(C, vis, classes, logos); unt = {w: {c: Ut(w, c) for c in classes} for w in H}
    sib = {c: [x for x in classes if PATH[x][:-1] == PATH[c][:-1] and x != c] for c in classes}
    up = {c: [x for x in classes if PATH[x][0] == PATH[c][0] and x != c] for c in classes}
    rt = random.Random(7500 + 1000 * s); state = {}
    def init_t(ch):
        Aa = {w: rt.choice(classes) for w in H}; state["A"] = Aa
        state["mix"] = {k: collections.Counter(COARSE(Aa.get(x, vis.get(x))) for x in ws if Aa.get(x, vis.get(x))) for k, ws in D.items()}
        return Aa
    def et(w, c, Aa):
        sc = unt[w][c]; ks = WD[w]; cc = COARSE(c)
        if ks:
            t = 0.0
            for k in ks:
                m = state["mix"][k]; n = sum(m.values()) - 1; own = m[cc] - (1 if COARSE(Aa[w]) == cc else 0)
                t += math.log((own + 1) / (n + 4))
            sc += WDOC * t / len(ks)
        return sc
    def acc_t(w, old, new):
        for k in WD[w]: state["mix"][k][COARSE(old)] -= 1; state["mix"][k][COARSE(new)] += 1
    def prop_t(old):
        u = rt.random(); pool = sib[old] if u < .5 and sib[old] else up[old] if u < .75 and up[old] else classes
        return rt.choice(pool)
    St = sample(H, classes, init_t, et, acc_t, prop_t, rt)
    for name, claim, leaf in (("local", loc_claim, loc_leaf),
                              ("flat", {w: post_claim(w, Sf)[0] for w in H}, {w: post_claim(w, Sf)[1] for w in H}),
                              ("tree", {w: post_claim(w, St)[0] for w in H}, {w: post_claim(w, St)[1] for w in H})):
        dp = [depth(claim[w], MA.LAB[w]) for w in H]; cl = [w for w in H if claim[w]]
        res[name] = dict(depth=float(np.mean(dp)), leaf_acc=float(np.mean([leaf[w] == MA.LAB[w] for w in H])),
                         claims=len(cl), claims_right=sum(depth(claim[w], MA.LAB[w]) > 0 for w in cl),
                         by_level=[sum(len(claim[w]) == k for w in H) for k in range(4)])
    res["split"] = s; res["hidden"] = len(H)
    return res
if _os.environ.get("SAMPLE"):
    LOG = ROOT + "/data/_scratch/meaning_tree_lb_sampled.jsonl"
    one_split = split_sampled
if __name__ == "__main__":
    if _os.environ.get("POOL"):
        R = [json.loads(l) for l in open(LOG)]
        R = list({r["split"]: r for r in R}.values()); out = dict(splits=len(R))
        for m in ("local", "flat", "tree") + (("tree_nodoc",) if "tree_nodoc" in R[0] else ()):
            out[m] = dict(depth=round(float(np.mean([r[m]["depth"] for r in R])), 3), leaf_acc=round(float(np.mean([r[m]["leaf_acc"] for r in R])), 3),
                          calibration=round(sum(r[m]["claims_right"] for r in R) / max(1, sum(r[m]["claims"] for r in R)), 3),
                          claims_per_split=round(float(np.mean([r[m]["claims"] for r in R])), 1))
        for m in ("flat", "local"):
            d = [r["tree"]["depth"] - r[m]["depth"] for r in R]
            out["tree_minus_" + m] = dict(mean=round(float(np.mean(d)), 3), p_wilcoxon=float(wilcoxon(d, alternative="greater").pvalue) if any(d) else 1.0)
        out["PASS"] = out["tree_minus_flat"]["p_wilcoxon"] < .05 and out["tree_minus_local"]["p_wilcoxon"] < .05 and out["tree"]["calibration"] >= .75
        json.dump(out, open(ROOT + ("/data/meaning_tree_lb_sampled.json" if _os.environ.get("SAMPLE") else "/data/meaning_tree_lb.json"), "w"), indent=1); print(json.dumps(out, indent=1))
    else:
        a, b = map(int, _os.environ.get("SPLITS", "0:1").split(":"))
        S = setup()
        for s in range(a, b):
            r = one_split(s, *S); open(LOG, "a").write(json.dumps(r) + "\n")
            print(s, {k: (round(v["depth"], 3), round(v["leaf_acc"], 3), v["claims"], v["claims_right"]) for k, v in r.items() if isinstance(v, dict)}, flush=True)
