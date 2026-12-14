"""Z279 (data/z279_key.json): immediate successor of each fixed formula word when the text continues."""
import os, json
from scipy.stats import fisher_exact
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z235.py").read(); src = src[:src.index("def inversions")]
g = {"__name__": "p"}; exec(compile(src, "z235p", "exec"), g)
by, role, FORM = g["by"], g["role"], g["FORM"]; NEXT = {2: 3, 3: 4, 4: 5}; NAME = {2: "SA-SA-RA-ME", 3: "U-NA-KA-NA-SI", 4: "I-PI-NA-MA"}
rows = {r: [] for r in NEXT}
for d in sorted(FORM):
    ws = [o["w"] for o in sorted(by[d], key=lambda o: o["pos"])]
    for i, w in enumerate(ws):
        r = role(w)
        if r in NEXT:
            nxt = [x for x in ws[i + 1:] if len(x.split("-")) >= 2]
            if nxt: rows[r].append(dict(doc=d, word=w, next=nxt[0], canonical=role(nxt[0]) == NEXT[r]))
tab = {NAME[r]: dict(continuing=len(v), canonical=sum(x["canonical"] for x in v), cases=v) for r, v in rows.items()}
a = tab["I-PI-NA-MA"]; b_c = tab["SA-SA-RA-ME"]["canonical"] + tab["U-NA-KA-NA-SI"]["canonical"]; b_n = tab["SA-SA-RA-ME"]["continuing"] + tab["U-NA-KA-NA-SI"]["continuing"]
p = fisher_exact([[a["canonical"], a["continuing"] - a["canonical"]], [b_c, b_n - b_c]], alternative="greater")[1]
res = dict(table=tab, fisher_p=round(float(p), 4), P1=dict(holds=bool(p < 0.05)))
json.dump(res, open(ROOT + "/data/z279_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
