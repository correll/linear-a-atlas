"""Z249 (data/z249_key.json): site concentration of the Dikte and Ida word families on non-accounting texts."""
import os, json, collections, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z235.py").read(); src = src[:src.index("# P1 order")]
g = {"__name__": "z235part"}; exec(compile(src, "z235_part", "exec"), g)
by, NONACC = g["by"], g["NONACC"]
toks = [(o["w"], o["site"], d) for d in NONACC for o in by[d]]
FAM = {"Dikte": lambda w: "DI-KI-T" in w, "Ida": lambda w: w.startswith("I-DA") or w.endswith("-I-DA")}
rng = random.Random(249); res = {}; sites = [t[1] for t in toks]
for k, f in FAM.items():
    ft = [t for t in toks if f(t[0])]; c = collections.Counter(t[1] for t in ft); top = max(c.values())
    null = [max(collections.Counter(rng.sample(sites, len(ft))).values()) for _ in range(10000)]
    res[k] = dict(tokens=[list(t) for t in ft], by_site=dict(c), top=top, null_mean=round(float(np.mean(null)), 2), p=float(np.mean([x >= top for x in null])),
                  site_share_of_all=round(collections.Counter(sites)[c.most_common(1)[0][0]] / len(sites), 3))
res["P1"] = dict(holds=res["Dikte"]["p"] < 0.05)
json.dump(res, open(ROOT + "/data/z249_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
