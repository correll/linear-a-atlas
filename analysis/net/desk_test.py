"""Attribution-free version of the scribal test. Instead of modern hand attributions, tablets are linked when they
share a written word (any word except the archive's five commonest and any tied with the fifth, so totals and headings such as KU-RO do not link
everything); goods (logograms) are never used to build links. Agreement in goods is then measured over linked
against unlinked tablet pairs with the same chance correction as for hands:
    kappa_link = (P_same goods | linked - P_same goods | unlinked) / (1 - P_same goods | unlinked),
one coarse commodity class drawn per tablet, averaged over REPS draws. A second version groups tablets into
word-sharing communities (connected components after dropping the five commonest words; singletons excluded) and
uses them as "desks" in the hand-style kappa. Haghia Triada is compared with Knossos, Pylos and the single offices
(Pylos Room 8, Knossos I3) sampled to Haghia Triada's number of tablets with goods and words (DRAWS draws); goods
shuffled among Haghia Triada tablets (NPERM) give its own p. VARIANT='goods-bound words removed' also drops
every word whose tablets (2+) all share one goods class, in both scripts, so commodity words cannot create the links.
Writes data/desk_test.json, one entry per variant."""
import os, re, json, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
src = open(ROOT + "/analysis/net/specialisation.py").read(); exec(src[:src.index("LA = {")])
DRAWS = int(os.environ.get("DRAWS", 2000)); REPS = int(os.environ.get("REPS", 50)); NPERM = int(os.environ.get("NPERM", 10000))
nrng = np.random.default_rng(5)
def _fs(d): return (d.meta.findspot or "").split(",")[-1].strip().split(":")[0].split(" — ")[0].split("+")[0].strip()
def topk(c, k=5):   # the k commonest words and every word tied with the k-th (no hash-order tie-breaking)
    s = sorted(c.items(), key=lambda kv: (-kv[1], kv[0])); return frozenset(w for w, n in s if n >= s[min(k, len(s)) - 1][1]) if s else frozenset()
def top(T, k=5): return topk(collections.Counter(w for t in T for w in t[1]), k)
ALLT = {"HT": tablets("lineara", lambda d: d.id.startswith("HT") and tab_kind(d), lambda d: "x")}
for s in ("KN", "PY"): ALLT[s] = tablets("damos", lambda d, s=s: d.id.startswith(s), lambda d: "x")
ALLT["PY Room 8"] = tablets("damos", lambda d: d.id.startswith("PY") and _fs(d) == "Room 8", lambda d: "x")
ALLT["KN I3"] = tablets("damos", lambda d: d.id.startswith("KN") and _fs(d) == "I3", lambda d: "x")
VARIANT = os.environ.get("VARIANT", "all words")
def bound_words(T):
    occ = collections.defaultdict(list)
    for t in T:
        if t[2]:
            for w in t[1]: occ[w].append(set(t[2]))
    return frozenset(w for w, gs in occ.items() if len(gs) >= 2 and set.intersection(*gs))
def usable(T):
    drop = top(T, 5) | (bound_words(T) if VARIANT == "goods-bound words removed" else frozenset())
    return [(t[1] - drop, sorted(t[2])) for t in T if t[2] and (t[1] - drop)], drop
def link_matrix(U):
    V = {w: i for i, w in enumerate(sorted({w for ws, _ in U for w in ws}))}; M = np.zeros((len(U), len(V)), np.int32)
    for i, (ws, _) in enumerate(U):
        for w in ws: M[i, V[w]] = 1
    L = (M @ M.T) > 0; np.fill_diagonal(L, False); return L
CL = sorted({k for k, _ in COARSE}); CI = {c: i for i, c in enumerate(CL)}
def picks(U, reps): return np.array([[CI[rng.choice(g)] for _, g in U] for _ in range(reps)])
def kappa_link(L, P):
    iu = np.triu_indices(L.shape[0], 1); lk = L[iu]; ks = []
    if lk.sum() == 0 or lk.all(): return np.nan
    for p in P:
        same = (p[:, None] == p[None, :])[iu]; a = same[lk].mean(); b = same[~lk].mean()
        if b < 1: ks.append((a - b) / (1 - b))
    return float(np.mean(ks)) if ks else np.nan
