"""Z250 (data/z250_key.json): per-text site clustering of every recurring 3-sign family on non-accounting texts."""
import os, json, collections, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z235.py").read(); src = src[:src.index("# P1 order")]
g = {"__name__": "z235part"}; exec(compile(src, "z235_part", "exec"), g)
by, NONACC = g["by"], g["NONACC"]; sg = lambda w: w.split("-")
site = {d: by[d][0]["site"] for d in NONACC}; allsites = [site[d] for d in NONACC]
fam = collections.defaultdict(set)
for d in NONACC:
    for o in by[d]:
        s = sg(o["w"])
        for i in range(len(s) - 2): fam["-".join(s[i:i + 3])].add(d)
fam["DI-KI-T*"] = {d for d in NONACC if any("DI-KI-T" in o["w"] for o in by[d])}
rng = random.Random(250)
def test(docs, n=10000):
    c = collections.Counter(site[d] for d in docs); top = max(c.values())
    null = [max(collections.Counter(rng.sample(allsites, len(docs))).values()) for _ in range(n)]
    return dict(texts=len(docs), by_site=dict(c), top=top, null_mean=round(float(np.mean(null)), 2), p=float(np.mean([x >= top for x in null])))
res = {"P1": test(fam["DI-KI-T*"])}; res["P1"]["holds"] = res["P1"]["p"] < 0.05
rows = {k: test(v, 4000) for k, v in fam.items() if len(v) >= 4 and k != "DI-KI-T*"}
sig = [k for k, v in rows.items() if v["p"] < 0.05]
res["P2"] = dict(families=len(rows), clustering=len(sig), share=round(len(sig) / max(len(rows), 1), 3), which=sig,
                 dikte_rank=1 + sum(v["p"] < res["P1"]["p"] for v in rows.values()), holds=len(sig) / max(len(rows), 1) <= 0.2)
res["P3"] = rows
json.dump(res, open(ROOT + "/data/z250_result.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: res[k] for k in ("P1", "P2")}, indent=1, ensure_ascii=False)); [print(k, v["texts"], v["by_site"], v["p"]) for k, v in sorted(rows.items(), key=lambda x: x[1]["p"])]
