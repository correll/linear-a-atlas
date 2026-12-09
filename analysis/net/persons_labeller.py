"""Words recorded by 3+ hands, labelled as persons by ONE labeller applied to both scripts (literature-free).
Labeller: the usage model of the word-kind dictionary (analysis/co/factors.py: quantity, position, spread, sites,
length, support) trained on one Linear B archive's known kinds and applied to another corpus, with no Linear A
anchors at all and the training archive's kind frequencies as prior (PRIOR=flat for a flat one). Knossos words are labelled by the Pylos-trained labeller, Pylos words by the
Knossos-trained one, Linear A words by each in turn; so no corpus is labelled by a model that saw its own answers.
A word is a person when P(person) >= THR, the threshold that maximises held-out F1 for persons on Linear B
(chosen before looking at Linear A). The labeller's precision for persons on the held-out Linear B archive
is reported, since it decides how far the counts can be read as persons. Counts: words recorded by 3+ hands at
Haghia Triada against Knossos and Pylos sampled to Haghia Triada's hand profile (DRAWS draws).
Writes data/persons_labeller.json."""
import os, sys, json, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
src = open(ROOT + "/analysis/net/specialisation.py").read(); exec(src[:src.index("res = {}")])
sys.path.insert(0, ROOT + "/analysis/co"); sys.path.insert(0, ROOT + "/analysis")
import factors as FX
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
LBK = {**SERIES_GOLD, **GOLD}; DRAWS = int(os.environ.get("DRAWS", 2000)); THR = float(os.environ.get("THR", .5))
O = {o["id"]: o["site"] for o in json.load(open(ROOT + "/data/objects.json"))}
la_docs = list(aegean.load("lineara"))
FA = FX.extract(la_docs, lambda i: O.get(i, re.match(r"[A-Z]+", i).group(0)), lambda i: re.search(r"[A-Z]Z[a-g]", i) is not None)
FBa = {a: FX.extract([d for d in aegean.load("damos") if d.id.startswith(a)], lambda i: i[:2], lambda i: " Z" in i) for a in ("KN", "PY")}
gold = {a: {w: FX.MAP_LB[LBK[w]] for w in FBa[a] if LBK.get(w) in FX.MAP_LB} for a in ("KN", "PY")}
values = {f: sorted({F[w][f] for F in [FA, *FBa.values()] for w in F}) for f in FX.FACTORS}
EMPTY = {f: {k: collections.Counter() for k in FX.KINDS} for f in FX.FACTORS}; NZ = {k: 0 for k in FX.KINDS}
flat = {k: 1 / len(FX.KINDS) for k in FX.KINDS}
PRIOR = os.environ.get("PRIOR", "training")
def labeller(train):
    T, n = FX.table(FBa[train], gold[train]); P = FX.probs(T, n, EMPTY, NZ, 0, values)
    c = collections.Counter(gold[train].values()); pr = flat if PRIOR == "flat" else {k: (c[k] + 1) / (sum(c.values()) + len(FX.KINDS)) for k in FX.KINDS}
    return lambda F, w: FX.posterior(F[w], P, pr)["person"] if w in F else None
L = {a: labeller(a) for a in ("KN", "PY")}
# threshold chosen on Linear B alone: the one maximising mean held-out F1 for persons over the two directions
def f1(tr, te, thr):
    lab = {w: L[tr](FBa[te], w) >= thr for w in gold[te]}; tp = sum(lab[w] and gold[te][w] == "person" for w in lab)
    pr = tp / max(sum(lab.values()), 1); rc = tp / max(sum(g == "person" for g in gold[te].values()), 1); return 2 * pr * rc / max(pr + rc, 1e-9)
