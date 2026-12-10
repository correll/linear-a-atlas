"""Plan P14 I1 (owner, 9 Dec 20:29 local: "integrate all the mosaics and drawings ... use locations where things have
been found as priors"). The image catalogue (data/iconography.json: wall paintings, relief vessels, sealings and metalwork
from Minoan Crete and Akrotiri, our own descriptions, theme tags) gives each SITE a prior over document genres:
p(genre | site) proportional to 1 + ALPHA * (theme hits for that genre among the site's images made while Linear A was in
use; 'partly' contemporary counts half). Test: do the site priors fit the genres of that site's Linear A documents
(calibrated probabilities from co/story_genres_la.py) better than when the image sets are given to the wrong sites?
All permutations of image sets among the sites are enumerated (exact test). Score = sum over documents of
sum_g p_doc(g) * log p(g | site). Writes data/iconography_priors.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, math, itertools, collections
ALPHA = float(_os.environ.get("ALPHA", 1.0))
IC = json.load(open(ROOT + "/data/iconography.json")); GLA = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]
GEN = sorted(next(iter(GLA.values()))["p"])
hits = collections.defaultdict(collections.Counter)
for it in IC["items"]:
    w = {"yes": 1.0, "partly": 0.5}.get(it["contemporary_with_linear_a"], 0.0)
    for t in it["themes"]:
        for g in IC["theme_to_genre"][t]: hits[it["site"]][g] += w
def prior(c):
    v = {g: 1 + ALPHA * c.get(g, 0) for g in GEN}; s = sum(v.values()); return {g: x / s for g, x in v.items()}
docs = collections.defaultdict(list)
for d, v in GLA.items(): docs[v["site"]].append(v["p"])
sites = sorted(s for s in hits if docs.get(s))
def score(assign):
    return sum(sum(p[g] * math.log(prior(hits[img])[g]) for g in GEN) for s, img in zip(sites, assign) for p in docs[s])
obs = score(sites); perms = list(itertools.permutations(sites)); null = [score(a) for a in perms]
ge = sum(x >= obs - 1e-9 for x in null)
per_site = {}
for s in sites:
    pr = prior(hits[s]); m = {g: sum(p[g] for p in docs[s]) / len(docs[s]) for g in GEN}
    per_site[s] = dict(documents=len(docs[s]), image_hits=dict(hits[s]), prior_top=sorted(pr, key=pr.get, reverse=True)[:3],
                       documents_top=sorted(m, key=m.get, reverse=True)[:3], own_score=round(sum(sum(p[g] * math.log(pr[g]) for g in GEN) for p in docs[s]), 2))
out = dict(alpha=ALPHA, sites=sites, permutations=len(perms), observed=round(obs, 2), null_mean=round(sum(null) / len(null), 2), p=round(ge / len(perms), 4), per_site=per_site)
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/iconography_priors.json", "w"), indent=1)
