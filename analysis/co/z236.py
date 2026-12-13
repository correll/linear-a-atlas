"""Z236 (data/z236_key.json): formula order without the place slot; site-specific spellings of the fixed words."""
import os, sys, json, collections, random, itertools
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
sys.argv = [sys.argv[0]]
import importlib.util
src = open(ROOT + "/analysis/co/z235.py").read(); src = src[:src.index("# P2 register classifier")]   # reuse corpus, role() and inversions() without rerunning Z235's tests
src = src.replace('res["P1"]["holds"]', '_z235_P1_holds'); g = {"__name__": "z235part"}; exec(compile(src, "z235_part", "exec"), g)
by, role, inversions, NONACC, FORM = g["by"], g["role"], g["inversions"], g["NONACC"], g["FORM"]
rng = random.Random(236); res = {}
texts = []
for d in FORM:
    seq = [r for r in (role(o["w"]) for o in by[d]) if r is not None]
    if len(seq) >= 2: texts.append((d, seq))
obs = sum(inversions(s) for _, s in texts)
null = [sum(inversions(rng.sample(s, len(s))) for _, s in texts) for _ in range(10000)]
res["P1"] = dict(texts=len(texts), inversions=obs, null_mean=float(np.mean(null)), p=float(np.mean([x <= obs for x in null])))
res["P1"]["holds"] = obs == 0 and res["P1"]["p"] < 0.01
fam = collections.defaultdict(list)
for d in NONACC:
    for o in by[d]:
        r = role(o["w"])
        if r is not None: fam[r].append((o["w"], o["site"], d))
NAMES = {0: "opener", 2: "F2 SA-SA-RA-ME", 3: "F3 U-NA-KA-NA-SI", 4: "F4 I-PI-NA-MA", 5: "F5 SI-RU-TE"}
def stat(F):
    s_same = s_n = c_same = c_n = 0
    for toks in F.values():
        for (w1, s1, _), (w2, s2, _) in itertools.combinations(toks, 2):
            if s1 == s2: s_same += w1 == w2; s_n += 1
            else: c_same += w1 == w2; c_n += 1
    return s_same / s_n - c_same / c_n, s_same, s_n, c_same, c_n
obs2 = stat(fam); null2 = []
for _ in range(10000):
    F2 = {}
    for k, toks in fam.items():
        sites = [t[1] for t in toks]; rng.shuffle(sites); F2[k] = [(t[0], s, t[2]) for t, s in zip(toks, sites)]
    null2.append(stat(F2)[0])
res["P2"] = dict(diff=round(obs2[0], 3), same_site_identical=f"{obs2[1]}/{obs2[2]}", cross_site_identical=f"{obs2[3]}/{obs2[4]}", p=float(np.mean([x >= obs2[0] for x in null2])))
res["P2"]["holds"] = res["P2"]["p"] < 0.05
per = {}
for k, toks in sorted(fam.items()):
    t = collections.defaultdict(collections.Counter)
    for w, s, _ in toks: t[s][w] += 1
    per[NAMES[k]] = {s: dict(c) for s, c in t.items()}
    # per-family test
    o = stat({k: toks}); nl = []
    for _ in range(2000):
        sites = [x[1] for x in toks]; rng.shuffle(sites); nl.append(stat({k: [(x[0], s, x[2]) for x, s in zip(toks, sites)]})[0])
    per[NAMES[k]]["_diff_p"] = [round(o[0], 3), float(np.mean([x >= o[0] for x in nl]))]
res["P3"] = per
json.dump(res, open(ROOT + "/data/z236_result.json", "w"), indent=1, ensure_ascii=False, default=float)
print(json.dumps(res, indent=1, ensure_ascii=False, default=float))
