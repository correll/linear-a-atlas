"""Z197: replication of the Z195 tree gain. (a) Pylos split halves: 20 random halves of the tablets; full tree (W, A, R,
C) vs W only vs full minus C vs full minus R on each half. (b) Other archives without room lore: Thebes, Mycenae +
Tiryns: W+A+C vs W+A (does the goods-on-the-same-tablet layer earn its place?)."""
import os, sys, json, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z195 as T, z193 as Z
if __name__ == "__main__":
    occ, _ = B.build(("Pylos",)); rooms = Z.doc_rooms(); docs = sorted({o["doc"] for o in occ}); rng = random.Random(197); out = {"pylos_halves": []}
    for _ in range(20):
        h = set(rng.sample(docs, len(docs) // 2)); O = [o for o in occ if o["doc"] in h]
        r = {a: T.run(O, ls, rooms)["exact"] for a, ls in (("full", {"W", "A", "R", "C"}), ("W_only", {"W"}), ("minus_C", {"W", "A", "R"}), ("minus_R", {"W", "A", "C"}))}
        out["pylos_halves"].append(r); print(r, flush=True)
    H = out["pylos_halves"]
    out["pylos_summary"] = {k: round(float(np.mean([x["full"] > x[k] for x in H])), 2) for k in ("W_only", "minus_C", "minus_R")}
    out["pylos_summary"].update({k + "_ge": round(float(np.mean([x["full"] >= x[k] for x in H])), 2) for k in ("W_only", "minus_C", "minus_R")})
    for name, sites in (("Thebes", ("Thebes",)), ("Mycenae+Tiryns", ("Mycenae", "Tiryns"))):
        occ2, _ = B.build(sites)
        out[name] = {a: T.run(occ2, ls) for a, ls in (("W_A_C", {"W", "A", "C"}), ("W_A", {"W", "A"}), ("W_only", {"W"}))}; print(name, out[name], flush=True)
    print(out["pylos_summary"]); json.dump(out, open(B.ROOT + "/data/z197_tree_replication.json", "w"), indent=1)
