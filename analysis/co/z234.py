"""Z234 (data/z234_key.json): simple rules vs the corpus model on the held-out rows of both splits."""
import os, sys, json, collections
import numpy as np
from scipy.stats import binomtest
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
import formula_template as T
KN = json.load(open(ROOT + "/data/lore/known_words_z217.json"))["words"]
D = json.load(open(ROOT + "/data/_scratch/z217_data.json"))
reg = collections.defaultdict(collections.Counter)
for o in D["occ"]: reg[o["w"]][o["reg"]] += 1
placeslot = {w for _, _, w, r in T.VAR if r == "PLACE"}
def R1(w): return "religious" if reg[w]["relig"] > reg[w]["admin"] else "person"
def R2(w): return "place" if w in placeslot else R1(w)
SPLITS = {"226": {"T05": "z231_result_T05.json", "TF": "z232_result_TF.json"}, "233": {"T05": "z233_result_T05.json", "TF": "z233_result_TF.json"}}
def score(rows, pred):
    rs = [r for r in rows if r["kind"] != "mixed"]; tot = collections.Counter(r["kind"] for r in rs); hit = collections.Counter(r["kind"] for r in rs if pred(r) == r["kind"])
    t1 = [r for r in rs if KN[r["word"]]["tier"] == 1]
    return dict(n=len(rs), right=sum(hit.values()), accuracy=round(sum(hit.values()) / len(rs), 3), balanced=round(float(np.mean([hit[k] / tot[k] for k in tot])), 3),
                by_kind={k: f"{hit[k]}/{tot[k]}" for k in sorted(tot)}, tier1=f"{sum(pred(r) == r['kind'] for r in t1)}/{len(t1)}")
res = {}; pooled = collections.defaultdict(list)
for sp, arms in SPLITS.items():
    base = json.load(open(ROOT + "/data/" + arms["TF"]))["rows"]
    res[sp] = {"R1": score(base, lambda r: R1(r["word"])), "R2": score(base, lambda r: R2(r["word"]))}
    for a, fn in arms.items():
        rows = json.load(open(ROOT + "/data/" + fn))["rows"]; res[sp][a] = score(rows, lambda r: r["pred"])
        for r in rows: pooled[a].append(r)
    pooled["R1"] += [dict(r, pred=R1(r["word"])) for r in base]; pooled["R2"] += [dict(r, pred=R2(r["word"])) for r in base]
res["pooled"] = {a: score(rs, lambda r: r["pred"]) for a, rs in pooled.items()}
tf = {(i // len(pooled["TF"]) if False else i, r["word"]): r for i, r in enumerate(pooled["TF"])}
a_ = [r["pred"] == r["kind"] for r in pooled["TF"] if r["kind"] != "mixed"]; b_ = [r["pred"] == r["kind"] for r in pooled["R2"] if r["kind"] != "mixed"]
tf_only = sum(x and not y for x, y in zip(a_, b_)); r2_only = sum(y and not x for x, y in zip(a_, b_))
res["mcnemar_TF_vs_R2"] = dict(tf_only=tf_only, r2_only=r2_only, p=binomtest(tf_only, tf_only + r2_only).pvalue if tf_only + r2_only else 1.0)
P = res["pooled"]
res["P1"] = dict(holds=abs(P["R2"]["accuracy"] - P["TF"]["accuracy"]) <= 0.03)
res["P2"] = dict(holds=P["TF"]["balanced"] - P["R2"]["balanced"] >= 0.05)
res["P3"] = dict(holds=res["mcnemar_TF_vs_R2"]["p"] > 0.05)
json.dump(res, open(ROOT + "/data/z234_result.json", "w"), indent=1, ensure_ascii=False, default=lambda x: bool(x) if isinstance(x, np.bool_) else float(x))
print(json.dumps(res, indent=1, ensure_ascii=False, default=lambda x: bool(x) if isinstance(x, np.bool_) else float(x)))
