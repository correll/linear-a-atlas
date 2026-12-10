"""Z118 (pre-registered 21:0xZ): do Z41 stem + 1 variants share a scribe with their stem more or less than chance?"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, collections, aegean
V = {v: x[0][2] for v, x in json.load(open(ROOT + "/data/z40_hapax_splits.json"))["Z41"]["words"].items() if len(x) == 1}
docs = collections.defaultdict(set); SC = {}; SITE = {}
for d in aegean.load("lineara"):
    sc = (d.meta.scribe or "").strip()
    if sc and "?" not in sc: SC[d.id] = sc; SITE[d.id] = d.meta.site
    for t in d.tokens:
        if t.kind.value == "word": docs[t.text].add(d.id)
fam = []
for v, stem in V.items():
    A = [i for i in docs[v] if i in SC]; B = [i for i in docs[stem] if i in SC]
    if A and B: fam.append((v, stem, A, B))
def stat(L): return sum(1 for v, s, A, B in fam if {L[i] for i in A} & {L[i] for i in B}) / len(fam)
obs = stat(SC); bysite = collections.defaultdict(list)
for i in SC: bysite[SITE[i]].append(i)
rng = random.Random(118); null = []
for _ in range(10000):
    L = {}
    for s, ids in bysite.items():
        lab = [SC[i] for i in ids]; rng.shuffle(lab); L.update(zip(ids, lab))
    null.append(stat(L))
mu = sum(null) / len(null); p = (1 + sum(abs(x - mu) >= abs(obs - mu) for x in null)) / 10001
out = dict(families=len(fam), share_same_scribe=round(obs, 3), null_mean=round(mu, 3), p_two_sided=round(p, 4),
           examples=[(v, s, sorted({SC[i] for i in A}), sorted({SC[i] for i in B})) for v, s, A, B in fam][:20])
json.dump(out, open(ROOT + "/data/z118_variant_scribes.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, ensure_ascii=False)[:1500])
