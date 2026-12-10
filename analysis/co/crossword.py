"""P30 Z12: the crossword. See CLAUDE.md Z12 for the pre-registered design.
Labels = TOP specific Linear B words (most documents in the reference archive(s)) + PERSON, PLACE (hand-key classes) +
UNKNOWN. Score = log prior(label) + LAM * sum over the word's uses of sum_f log p_label(f)/p_global(f)   [across]
               + MU * sum over tablets shared by two words of log co-occurrence ratio of their labels [down].
A specific Linear B word may fill at most one Linear A word. Exact branch-and-bound per connected cluster.
Library: solve(unknown_uses, fixed, ref_uses, gold) -> assignment, score, margins."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, math, collections, itertools, time
import numpy as np
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD
CLS = ("PERSON", "PLACE", "UNKNOWN")
def model(ref, top=50, a=5.0, beta=1.0):
    """ref: list of [word, doc, feats]. Returns labels, log p tables, priors, pair table."""
    docs = collections.defaultdict(set); F = collections.defaultdict(list)
    for w, d, f in ref: docs[w].add(d); F[w].append(f)
    rec = [w for w in docs if len(docs[w]) >= 2]
    spec = sorted(rec, key=lambda w: (-len(docs[w]), w))[:top]
    allf = np.array([f for _, _, f in ref], float); pg = (allf.sum(0) + 1) / (len(allf) + 2)
    def lp(rows):
        X = np.array(rows, float); n = len(X); p = (X.sum(0) + a * pg) / (n + a)
        return np.log(p) - np.log(pg), np.log(1 - p) - np.log(1 - pg)
    LP = {m: lp(F[m]) for m in spec}
    cl = {"PERSON": [w for w in rec if GOLD.get(w) == "person" and w not in spec], "PLACE": [w for w in rec if GOLD.get(w) == "place" and w not in spec]}
    for c, ws in cl.items(): LP[c] = lp([f for w in ws for f in F[w]])
    LP["UNKNOWN"] = (np.zeros(len(pg)), np.zeros(len(pg)))
    nrec = len(rec); prior = {m: math.log(1 / nrec) for m in spec}
    for c in ("PERSON", "PLACE"): prior[c] = math.log(max(len(cl[c]), 1) / nrec)
    prior["UNKNOWN"] = math.log(max(nrec - len(spec) - len(cl["PERSON"]) - len(cl["PLACE"]), 1) / nrec)
    # documents per label (classes: any member word)
    D = {m: docs[m] for m in spec}
    for c, ws in cl.items(): D[c] = set().union(*[docs[w] for w in ws]) if ws else set()
    N = len({d for _, d, _ in ref}); labels = spec + ["PERSON", "PLACE", "UNKNOWN"]
    PR = {}
    for m1, m2 in itertools.combinations_with_replacement([l for l in labels if l != "UNKNOWN"], 2):
        c = len(D[m1] & D[m2]); e = len(D[m1]) * len(D[m2]) / N
        PR[(m1, m2)] = PR[(m2, m1)] = math.log((c + beta) / (e + beta))
    return dict(labels=labels, spec=set(spec), LP=LP, prior=prior, PR=PR)
def unary(M, feats, lam):
    X = np.array(feats, float); out = {}
    for m in M["labels"]:
        a1, a0 = M["LP"][m]; out[m] = M["prior"][m] + lam * float((X @ a1 + (1 - X) @ a0).sum())
    return out
def pairw(M, m1, m2):
    return M["PR"].get((m1, m2), 0.0)
def solve(target_uses, fixed, M, lam=1.0, mu=1.0, prune=12.0, node_cap=2_000_000, margins=True, time_cap=30.0):
    """target_uses: {word: [(doc, feats), ...]}; fixed: {word: (label, [docs])}. Returns dict."""
    T = sorted(target_uses); U = {w: unary(M, [f for _, f in target_uses[w]], lam) for w in T}
    wd = {w: {d for d, _ in target_uses[w]} for w in T}
    # fixed contributions: each target gets sum over fixed words on shared docs of pair(label, fixed label) per shared doc
    for w in T:
        for fw, (fl, fdocs) in fixed.items():
            k = len(wd[w] & set(fdocs))
            if k and fl != "UNKNOWN":
                for m in M["labels"]:
                    if m != "UNKNOWN": U[w][m] += mu * k * pairw(M, m, fl)
    used_fixed = {fl for fl, _ in fixed.values() if fl in M["spec"]}
    E = collections.defaultdict(dict)
    for a, b in itertools.combinations(T, 2):
        k = len(wd[a] & wd[b])
        if k: E[a][b] = E[b][a] = k
    # domains
    dom = {}
    for w in T:
        best = max(U[w].values()); dom[w] = sorted([m for m in M["labels"] if U[w][m] >= best - prune and m not in used_fixed], key=lambda m: -U[w][m])
        if "UNKNOWN" not in dom[w]: dom[w].append("UNKNOWN")
    maxpr = max(abs(v) for v in M["PR"].values()) * mu
    # components
    seen, comps = set(), []
    for w in T:
        if w in seen: continue
        st, c = [w], []
        while st:
            x = st.pop()
            if x in seen: continue
            seen.add(x); c.append(x); st += list(E[x])
        comps.append(sorted(c, key=lambda v: (-len(E[v]), v)))
    def bfs_order(comp):
        start = max(comp, key=lambda v: (len(E[v]), v)); order, seen_ = [], {start}; q = [start]
        while q:
            v = q.pop(0); order.append(v)
            for u in sorted(E[v], key=lambda u: (-E[v][u], u)):
                if u in comp and u not in seen_: seen_.add(u); q.append(u)
        return order + [v for v in comp if v not in seen_]
    def bnb(comp, forbid=None, used0=frozenset()):
        order = bfs_order(comp); pos = {v: i for i, v in enumerate(order)}; best = [-1e18, None]; nodes = [0]
        D = {v: [m for m in dom[v] if not (forbid and v == forbid[0] and m == forbid[1]) and not (m in M["spec"] and m in used0)] for v in order}
        MP = {v: {u: {m: (mu * E[v][u] * max(pairw(M, m, m2) if m != "UNKNOWN" and m2 != "UNKNOWN" else 0.0 for m2 in D[u])) for m in D[v]} for u in E[v]} for v in order}
        def local(v, m, asg):
            return U[v][m] + sum(E[v][u] * mu * pairw(M, m, asg[u]) for u in E[v] if u in asg and m != "UNKNOWN" and asg[u] != "UNKNOWN")
        # warm start: greedy along the order, then ICM sweeps
        asg = {}; used = set(used0)
        for v in order:
            m = max((m for m in D[v] if not (m in M["spec"] and m in used)), key=lambda m: local(v, m, asg)); asg[v] = m
            if m in M["spec"]: used.add(m)
        for _ in range(5):
            ch = False
            for v in order:
                used.discard(asg[v]); cur = asg.pop(v)
                m = max((m for m in D[v] if not (m in M["spec"] and m in used)), key=lambda m: local(v, m, asg))
                asg[v] = m; used |= {m} & M["spec"]; ch |= m != cur
            if not ch: break
        def total(a):
            return sum(U[v][a[v]] for v in a) + sum(E[v][u] * mu * pairw(M, a[v], a[u]) for v in a for u in E[v] if u in a and pos[u] > pos[v] and a[v] != "UNKNOWN" and a[u] != "UNKNOWN")
        best[0], best[1] = total(asg), dict(asg)
        def bound(i, asg):
            b = 0.0
            for v in order[i:]:
                b += max(U[v][m] + sum(E[v][u] * mu * pairw(M, m, asg[u]) for u in E[v] if u in asg and m != "UNKNOWN" and asg[u] != "UNKNOWN")
                         + sum(MP[v][u][m] for u in E[v] if u not in asg and pos[u] > pos[v]) for m in D[v])
            return b
        t0 = time.time()
        def rec(i, asg, sc, usedspec):
            nodes[0] += 1
            if nodes[0] > node_cap or (nodes[0] % 256 == 0 and time.time() - t0 > time_cap): nodes[0] = node_cap + 1; return
            if i == len(order):
                if sc > best[0]: best[0], best[1] = sc, dict(asg)
                return
            if sc + bound(i, asg) <= best[0] + 1e-9: return
            v = order[i]; cand = []
            for m in D[v]:
                if m in M["spec"] and m in usedspec: continue
                cand.append((local(v, m, asg), m))
            for s_, m in sorted(cand, reverse=True):
                asg[v] = m; rec(i + 1, asg, sc + s_, usedspec | ({m} if m in M["spec"] else set())); del asg[v]
        rec(0, {}, 0.0, frozenset(used0))
        return best[0], best[1], nodes[0]
    out = {}; tot = 0.0; exact = True; info = []; usedg = set(used_fixed)
    for comp in sorted(comps, key=len, reverse=True):
        s, a, n = bnb(comp, used0=frozenset(usedg)); tot += s; exact &= n <= node_cap; info.append((len(comp), n)); usedg |= {a[v] for v in comp} & M["spec"]
        for v in comp:
            out[v] = dict(label=a[v])
        if margins:
            for v in comp:
                s2, a2, n2 = bnb(comp, forbid=(v, a[v]), used0=frozenset(usedg - {a[x] for x in comp}))
                out[v]["margin"] = round(s - s2, 2); out[v]["runner_up"] = a2[v] if a2 else None
    return dict(assign=out, score=tot, exact=exact, comps=info)
