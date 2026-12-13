"""Z237 (data/z237_key.json): how the libation formula is shortened."""
import os, sys, json, collections, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z235.py").read(); src = src[:src.index("# P1 order")]
g = {"__name__": "z235part"}; exec(compile(src, "z235_part", "exec"), g)
src2 = open(ROOT + "/analysis/co/z235.py").read(); src2 = src2[src2.index("def role(w):"):src2.index("texts = []")]; exec(src2, g)
by, role, NONACC = g["by"], g["role"], g["NONACC"]
R = [0, 2, 3, 4, 5]; rng = random.Random(237)
pats = {}
for d in NONACC:
    rs = sorted({role(o["w"]) for o in by[d]} - {None})
    if rs: pats[d] = rs
contig = lambda rs: [R.index(x) for x in rs] == list(range(R.index(rs[0]), R.index(rs[-1]) + 1))
end = lambda rs: 0 in rs or 5 in rs
mid = [rs for rs in pats.values() if 2 <= len(rs) <= 4]; short = [rs for rs in pats.values() if 1 <= len(rs) <= 4]
o1 = sum(map(contig, mid)); n1 = [sum(contig(sorted(rng.sample(R, len(rs)), key=R.index)) for rs in mid) for _ in range(10000)]
o2 = sum(map(end, short)); n2 = [sum(end(rng.sample(R, len(rs))) for rs in short) for _ in range(10000)]
res = dict(P1=dict(texts=len(mid), unbroken=o1, expected=float(np.mean(n1)), p=float(np.mean([x >= o1 for x in n1]))),
           P2=dict(texts=len(short), with_an_end=o2, expected=float(np.mean(n2)), p=float(np.mean([x >= o2 for x in n2]))),
           P3=dict(role_counts={k: sum(k in rs for rs in pats.values()) for k in R}, patterns=collections.Counter("-".join(map(str, rs)) for rs in pats.values()),
                   broken=[(d, rs) for d, rs in pats.items() if 2 <= len(rs) <= 4 and not contig(rs)], full=[d for d, rs in pats.items() if len(rs) == 5]))
res["P1"]["holds"] = res["P1"]["p"] < 0.05; res["P2"]["holds"] = res["P2"]["p"] < 0.05
json.dump(res, open(ROOT + "/data/z237_result.json", "w"), indent=1, ensure_ascii=False, default=float)
print(json.dumps(res, indent=1, ensure_ascii=False, default=float))