def components(L):
    n = L.shape[0]; lab = -np.ones(n, int); c = 0
    for i in range(n):
        if lab[i] >= 0: continue
        st = [i]; lab[i] = c
        while st:
            j = st.pop()
            for k in np.nonzero(L[j])[0]:
                if lab[k] < 0: lab[k] = c; st.append(k)
        c += 1
    return lab
def kappa_desk(lab, P):
    keep = np.array([np.sum(lab == l) > 1 for l in lab])
    if keep.sum() < 4: return np.nan
    L = (lab[:, None] == lab[None, :]); np.fill_diagonal(L, False)
    idx = np.nonzero(keep)[0]; return kappa_link(L[np.ix_(idx, idx)], P[:, idx])
def describe(L): iu = np.triu_indices(L.shape[0], 1); return float(L[iu].mean())
res = {}
U_ht, drop_ht = usable(ALLT["HT"]); L_ht = link_matrix(U_ht); P_ht = picks(U_ht, REPS); lab_ht = components(L_ht)
k_ht = kappa_link(L_ht, P_ht); kd_ht = kappa_desk(lab_ht, P_ht)
res["HT"] = dict(tablets=len(U_ht), dropped_words=len(drop_ht), link_density=round(describe(L_ht), 4), kappa_link=round(k_ht, 3),
                 desks=int(len(set(lab_ht))), largest_desk=int(np.bincount(lab_ht).max()), kappa_desk=round(kd_ht, 3) if kd_ht == kd_ht else None)
# own p: goods shuffled among tablets (one pick per permutation, compared with that pick's own observed value)
P1 = picks(U_ht, 1)[0]; obs1 = kappa_link(L_ht, P1[None]); ge = 0
for _ in range(NPERM):
    if kappa_link(L_ht, nrng.permutation(P1)[None]) >= obs1: ge += 1
res["HT"]["single_pick"] = dict(kappa_link=round(obs1, 3), p_goods_shuffled=round((1 + ge) / (1 + NPERM), 4))
print("HT", res["HT"], flush=True)
n = len(U_ht)
for lb in ("KN", "PY", "PY Room 8", "KN I3"):
    U, _ = usable(ALLT[lb]); vals, dvals, dens = [], [], []
    if len(U) < n: res[lb] = dict(tablets=len(U), note="fewer usable tablets than Haghia Triada; whole deposit used once")
    for _ in range(DRAWS if len(U) >= n else 1):
        S = rng.sample(U, n) if len(U) >= n else U
        # the five commonest words are dropped within the sample, as at Haghia Triada
        drop = topk(collections.Counter(w for ws, _ in S for w in ws), 5)
        S = [(ws - drop, g) for ws, g in S if ws - drop]
        L = link_matrix(S); P = picks(S, 10); v = kappa_link(L, P)
        if v == v: vals.append(v); dens.append(describe(L)); d = kappa_desk(components(L), P); dvals.append(d)
    v = np.array(vals); dv = np.array([x for x in dvals if x == x])
    if not len(v): res[lb] = dict(res.get(lb, {}), tablets_per_draw=n, draws=0, kappa_link=None, kappa_desk=None); print(lb, res[lb], flush=True); continue
    res[lb] = dict(res.get(lb, {}), tablets_per_draw=n, draws=len(v), link_density=round(float(np.mean(dens)), 4),
                   kappa_link=dict(mean=round(float(v.mean()), 3), p5=round(float(np.percentile(v, 5)), 3), p95=round(float(np.percentile(v, 95)), 3),
                                   share_at_or_below_HT=round(float(np.mean(v <= k_ht)), 4)),
                   kappa_desk=dict(mean=round(float(dv.mean()), 3), share_at_or_below_HT=round(float(np.mean(dv <= kd_ht)), 4) if kd_ht == kd_ht else None) if len(dv) else None)
    print(lb, res[lb], flush=True)
OUTF = os.environ.get("OUT") or ROOT + "/data/desk_test.json"; old = json.load(open(OUTF)) if os.path.exists(OUTF) else {}
old[VARIANT] = res; json.dump(old, open(OUTF, "w"), indent=1)
