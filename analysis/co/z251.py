"""Z251 (data/z251_key.json): opener and other formula parts by object type."""
import os, json
from scipy.stats import fisher_exact
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z235.py").read(); src = src[:src.index("# P1 order")]
g = {"__name__": "z235part"}; exec(compile(src, "z235_part", "exec"), g)
src2 = open(ROOT + "/analysis/co/z235.py").read(); src2 = src2[src2.index("def role(w):"):src2.index("texts = []")]; exec(src2, g)
by, NONACC, role = g["by"], g["NONACC"], g["role"]
ves = lambda d: by[d][0]["cls"] in ("stone_vessel", "clay_vessel")
R = {d: {role(o["w"]) for o in by[d]} - {None} for d in NONACC}
V = [d for d in NONACC if ves(d)]; O = [d for d in NONACC if not ves(d)]
op = lambda ds: sum(0 in R[d] for d in ds)
t1 = [[op(V), len(V) - op(V)], [op(O), len(O) - op(O)]]
Vf = [d for d in V if R[d]]; Of = [d for d in O if R[d]]
t2 = [[op(Vf), len(Vf) - op(Vf)], [op(Of), len(Of) - op(Of)]]
res = dict(P1=dict(table=t1, p=float(fisher_exact(t1, alternative="greater")[1])), P2=dict(table=t2, p=float(fisher_exact(t2, alternative="greater")[1])),
           P3={d: [by[d][0]["cls"], by[d][0]["site"], [o["w"] for o in by[d]]] for d in Of},
           sasarame=dict(vessels=sum(2 in R[d] for d in V), other=sum(2 in R[d] for d in O)))
res["P1"]["holds"] = res["P1"]["p"] < 0.05
json.dump(res, open(ROOT + "/data/z251_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