grid = [round(x, 2) for x in np.arange(.05, .96, .05)]
F = {t: np.mean([f1("PY", "KN", t), f1("KN", "PY", t)]) for t in grid}
if "THR" not in os.environ: THR = max(F, key=F.get)
res = {"threshold": THR, "threshold_rule": "max mean held-out F1 on Linear B", "f1_by_threshold": {str(k): round(v, 3) for k, v in F.items()}, "prior": os.environ.get("PRIOR", "training")}
# labeller quality on the held-out archive
for tr, te in (("PY", "KN"), ("KN", "PY")):
    lab = {w: L[tr](FBa[te], w) >= THR for w in gold[te]}; tp = sum(lab[w] and gold[te][w] == "person" for w in lab)
    res[f"trained_{tr}_on_{te}"] = dict(words=len(lab), labelled_person=sum(lab.values()), precision=round(tp / max(sum(lab.values()), 1), 3),
                                        recall=round(tp / max(sum(g == "person" for g in gold[te].values()), 1), 3))
print({k: v for k, v in res.items() if k.startswith("trained")}, flush=True)
def multi(T, is_person):
    H = collections.defaultdict(set)
    for h, ws, _ in T:
        for w in ws: H[w].add(h)
    m = [w for w, hs in H.items() if len(hs) >= 3]
    return len(m), sum(bool(is_person(w)) for w in m), sorted(m)
HT = LA["HT"]; prof = profile(HT)
for tr in ("PY", "KN"):
    n_all, n_p, words = multi(HT, lambda w: (L[tr](FA, w) or 0) >= THR)
    res[f"HT_labelled_by_{tr}"] = dict(multi_hand_words=n_all, persons=n_p,
                                       words={w: round(L[tr](FA, w), 2) if w in FA else None for w in words})
for te, tr in (("KN", "PY"), ("PY", "KN")):
    vp, va = [], []
    for _ in range(DRAWS):
        M = matched(LB[te], prof)
        if M: a, p, _ = multi(M, lambda w: (L[tr](FBa[te], w) or 0) >= THR); va.append(a); vp.append(p)
    ht_p = res[f"HT_labelled_by_{tr}"]["persons"]
    res[f"{te}_labelled_by_{tr}"] = dict(draws=len(vp), persons=dict(summarise(vp), share_at_or_above_HT=round(float(np.mean(np.array(vp) >= ht_p)), 4)),
                                         multi_hand_words=summarise(va))
    print(te, res[f"{te}_labelled_by_{tr}"], "HT", res[f"HT_labelled_by_{tr}"], flush=True)
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/persons_labeller.json", "w"), indent=1, ensure_ascii=False, default=float)
# names vs terms shared by same-hand tablets (Fig. 2C), with the same labeller on both sides:
# excess = P(share a word of that kind | same hand) - P(... | different hands); person = P(person) >= THR, term = below
def exc_lab(T, isp, want_person):
    same, diff = [], []
    for a, b in itertools.combinations(T, 2):
        A = {w for w in a[1] if isp(w) is not None and isp(w) == want_person}; B = {w for w in b[1] if isp(w) is not None and isp(w) == want_person}
        if A and B: (same if a[0] == b[0] else diff).append(bool(A & B))
    return (np.mean(same) - np.mean(diff)) if same and diff else np.nan
LAB = {("HT", tr): {w: L[tr](FA, w) >= THR for w in FA} for tr in ("PY", "KN")}
LAB.update({(te, tr): {w: L[tr](FBa[te], w) >= THR for w in FBa[te]} for te, tr in (("KN", "PY"), ("PY", "KN"))})
nt = {}
for kind, wp in (("names", True), ("terms", False)):
    row = {}
    for tr in ("PY", "KN"):
        row[f"HT_labelled_by_{tr}"] = round(float(exc_lab(HT, LAB[("HT", tr)].get, wp)), 3)
    for te, tr in (("KN", "PY"), ("PY", "KN")):
        v = [exc_lab(M, LAB[(te, tr)].get, wp) for M in (matched(LB[te], prof) for _ in range(int(os.environ.get("NTDRAWS", 200)))) if M]
        v = [x for x in v if x == x]; ht = row[f"HT_labelled_by_{tr}"]
        row[f"{te}_labelled_by_{tr}"] = dict(summarise(v), share_at_or_below_HT=round(float(np.mean(np.array(v) <= ht)), 4))
    nt[kind] = row; print(kind, row, flush=True)
res["names_vs_terms_same_labeller"] = nt
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/persons_labeller.json", "w"), indent=1, ensure_ascii=False, default=float)
