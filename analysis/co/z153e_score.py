"""Z153e scoring (pass rule of data/z153e_key.json; primary model 'em'). Writes data/z153e_lb_scaling.json."""
import os, json, math, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
cells = json.load(open(ROOT + "/data/_scratch/z153e_cells.json"))["cells"]; CE = json.load(open(ROOT + "/data/_scratch/z153e_ceiling.json"))
ref = {"em": json.load(open(ROOT + "/data/z153_lb_scaling.json"))["grid_means"], "anchors": json.load(open(ROOT + "/data/z153b_lb_scaling.json"))["variants"]["anchors"]["grid_means"]}
CS = (0.1, 0.25, 0.5, 1.0); mean = lambda L: round(float(np.mean([x for x in L if x is not None])), 3)
out = dict(test="Z153e", key="data/z153e_key.json (commit 62874ed, before any fit)", script="analysis/co/z153e.py", ceilings_c1=CE, models={})
for model, FS in (("em", (0.0, 0.1, 0.25, 0.5)), ("anchors", (0.1, 0.25, 0.5))):
    T = collections.defaultdict(list)
    for r in cells:
        if r["model"] == model: T[(r["c"], r["f"])].append(r)
    M = {k: {x: mean([r[x] for r in R]) for x in ("recurring_occurrences", "kind_accuracy", "majority_kind", "concept_accuracy_nonplace", "majority_concept_nonplace")} for k, R in T.items()}
    g = lambda c, f, x: M[(c, f)][x]
    a = g(1.0, 0.1, "kind_accuracy") >= 0.8
    b = all(all(g(CS[i + 1], f, "kind_accuracy") >= g(CS[i], f, "kind_accuracy") for i in range(3)) for f in FS if f > 0)
    pts = sorted((math.log(g(c, 0.1, "recurring_occurrences")), c) for c in CS)
    LA = {x: round(float(np.interp(math.log(528), [p[0] for p in pts], [g(c, 0.1, x) for _, c in pts])), 3) for x in ("kind_accuracy", "majority_kind", "concept_accuracy_nonplace", "majority_concept_nonplace")}
    d = LA["kind_accuracy"] - LA["majority_kind"] >= 0.15 and not LA["concept_accuracy_nonplace"] - LA["majority_concept_nonplace"] >= 0.1
    gain = {f"c={c} f={f}": round(g(c, f, "kind_accuracy") - ref[model][f"c={c} f={f}"]["kind_accuracy"], 3) for c in CS for f in FS}
    out["models"][model] = dict(grid_means={f"c={c} f={f}": M[(c, f)] for c in CS for f in FS}, linear_a_placement=dict(occurrences=528, f=0.1, **LA),
                                parts=dict(a=a, b=b, d=d), verdict="PASS" if a and b and d else "FAIL",
                                gain_from_class_lore=gain, reference="em: Z153; anchors: Z153b anchors-only")
    print(model, out["models"][model]["verdict"], out["models"][model]["parts"], "LA", LA); print("  gain", gain)
json.dump(out, open(ROOT + "/data/z153e_lb_scaling.json", "w"), indent=1)
