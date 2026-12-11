"""Z153b scoring per variant with the pass rule of data/z153b_key.json. Writes data/z153b_lb_scaling.json."""
import os, json, math, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
K = json.load(open(ROOT + "/data/z153b_key.json")); cells = json.load(open(ROOT + "/data/_scratch/z153b_cells.json"))["cells"]
z153 = json.load(open(ROOT + "/data/z153_lb_scaling.json"))["grid_means"]
CS, FS = K["grid"]["c"], K["grid"]["f"]
def mean(L): L = [x for x in L if x is not None]; return round(float(np.mean(L)), 3) if L else None
out = dict(test="Z153b", key="data/z153b_key.json (commit 0086a0a, before any fit)", scripts=["analysis/co/z153b_run.py", "analysis/co/z153_lb_scaling.py (fit modes)"], variants={})
for mode in ("clamp", "anchors"):
    T = collections.defaultdict(list)
    for r in cells:
        if r["mode"] == mode: T[(r["c"], r["f"])].append(r)
    M = {(c, f): {k: mean([r[k] for r in R]) for k in ("recurring_occurrences", "kind_accuracy", "majority_kind", "concept_accuracy_nonplace", "majority_concept_nonplace")}
         for (c, f), R in T.items()}
    g = lambda c, f, k: M[(c, f)][k]
    a = g(1.0, 0.1, "kind_accuracy") >= 0.8
    b = all(all(g(CS[i + 1], f, "kind_accuracy") >= g(CS[i], f, "kind_accuracy") for i in range(len(CS) - 1)) for f in FS)
    cp = all(abs(g(c, 0.1, "concept_accuracy_nonplace") - g(c, 0.1, "majority_concept_nonplace")) <= 0.1 for c in CS)
    pts = sorted((math.log(g(c, 0.1, "recurring_occurrences")), c) for c in CS); x = math.log(528)
    LA = {k: round(float(np.interp(x, [p[0] for p in pts], [g(c, 0.1, k) for _, c in pts])), 3)
          for k in ("kind_accuracy", "majority_kind", "concept_accuracy_nonplace", "majority_concept_nonplace")}
    d = LA["kind_accuracy"] - LA["majority_kind"] >= 0.15 and not LA["concept_accuracy_nonplace"] - LA["majority_concept_nonplace"] >= 0.1
    margin = {f"c={c} f={f}": round(g(c, f, "kind_accuracy") - g(c, f, "majority_kind"), 3) for c in CS for f in FS}
    gain = {f"c={c} f={f}": round(g(c, f, "kind_accuracy") - z153[f"c={c} f={f}"]["kind_accuracy"], 3) for c in CS for f in FS}
    out["variants"][mode] = dict(grid_means={f"c={c} f={f}": M[(c, f)] for c in CS for f in FS}, linear_a_placement=dict(occurrences=528, f=0.1, **LA),
        parts=dict(a=a, b=b, c=cp, d=d), verdict="PASS" if (a and b and d) else "FAIL", kind_minus_majority=margin, kind_gain_over_z153=gain)
    print(mode, out["variants"][mode]["verdict"], dict(a=a, b=b, c=cp, d=d)); print("  LA", LA)
    for c in CS: print("  c", c, [(f, g(c, f, "kind_accuracy"), g(c, f, "majority_kind")) for f in FS])
json.dump(out, open(ROOT + "/data/z153b_lb_scaling.json", "w"), indent=1)
