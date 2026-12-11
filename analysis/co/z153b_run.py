"""Z153b (pre-registered in data/z153b_key.json, commit 0086a0a, before this ran): the Z153 grid with lore clamped
('clamp') or with emissions learned from lore words only ('anchors'). Writes data/_scratch/z153b_cells.json."""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z153_lb_scaling as Z
ROOT = Z.ROOT; K = json.load(open(ROOT + "/data/z153b_key.json")); G = K["grid"]; t0 = time.time()
# regression check: Z153's own cell is unchanged by the new code
old = [r for r in json.load(open(ROOT + "/data/_scratch/z153_cells.json"))["cells"] if (r["c"], r["seed"], r["f"]) == (1.0, 0, 0.1)][0]
assert abs(Z.cell(1.0, 0, 0.1)["kind_accuracy"] - old["kind_accuracy"]) < 1e-12, "Z153 cell changed"
cells = []
for mode in ("clamp", "anchors"):
    for c in G["c"]:
        for seed in G["seeds"]:
            for f in G["f"]:
                r = Z.cell(c, seed, f, mode=mode); cells.append(r)
                print(f"{mode:8s} c={c:<5} s={seed} f={f:<4} occ={r['recurring_occurrences']:5d} held={r['held_out']:4d} kind={r['kind_accuracy']:.3f} maj={r['majority_kind']:.3f} np={r['concept_accuracy_nonplace']} {time.time()-t0:.0f}s", flush=True)
json.dump(dict(key="data/z153b_key.json", cells=cells), open(ROOT + "/data/_scratch/z153b_cells.json", "w"), indent=1)
