"""Z153d scoring (pass rule of data/z153d_key.json; prespecified model = averaged + all four features). Writes data/z153d_lb_scaling.json."""
import os, json, math, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
cells = json.load(open(ROOT + "/data/_scratch/z153d_cells.json"))["cells"]; CE = json.load(open(ROOT + "/data/_scratch/z153d_ceiling.json"))
zc = json.load(open(ROOT + "/data/z153c_lb_scaling.json"))["grid_means"]
CS, FS = (0.1, 0.25, 0.5, 1.0), (0.1, 0.25, 0.5)
mean = lambda L: round(float(np.mean([x for x in L if x is not None])), 3)
out = dict(test="Z153d", key="data/z153d_key.json (commit 9ab59e0, before any fit)", script="analysis/co/z153d.py", ceiling_leave_one_out_c1=CE, models={})
for avg in (True, False):
    T = collections.defaultdict(list)
    for r in cells:
        if r["avg"] == avg: T[(r["c"], r["f"])].append(r)
    M = {k: {x: mean([r[x] for r in R]) for x in ("recurring_occurrences", "kind_accuracy", "majority_kind", "concept_accuracy_nonplace", "majority_concept_nonplace")} for k, R in T.items()}
    g = lambda c, f, x: M[(c, f)][x]
    a = g(1.0, 0.1, "kind_accuracy") >= 0.8
    b = all(all(g(CS[i + 1], f, "kind_accuracy") >= g(CS[i], f, "kind_accuracy") for i in range(3)) for f in FS)
    pts = sorted((math.log(g(c, 0.1, "recurring_occurrences")), c) for c in CS)
    LA = {x: round(float(np.interp(math.log(528), [p[0] for p in pts], [g(c, 0.1, x) for _, c in pts])), 3) for x in ("kind_accuracy", "majority_kind", "concept_accuracy_nonplace", "majority_concept_nonplace")}
    d = LA["kind_accuracy"] - LA["majority_kind"] >= 0.15 and not LA["concept_accuracy_nonplace"] - LA["majority_concept_nonplace"] >= 0.1
    name = "averaged+all (prespecified)" if avg else "summed+all (secondary)"
    out["models"][name] = dict(grid_means={f"c={c} f={f}": M[(c, f)] for c in CS for f in FS}, linear_a_placement=dict(occurrences=528, f=0.1, **LA),
        parts=dict(a=a, b=b, d=d), verdict="PASS" if a and b and d else "FAIL",
        gain_over_z153c={f"c={c} f={f}": round(g(c, f, "kind_accuracy") - zc[f"c={c} f={f}"]["kind_accuracy"], 3) for c in CS for f in FS})
    print(name, out["models"][name]["verdict"], out["models"][name]["parts"], "LA", LA)
    for c in CS: print("  ", c, [(f, g(c, f, "kind_accuracy"), g(c, f, "majority_kind")) for f in FS])
json.dump(out, open(ROOT + "/data/z153d_lb_scaling.json", "w"), indent=1)
