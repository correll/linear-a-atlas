"""Z252 (data/z252_key.json): formula parts by vessel shape (data/objects.json 'shape')."""
import os, json, collections
from scipy.stats import fisher_exact
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z235.py").read(); src = src[:src.index("# P1 order")]
g = {"__name__": "z235part"}; exec(compile(src, "z235_part", "exec"), g)
src2 = open(ROOT + "/analysis/co/z235.py").read(); src2 = src2[src2.index("def role(w):"):src2.index("texts = []")]; exec(src2, g)
by, NONACC, role = g["by"], g["NONACC"], g["role"]
OB = {x["id"]: x for x in json.load(open(ROOT + "/data/objects.json"))}
V = [d for d in NONACC if by[d][0]["cls"] in ("stone_vessel", "clay_vessel") and OB.get(d, {}).get("shape")]
shape = {d: OB[d]["shape"] for d in V}; R = {d: {role(o["w"]) for o in by[d]} - {None} for d in V}
LT = [d for d in V if shape[d] == "libation table"]; OT = [d for d in V if shape[d] != "libation table"]
op = lambda ds: sum(0 in R[d] for d in ds)
t = [[op(LT), len(LT) - op(LT)], [op(OT), len(OT) - op(OT)]]
by_shape = collections.defaultdict(lambda: collections.Counter())
for d in V:
    s = shape[d]; by_shape[s]["texts"] += 1; by_shape[s]["4+words"] += len(by[d]) >= 4
    for r in R[d]: by_shape[s][{0: "opener", 2: "SA-SA-RA-ME", 3: "U-NA-KA-NA-SI", 4: "I-PI-NA-MA", 5: "SI-RU-TE"}[r]] += 1
res = dict(vessel_texts_with_shape=len(V), without_shape=sum(1 for d in NONACC if by[d][0]["cls"] in ("stone_vessel", "clay_vessel")) - len(V),
           P1=dict(table=t, p=float(fisher_exact(t, alternative="greater")[1])), P2={k: dict(v) for k, v in by_shape.items()},
           opener_off_tables=[(d, shape[d]) for d in OT if 0 in R[d]])
res["P1"]["holds"] = res["P1"]["p"] < 0.05
json.dump(res, open(ROOT + "/data/z252_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
