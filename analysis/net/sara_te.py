"""Schoep (1994-95, 2002) notes that SA-RA2 never shares a Haghia Triada tablet with TE (read as incoming goods), and
takes SA-RA2 for outgoing goods or a destination. Is the exclusion beyond chance? Permutation test: keep each tablet's
word count and each word's number of tablets, place words on tablets at random in proportion to tablet length
(10,000 permutations), and count how often SA-RA2 and TE share no tablet. Linear B control: the same test for every
pair of words with similar tablet counts at Pylos and Knossos, to show how often such exclusions arise for
unrelated terms. Writes data/sara_te.json."""
import os, json, random, collections
import numpy as np
import aegean
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
NPERM = int(os.environ.get("NPERM", 10000)); rng = np.random.default_rng(29)
def words(d): return [t.text.upper().replace("₂", "2") for t in d.tokens if t.kind.value == "word" or (t.kind.value == "logogram" and t.text.upper() == "TE")]
HT = [d for d in aegean.load("lineara") if d.meta.site == "Haghia Triada" and d.meta.support == "Tablet"]
W = [words(d) for d in HT]; L = np.array([max(len(w), 1) for w in W], float)
def pexcl(na, nb, L, n=NPERM):
    """share of permutations in which two words on na and nb tablets share none, tablets drawn by length"""
    p = L / L.sum(); hit = 0
    for _ in range(n):
        a = set(rng.choice(len(L), na, replace=False, p=p)); b = set(rng.choice(len(L), nb, replace=False, p=p)); hit += not (a & b)
    return hit / n
tabs = collections.defaultdict(set)
for i, w in enumerate(W):
    for x in w: tabs[x].add(i)
na, nb, both = len(tabs["SA-RA2"]), len(tabs["TE"]), len(tabs["SA-RA2"] & tabs["TE"])
res = dict(tablets=len(HT), sara2_tablets=na, te_tablets=nb, shared=both, p_no_overlap_by_chance=round(pexcl(na, nb, L), 4) if both == 0 else None)
# deposit-stratified version: each word keeps its number of tablets in each deposit (Villa, Casa del Lebete, other)
dep = lambda d: "Villa" if "Villa" in d.meta.findspot else ("Casa" if "Casa" in d.meta.findspot else "other")
G = collections.defaultdict(list)
for i, d in enumerate(HT): G[dep(d)].append(i)
def pexcl_strat(A, B, n=NPERM):
    hit = 0
    for _ in range(n):
        a, b = set(), set()
        for g, idx in G.items():
            idx = np.array(idx); p = L[idx] / L[idx].sum(); ka = sum(dep(HT[i]) == g for i in A); kb = sum(dep(HT[i]) == g for i in B)
            if ka: a |= set(rng.choice(idx, ka, replace=False, p=p))
            if kb: b |= set(rng.choice(idx, kb, replace=False, p=p))
        hit += not (a & b)
    return hit / n
res["by_deposit"] = {g: dict(tablets=len(idx), sara2=sum(dep(HT[i]) == g for i in tabs["SA-RA2"]), te=sum(dep(HT[i]) == g for i in tabs["TE"])) for g, idx in G.items()}
res["p_no_overlap_within_deposits"] = round(pexcl_strat(tabs["SA-RA2"], tabs["TE"]), 4)
scr = lambda i: HT[i].meta.scribe or None
res["scribes"] = dict(sara2=sorted({scr(i) for i in tabs["SA-RA2"] if scr(i)}), te=sorted({scr(i) for i in tabs["TE"] if scr(i)}))
print(res, flush=True)
# Linear B control: how often do pairs of frequent terms with similar counts never share a tablet, beyond chance?
ctl = {}
for site in ("PY", "KN"):
    D = [d for d in aegean.load("damos") if d.id.startswith(site)]
    Wb = [[t.text for t in d.tokens if t.kind.value == "word"] for d in D]; Lb = np.array([max(len(w), 1) for w in Wb], float)
    tb = collections.defaultdict(set)
    for i, w in enumerate(Wb):
        for x in set(w): tb[x].add(i)
    cand = [x for x, s in tb.items() if na / 2 <= len(s) <= na * 2 and "-" in x]
    pairs = [(a, b) for a in cand for b in cand if a < b and nb / 2 <= len(tb[b]) <= nb * 2]
    excl = [(a, b) for a, b in pairs if not (tb[a] & tb[b])]
    sub = random.Random(7).sample(excl, min(30, len(excl)))
    ps = [pexcl(len(tb[a]), len(tb[b]), Lb, 2000) for a, b in sub]
    ctl[site] = dict(pairs=len(pairs), exclusive=len(excl), share_exclusive=round(len(excl) / len(pairs), 3) if pairs else None,
                     exclusive_with_p_below_0_05=round(float(np.mean(np.array(ps) < 0.05)), 3) if ps else None, checked=len(sub))
    print(site, ctl[site], flush=True)
res["linear_b_control"] = ctl
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/sara_te.json", "w"), indent=1)
