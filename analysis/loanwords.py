"""Commodity loanwords as anchors: does each proposed word sit on documents recording the commodity its
proposed meaning predicts, more than documents in general do?"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, math
from scipy.stats import hypergeom, combine_pvalues
O = json.load(open(ROOT + "/data/objects.json"))
docs = [o for o in O if o.get("commodities")]
C = [  # word, predicted commodity family, proposal
 ("KU-NI-SU", "grain", "Akkadian kunāšu 'emmer' (Gordon; Best)"),
 ("SA-SA-ME", "oil", "sesame: Akkadian šamaššammū, Greek sēsamon (an oil plant)"),
 ("KU-PA", "cyperus", "cyperus: Linear B ku-pa-ro, Greek kypeiros"),
 ("KU-MI-NA-QE", "spices", "cumin: Semitic kammūn, Greek kyminon"),
]
rows, ps = [], []
for w, fam, prop in C:
    d = [o for o in docs if w in (o.get("words") or "").split()]
    k = sum(fam in o["commodities"] for o in d); n = len(d)
    K = sum(fam in o["commodities"] for o in docs); N = len(docs)
    p = float(hypergeom.sf(k - 1, N, K, n)) if n else None
    rows.append(dict(word=w, proposal=prop, predicted=fam, docs_with_goods=n, with_predicted=k, base_rate=round(K / N, 3), p=round(p, 4) if p is not None else None))
    if p is not None and n: ps.append(p)
comb = combine_pvalues(ps, method="fisher")
out = dict(rows=rows, fisher_combined_p=round(float(comb.pvalue), 4), commodity_docs=len(docs))
print(json.dumps(out, indent=1, ensure_ascii=False))
json.dump(out, open(ROOT + "/data/loanword_tests.json", "w"), ensure_ascii=False, indent=1)
