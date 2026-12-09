"""Crete-wide and local vocabulary. For every word on 2+ documents: at how many sites is it attested, against chance
(site labels shuffled across documents, each site keeping its number of documents; 10,000 permutations)? Then: do
words of different kinds (our evidence labels at 80%+: person, place, transaction, religious, other, name) differ in
spread? And are words written only with signs shared with Linear B more widespread than words that use Linear A-only
signs? Linear B control: the same test on Knossos/Pylos/Thebes/... words, where person names and place names are known
from the Linear B lexicon is not available here, so the control is restricted to overall spread.
Writes data/word_spread.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, numpy as np
from scipy import sparse
O = json.load(open(ROOT + "/data/objects.json")); L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
docs = collections.defaultdict(set); site = {}
for o in O:
    d = re.sub(r"[a-e]$", "", o["id"]); site[d] = o["site"]
    for w in (o.get("words") or "").split():
        if "-" in w and "[" not in w and "?" not in w: docs[d].add(w)
D = sorted(docs); di = {d: i for i, d in enumerate(D)}; S = sorted({site[d] for d in D}); si = {s: i for i, s in enumerate(S)}
occ = collections.defaultdict(list)
for d in D:
    for w in docs[d]: occ[w].append(di[d])
W = [w for w in occ if len(occ[w]) >= 2]
rows = [k for k, w in enumerate(W) for _ in occ[w]]; cols = [i for w in W for i in occ[w]]
P = sparse.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(W), len(D)))
lab = np.array([si[site[d]] for d in D])
def nsites(l):
    Sm = np.zeros((len(D), len(S))); Sm[np.arange(len(D)), l] = 1
    return np.asarray((P @ Sm > 0).sum(1)).ravel()
obs = nsites(lab); N = 10000; rng = np.random.default_rng(3)
null = np.zeros((N, len(W)), dtype=np.int16)
for i in range(N): null[i] = nsites(rng.permutation(lab))
exp = null.mean(0)
SIMPLE_AB = set("A E I O U DA DE DI DO DU JA JE JO JU KA KE KI KO KU MA ME MI MO MU NA NE NI NO NU PA PE PI PO PU QA QE QI QO RA RE RI RO RU SA SE SI SO SU TA TE TI TO TU WA WE WI WO ZA ZE ZO ZU PA₃ RA₂ PU₂ TA₂ RO₂ RA₃ PA2 RA2".split())
def script(w): return "shared signs only" if all(s in SIMPLE_AB for s in w.split("-")) else "uses Linear A-only signs"
def kind(w):
    e = L.get(w)
    if not e: return "unlabelled"
    return e["label"] if float(e["label_p"]) >= .8 else "unlabelled"
groups = collections.defaultdict(list)
for k, w in enumerate(W): groups[("kind", kind(w))].append(k); groups[("script", script(w))].append(k)
res = {}
for g, ix in sorted(groups.items()):
    ix = np.array(ix); o_mean = obs[ix].mean(); n_mean = null[:, ix].mean(1)
    multi_o = (obs[ix] >= 2).mean(); multi_n = (null[:, ix] >= 2).mean(1)
    res[f"{g[0]}: {g[1]}"] = dict(n_words=len(ix), mean_sites=round(float(o_mean), 2), mean_sites_chance=round(float(n_mean.mean()), 2),
        share_multi_site=round(float(multi_o), 2), share_multi_site_chance=round(float(multi_n.mean()), 2),
        p_more_spread=round(float(((n_mean >= o_mean).sum() + 1) / (N + 1)), 4), p_less_spread=round(float(((n_mean <= o_mean).sum() + 1) / (N + 1)), 4))
words = {w: dict(n_docs=len(occ[w]), n_sites=int(obs[k]), sites_by_chance=round(float(exp[k]), 2), kind=kind(w), script=script(w),
                 sites=sorted({site[D[i]] for i in occ[w]})) for k, w in enumerate(W)}
json.dump(dict(groups=res, words=words), open(ROOT + "/data/word_spread.json", "w"), indent=1, ensure_ascii=False)
for g, x in res.items(): print(f"{g:40s} n={x['n_words']:3d} sites {x['mean_sites']:.2f} vs {x['mean_sites_chance']:.2f}; multi-site {x['share_multi_site']:.2f} vs {x['share_multi_site_chance']:.2f}; p(more)={x['p_more_spread']} p(less)={x['p_less_spread']}")
print("all words:", len(W), "multi-site", round(float((obs >= 2).mean()), 2), "chance", round(float((null >= 2).mean()), 2))
print("Crete-wide (3+ sites):", sorted([(int(obs[k]), w, kind(w)) for k, w in enumerate(W) if obs[k] >= 3], reverse=True)[:30])

# Relative tests: the shuffle above ignores that documents of one archive share topics, so every kind of word is less
# spread than chance. Compare kinds with each other instead: permute the labels among words with the same number of
# documents (strata), 10,000 times.
def strat_test(a_ix, b_ix, N=10000, seed=5):
    ix = np.array(list(a_ix) + list(b_ix)); lab_ = np.array([1] * len(a_ix) + [0] * len(b_ix)); multi = (obs[ix] >= 2).astype(float)
    nd = np.array([min(len(occ[W[k]]), 6) for k in ix]); stat = multi[lab_ == 1].mean() - multi[lab_ == 0].mean()
    r = np.random.default_rng(seed); cnt = 0
    for _ in range(N):
        l2 = lab_.copy()
        for v in np.unique(nd):
            m = nd == v; l2[m] = r.permutation(l2[m])
        if multi[l2 == 1].mean() - multi[l2 == 0].mean() >= stat: cnt += 1
    return round(float(stat), 2), round((cnt + 1) / (N + 1), 4)
kix = lambda *ks: [k for k, w in enumerate(W) if kind(w) in ks]
tests = {
 "shared-sign words more spread than words with Linear A-only signs": strat_test([k for k, w in enumerate(W) if script(w) == "shared signs only"], [k for k, w in enumerate(W) if script(w) != "shared signs only"]),
 "transaction + religious words more spread than person/name words": strat_test(kix("transaction", "religious"), kix("person", "name")),
 "transaction words more spread than person/name words": strat_test(kix("transaction"), kix("person", "name")),
 "religious words more spread than person/name words": strat_test(kix("religious"), kix("person", "name")),
}
R = json.load(open(ROOT + "/data/word_spread.json")); R["relative_tests"] = {k: dict(difference_in_multi_site_share=v[0], p=v[1]) for k, v in tests.items()}
json.dump(R, open(ROOT + "/data/word_spread.json", "w"), indent=1, ensure_ascii=False)
for k, v in tests.items(): print(f"{k}: difference {v[0]}, p = {v[1]}")
