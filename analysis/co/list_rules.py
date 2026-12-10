"""Step 38: how should labelled list neighbours be combined? Step 37 found that adding anchors can unsettle words: the
current rule (list_calibration.py) takes the commonest neighbour kind and gives it the Linear B hit rate for its
number of votes and whether they are unanimous, so one dissenting neighbour moves a word from 'unanimous' to 'mixed'.
Three rules, each a probability over 5 kinds (flat prior):
  R1 current   top kind, hit rate by votes and unanimity
  R2 vote      every labelled neighbour is a weak vote: P(word kind k | neighbour kind j) from a confusion table,
               log-likelihoods summed with a weight (fitted on the training archive by log-loss)
  R3 adjacent  R2, but only neighbours within 2 entries of the word in the same list
Fitted on one Linear B archive, tested on the other (KN→PY, PY→KN), 55 random anchors per draw, 200 draws.
Scored: words at 80%+, their accuracy, log-loss, calibration. Then G5 on Linear A's own anchors (leave-one-out, tables
fitted on all Linear B), against always guessing the commonest kind. Writes data/list_rules.json."""
# P27 W7: HANDONLY=1 drops lb_gold_series (format-defined persons) and writes *_handkey.json
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, random, re, sys, math
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
KINDS = ["person", "place", "transaction", "religious", "other"]; KI = {k: i for i, k in enumerate(KINDS)}
def k5(k): return "person" if k in ("person", "title") else k if k in ("place", "transaction", "religious") else "other"
def lists(corpus, keep):
    D = []
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]; E = []
        for i, t in enumerate(T[:-1]):
            if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text):
                a = T[i + 1]; b = T[i + 2] if i + 2 < len(T) else None
                if a.kind.value == "numeral" or (a.kind.value == "logogram" and b is not None and b.kind.value == "numeral"): E.append(t.text)
        if len(E) >= 2: D.append(E)
    return D
def neigh(D, known, adj=None):
    N = collections.defaultdict(list)   # word -> list of neighbour kinds (one per occurrence pair)
    for E in D:
        for i, w in enumerate(E):
            for j, v in enumerate(E):
                if i != j and v != w and v in known and known[v] != "transaction" and (adj is None or abs(i - j) <= adj): N[w].append(known[v])
    return N
def strength(L):
    c = collections.Counter(L); top, v = c.most_common(1)[0]; tot = len(L)
    return top, ("1 vote" if v == 1 else "2 votes" if v == 2 else "3+ votes") + (", unanimous" if v == tot else ", mixed")
def post_r1(L, H):
    top, s = strength(L); h = min(max(H.get(s, .5), .01), .99); p = np.full(5, (1 - h) / 4); p[KI[top]] = h; return p
def post_r2(L, M, wt):
    ll = np.zeros(5)
    for j in L: ll += wt * np.log(M[:, KI[j]])
    p = np.exp(ll - ll.max()); return p / p.sum()
