"""Salgarella (talk, 2025; Element 2024): composite signs are almost all site-specific, but the way they are composed
('configurations') is shared across sites. Test on our corpus with composite logograms written X+Y (data/objects.json
'logograms'): (1) share of composites found at one site only, hapaxes included; (2) for each component (base sign or
added sign), the sites at which it takes part in some composite; (3) is a component more widespread than the
composites it forms, beyond what the documents' distribution over sites gives? Null: site labels shuffled across
documents (each site keeps its number of documents), 10,000 permutations. Writes data/sign_configurations.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, numpy as np
O = json.load(open(ROOT + "/data/objects.json"))
site = {}; comp_docs = collections.defaultdict(set)
for o in O:
    d = re.sub(r"[a-e]$", "", o["id"]); site[d] = o["site"]
    for t in (o.get("logograms") or "").split():
        if "+" in t and "[?]" not in t and "'" not in t: comp_docs[t].add(d)
parts = lambda c: c.split("+")
comp_of = collections.defaultdict(set)
for c in comp_docs:
    for i, p in enumerate(parts(c)): comp_of[("base" if i == 0 else "added") + ":" + p].add(c)
D = sorted({d for s in comp_docs.values() for d in s}); di = {d: i for i, d in enumerate(D)}
S = sorted({site[d] for d in D}); lab = np.array([S.index(site[d]) for d in D])
C = sorted(comp_docs); K = sorted(k for k in comp_of if len(comp_of[k]) >= 2)   # components that occur in 2+ different composites
cd = [np.array([di[d] for d in comp_docs[c]]) for c in C]
kd = [np.array(sorted({di[d] for c in comp_of[k] for d in comp_docs[c]})) for k in K]
def ns(l, idx): return np.array([len(set(l[i])) for i in idx])
obs_c, obs_k = ns(lab, cd), ns(lab, kd)
# for each component: mean number of sites of the composites it forms (how local its composites are)
mean_comp_sites = np.array([np.mean([obs_c[C.index(c)] for c in comp_of[k]]) for k in K])
stat = (obs_k - mean_comp_sites).mean()
rng = np.random.default_rng(7); N = 10000; null = np.empty(N); single_null = np.empty(N)
for i in range(N):
    l = rng.permutation(lab); oc, ok = ns(l, cd), ns(l, kd)
    null[i] = (ok - np.array([np.mean([oc[C.index(c)] for c in comp_of[k]]) for k in K])).mean(); single_null[i] = (oc == 1).mean()
res = dict(n_composites=len(C), single_site_share=round(float((obs_c == 1).mean()), 2), single_site_share_chance=round(float(single_null.mean()), 2),
           p_single=round(float(((single_null >= (obs_c == 1).mean()).sum() + 1) / (N + 1)), 4),
           hapax_share=round(sum(1 for c in C if len(comp_docs[c]) == 1) / len(C), 2),
           components_in_2plus_composites=len(K), component_minus_composite_sites=round(float(stat), 2), chance=round(float(null.mean()), 2),
           p_components_more_shared=round(float(((null >= stat).sum() + 1) / (N + 1)), 4),
           components={k: dict(n_composites=len(comp_of[k]), sites=int(obs_k[i]), mean_sites_of_its_composites=round(float(mean_comp_sites[i]), 2), composites=sorted(comp_of[k])) for i, k in enumerate(K)})
json.dump(res, open(ROOT + "/data/sign_configurations.json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in res.items() if k != "components"})
for k, v in sorted(res["components"].items(), key=lambda x: -x[1]["sites"])[:20]: print(" ", k, v["sites"], "sites; its composites average", v["mean_sites_of_its_composites"], v["composites"][:8])
