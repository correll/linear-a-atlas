"""Z153 scoring: seed means per (c, f), the four pre-registered parts (data/z153_lb_key.json pass_rule), Linear A
placement, plus the diagnostics run after the grid (labelled exploratory). Writes data/z153_lb_scaling.json."""
import os, json, math, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
K = json.load(open(ROOT + "/data/z153_lb_key.json")); cells = json.load(open(ROOT + "/data/_scratch/z153_cells.json"))["cells"]
avgc = json.load(open(ROOT + "/data/_scratch/z153_avg_cells.json"))
def mean(L): L = [x for x in L if x is not None]; return round(float(np.mean(L)), 3) if L else None
def table(C):
    T = collections.defaultdict(list)
    for r in C: T[(r["c"], r["f"])].append(r)
    return {f"c={c} f={f}": dict(c=c, f=f, **{k: mean([r[k] for r in R]) for k in ("recurring_occurrences", "held_out", "kind_accuracy",
            "majority_kind", "concept_accuracy", "majority_concept", "concept_accuracy_nonplace", "majority_concept_nonplace")})
            for (c, f), R in sorted(T.items())}
M = table(cells); g = lambda c, f, k: M[f"c={c} f={f}"][k]
CS, FS = K["grid"]["c"], K["grid"]["f"]
a = g(1.0, 0.1, "kind_accuracy") >= 0.8
b = all(all(g(CS[i + 1], f, "kind_accuracy") >= g(CS[i], f, "kind_accuracy") for i in range(len(CS) - 1)) for f in FS if f > 0)
cpart = all(abs(g(c, f, "concept_accuracy_nonplace") - g(c, f, "majority_concept_nonplace")) <= 0.1 for c in CS for f in (0.0, 0.1))
# Linear A placement: f = 0.1, interpolate in log occurrences between seed means
pts = sorted((math.log(g(c, 0.1, "recurring_occurrences")), c) for c in CS)
x = math.log(528)
def interp(k):
    xs = [p[0] for p in pts]; ys = [g(c, 0.1, k) for _, c in pts]
    return round(float(np.interp(x, xs, ys)), 3)
LA = {k: interp(k) for k in ("kind_accuracy", "majority_kind", "concept_accuracy_nonplace", "majority_concept_nonplace")}
d = (LA["kind_accuracy"] - LA["majority_kind"] >= 0.15) and not (LA["concept_accuracy_nonplace"] - LA["majority_concept_nonplace"] >= 0.1)
out = dict(test="Z153", key="data/z153_lb_key.json (commit ba04c51, before any fit)", script="analysis/co/z153_lb_scaling.py",
    grid_means=M, linear_a_placement=dict(occurrences=528, f=0.1, **LA, note="between the c = 0.1 (349) and c = 0.25 (1,283) seed means, linear in log occurrences"),
    parts=dict(a_kind_ge_0_8_full=a, b_monotone_in_c=b, c_concepts_near_majority_low_f=cpart, d_linear_a_kinds_readable_meanings_not=d),
    verdict="FAIL" if not (a and b and d) else "PASS",
    diagnostics_after_the_grid=dict(
        oracle="all 227 recurring key words given as lore (+1, then +5) and scored on themselves: kind accuracy 0.388 / 0.419; the fitted clusters do not follow kinds even when every answer is given (data/_scratch/z153_diag.py)",
        cause="emissions are summed over a word's uses; frequent words (pe-mo 173 uses, to-so 84, pu-ro 60) are decided by slot/series/number patterns, and the +1 lore term cannot move them; the five latent clusters form along tablet format, not kind",
        averaged_emissions_exploratory=table(avgc),
        averaged_note="post hoc, not pre-registered: averaging the evidence over a word's uses helps only with dense lore (f = 0.5: 0.49 vs majority 0.39 at c = 0.1); at f = 0.1 kind accuracy stays at or below the majority share"))
json.dump(out, open(ROOT + "/data/z153_lb_scaling.json", "w"), indent=1)
for k, v in M.items(): print(k, {kk: v[kk] for kk in ("recurring_occurrences", "kind_accuracy", "majority_kind", "concept_accuracy_nonplace", "majority_concept_nonplace")})
print("LA", LA); print("parts", out["parts"], out["verdict"])