def fit(D, K, adj=None, draws=60, seed=0):
    """training on one archive: R1 hit table, R2 confusion table M[k, j] = P(neighbour j | word k), weight by log-loss"""
    H = collections.defaultdict(lambda: [0, 0]); C = np.ones((5, 5)); S = []
    present = sorted({w for E in D for w in E if w in K})
    for s in range(draws):
        anc = {w: K[w] for w in random.Random(seed + s).sample(present, min(55, len(present) // 2))}
        N = neigh(D, anc, adj)
        for w, L in N.items():
            if w in anc or w not in K or K[w] == "transaction": continue
            top, st = strength(L); H[st][0] += top == K[w]; H[st][1] += 1
            for j in L: C[KI[K[w]], KI[j]] += 1
            S.append((L, K[w]))
    M = C / C.sum(1, keepdims=True); best = None
    for wt in (.1, .2, .3, .5, .7, 1.0):
        lo = -np.mean([math.log(post_r2(L, M, wt)[KI[k]]) for L, k in S])
        if best is None or lo < best[0]: best = (lo, wt)
    return {k: r / n for k, (r, n) in H.items()}, M, best[1]
def evaluate(D, K, rules, draws=200, seed=1000):
    R = collections.defaultdict(list); present = sorted({w for E in D for w in E if w in K})
    for s in range(draws):
        anc = {w: K[w] for w in random.Random(seed + s).sample(present, min(55, len(present) // 2))}
        for name, (f, adj) in rules.items():
            for w, L in neigh(D, anc, adj).items():
                if w in anc or w not in K or K[w] == "transaction": continue
                p = f(L); R[name].append((float(p.max()), KINDS[int(p.argmax())] == K[w], float(p[KI[K[w]]])))
    out = {}
    for name, rows in R.items():
        A = np.array(rows); m = A[:, 0] >= .8
        bins = {}
        for lo, hi in ((0, .5), (.5, .8), (.8, .9), (.9, 1.01)):
            b = (A[:, 0] >= lo) & (A[:, 0] < hi)
            if b.any(): bins[f"{lo}-{min(hi, 1)}"] = dict(share=round(float(b.mean()), 3), claimed=round(float(A[b, 0].mean()), 3), right=round(float(A[b, 1].mean()), 3))
        out[name] = dict(judged_per_draw=round(len(A) / draws, 1), settled_per_draw=round(float(m.sum()) / draws, 1), accuracy_settled=round(float(A[m, 1].mean()), 3) if m.any() else None,
                         accuracy_all=round(float(A[:, 1].mean()), 3), log_loss=round(float(-np.mean(np.log(np.clip(A[:, 2], 1e-3, 1)))), 3), bins=bins)
    return out
if __name__ == "__main__":
    K = {w: k5(k) for w, k in {**({} if _os.environ.get('HANDONLY') else SERIES_GOLD), **GOLD}.items()}
    KN = lists("damos", lambda i: i[:2] == "KN"); PY = lists("damos", lambda i: i[:2] == "PY"); out = {}
    for tr, te, a, b in (("Knossos", "Pylos", KN, PY), ("Pylos", "Knossos", PY, KN)):
        H, M, wt = fit(a, K); H3, M3, wt3 = fit(a, K, adj=2)
        rules = {"R1 current": (lambda L, H=H: post_r1(L, H), None), "R2 vote": (lambda L, M=M, wt=wt: post_r2(L, M, wt), None), "R3 adjacent": (lambda L, M=M3, wt=wt3: post_r2(L, M, wt), 2)}
        out[f"fit {tr}, test {te}"] = dict(weights=dict(R2=wt, R3=wt3), results=evaluate(b, K, rules))
        print(tr, "->", te, wt, wt3); [print("  ", k, {x: y for x, y in v.items() if x != "bins"}) for k, v in out[f"fit {tr}, test {te}"]["results"].items()]
    # G5: Linear A anchors, leave-one-out, tables fitted on all Linear B
    from anchors import anchors
    A = {w: k for w, (k, s) in anchors().items()}; LA = lists("lineara", lambda i: True); ALL = KN + PY
    H, M, wt = fit(ALL, K); H3, M3, wt3 = fit(ALL, K, adj=2)
    g5 = {}
    for name, f, adj in (("R1 current", lambda L: post_r1(L, H), None), ("R2 vote", lambda L: post_r2(L, M, wt), None), ("R3 adjacent", lambda L: post_r2(L, M3, wt3), 2)):
        rows = []
        for w in A:
            if A[w] == "transaction": continue
            kn = {v: k for v, k in A.items() if v != w}; L = neigh(LA, kn, adj).get(w)
            if L: p = f(L); rows.append((p.max(), KINDS[int(p.argmax())] == A[w], A[w]))
        if rows:
            R = np.array([(a, b) for a, b, c in rows], float); m = R[:, 0] >= .8; com = collections.Counter(c for a, b, c in rows).most_common(1)[0]
            g5[name] = dict(judged=len(rows), accuracy=round(float(R[:, 1].mean()), 3), settled=int(m.sum()), accuracy_settled=round(float(R[m, 1].mean()), 3) if m.any() else None, commonest_kind=com[0], commonest_rate=round(com[1] / len(rows), 3))
    out["G5 Linear A anchors"] = g5; print(json.dumps(g5, indent=1))
    out["fitted on all Linear B"] = dict(R2_weight=wt, R3_weight=wt3, confusion_R2=[[round(x, 3) for x in r] for r in M], kinds=KINDS)
    json.dump(out, open(ROOT + "/data/list_rules" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1)
