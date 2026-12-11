"""Z155 scoring (pass rule of data/z155_key.json; primary arm 'blind em'). Writes data/z155_lb_scaling.json."""
import os, json, math, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
cells = json.load(open(ROOT + "/data/_scratch/z155_cells.json"))["cells"]; CE = json.load(open(ROOT + "/data/_scratch/z155_ceiling.json"))
Z153E = json.load(open(ROOT + "/data/z153e_lb_scaling.json"))["models"]
CS = (0.1, 0.25, 0.5, 1.0); X = ("recurring_occurrences", "kind_accuracy", "majority_kind", "concept_accuracy_nonplace", "majority_concept_nonplace")
mean = lambda L: round(float(np.mean([x for x in L if x is not None])), 3)
out = dict(test="Z155", key="data/z155_key.json (commit 188c5f2, before any fit)", lore="data/lore/mycenaean (frozen at 54b7526, unaudited)",
           script="analysis/co/z155.py", ceilings_c1=CE, arms={})
G = {}
for arm, model, FS in (("blind", "em", (0.0, 0.1, 0.25, 0.5)), ("blind", "anchors", (0.1, 0.25, 0.5)), ("informed", "em", (0.0, 0.1, 0.25, 0.5))):
    T = collections.defaultdict(list)
    for r in cells:
        if r["arm"] == arm and r["model"] == model: T[(r["c"], r["f"])].append(r)
    M = {k: {x: mean([r[x] for r in R]) for x in X} for k, R in T.items()}; G[(arm, model)] = M
    g = lambda c, f, x: M[(c, f)][x]
    a = g(1.0, 0.1, "kind_accuracy") >= 0.8
    b = all(all(g(CS[i + 1], f, "kind_accuracy") >= g(CS[i], f, "kind_accuracy") for i in range(3)) for f in FS if f > 0)
    pts = sorted((math.log(g(c, 0.1, "recurring_occurrences")), c) for c in CS)
    LA = {x: round(float(np.interp(math.log(528), [p[0] for p in pts], [g(c, 0.1, x) for _, c in pts])), 3) for x in X[1:]}
    d = LA["kind_accuracy"] - LA["majority_kind"] >= 0.15 and not LA["concept_accuracy_nonplace"] - LA["majority_concept_nonplace"] >= 0.1
    ref = Z153E["em" if model == "em" else "anchors"]["grid_means"]
    out["arms"][f"{arm} {model}"] = dict(grid_means={f"c={c} f={f}": M[(c, f)] for c in CS for f in FS}, linear_a_placement=dict(occurrences=528, f=0.1, **LA),
        parts=dict(a=a, b=b, d=d), verdict="PASS" if a and b and d else "FAIL",
        minus_z153e={f"c={c} f={f}": round(g(c, f, "kind_accuracy") - ref[f"c={c} f={f}"]["kind_accuracy"], 3) for c in CS for f in FS})
    print(arm, model, out["arms"][f"{arm} {model}"]["verdict"], out["arms"][f"{arm} {model}"]["parts"], "LA", LA)
    print("  ", {f"{c}/{f}": (g(c, f, "kind_accuracy"), g(c, f, "majority_kind")) for c in CS for f in FS})
    print("  minus Z153e", out["arms"][f"{arm} {model}"]["minus_z153e"])
out["S2_informed_minus_blind_em"] = {f"c={c} f={f}": round(G[("informed", "em")][(c, f)]["kind_accuracy"] - G[("blind", "em")][(c, f)]["kind_accuracy"], 3) for c in CS for f in (0.0, 0.1, 0.25, 0.5)}
print("S2", out["S2_informed_minus_blind_em"])
json.dump(out, open(ROOT + "/data/z155_lb_scaling.json", "w"), indent=1)
