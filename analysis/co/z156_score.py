"""Z156 scoring (pass rule of data/z156_key.json; primary arm 'blind em'). Writes data/z156_sux_scaling.json."""
import os, json, math, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
K = json.load(open(ROOT + "/data/z156_key.json")); CS = K["grid"]["c"]
cells = json.load(open(ROOT + "/data/_scratch/z156_cells.json"))["cells"]; CE = json.load(open(ROOT + "/data/_scratch/z156_ceiling.json"))
X = ("recurring_occurrences", "kind_accuracy", "majority_kind", "balanced_accuracy", "concept_accuracy_nonplace", "majority_concept_nonplace")
mean = lambda L: (round(float(np.mean([x for x in L if x is not None])), 3) if any(x is not None for x in L) else None)
out = dict(test="Z156", key="data/z156_key.json (commit d34ea07, before any fit)", lore="data/lore/sumerian (frozen in d34ea07, unaudited)",
           script="analysis/co/z156.py", ceilings_c1=CE, arms={}); G = {}
for arm, model, FS in (("blind", "em", K["grid"]["f_em"]), ("blind", "anchors", K["grid"]["f_anchors"]), ("informed", "em", K["grid"]["f_em"])):
    T = collections.defaultdict(list)
    for r in cells:
        if r["arm"] == arm and r["model"] == model: T[(r["c"], r["f"])].append(r)
    M = {k: {x: mean([r[x] for r in R]) for x in X} for k, R in T.items()}; G[(arm, model)] = M
    g = lambda c, f, x: M[(c, f)][x]
    a = g(1.0, 0.1, "kind_accuracy") >= 0.8 and g(1.0, 0.1, "balanced_accuracy") >= 0.5
    b = all(all(g(CS[i + 1], f, "kind_accuracy") >= g(CS[i], f, "kind_accuracy") for i in range(len(CS) - 1)) for f in FS if f > 0)
    pts = sorted((math.log(g(c, 0.1, "recurring_occurrences")), c) for c in CS)
    LA = {x: round(float(np.interp(math.log(528), [p[0] for p in pts], [g(c, 0.1, x) for _, c in pts])), 3) for x in X[1:]}
    d = LA["balanced_accuracy"] >= 0.35 and LA["kind_accuracy"] >= LA["majority_kind"] and not LA["concept_accuracy_nonplace"] - LA["majority_concept_nonplace"] >= 0.1
    out["arms"][f"{arm} {model}"] = dict(grid_means={f"c={c} f={f}": M[(c, f)] for c in CS for f in FS},
        linear_a_placement=dict(occurrences=528, f=0.1, clamped=bool(math.log(528) < pts[0][0]), **LA), parts=dict(a=a, b=b, d=d), verdict="PASS" if a and b and d else "FAIL")
    print(arm, model, out["arms"][f"{arm} {model}"]["verdict"], dict(a=a, b=b, d=d), "LA", LA)
    for f in FS: print(f"   f={f}", [(c, g(c, f, "kind_accuracy"), g(c, f, "majority_kind"), g(c, f, "balanced_accuracy")) for c in CS])
out["informed_minus_blind_em_balanced"] = {f"c={c} f={f}": round(G[("informed", "em")][(c, f)]["balanced_accuracy"] - G[("blind", "em")][(c, f)]["balanced_accuracy"], 3) for c in CS for f in K["grid"]["f_em"]}
print("informed-blind balanced", out["informed_minus_blind_em_balanced"])
json.dump(out, open(ROOT + "/data/z156_sux_scaling.json", "w"), indent=1, ensure_ascii=False)
