"""Z198: the tree joined as a proper likelihood. Z193-Z197 averaged each layer over a sign's uses; a likelihood MULTIPLIES
over uses (sums logs), so a sign seen 36 times in the oil rooms carries 12 times the evidence of one seen 3 times there.
Here the per-use layers (writing W, rooms R, co-occurrence C) are summed over uses (mean x number of uses); abundance A
is per sign, unchanged. Arms as Z194 (presence + rooms) and Z195/Z197 (full vs writing only), Pylos full corpus, 20
halves (same seed as Z197), Thebes and Mycenae+Tiryns (no rooms)."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L, z193 as Z, z195 as T
def counts(signs, occ):
    c = collections.Counter(o["s"] for o in occ); return np.array([c[s] for s in signs], float)[:, None]
def run(occ, layers, rooms=None, presence=False):
    lv = 0 if presence else 4
    signs, names, W = L.unary(occ, L.rung_specs(lv, occ)); n = counts(signs, occ)
    S = np.zeros_like(W)
    if "W" in layers: S = S + W * n
    if "A" in layers: _, _, W4 = L.unary(occ, L.rung_specs(4, occ)); _, _, W5 = L.unary(occ, L.rung_specs(5, occ)); S = S + (W5 - W4)
    if "R" in layers and rooms: S = S + Z.room_term(signs, names, occ, rooms, "strict") * n
    if "C" in layers:
        S0 = S
        for _ in range(2):
            x = B.assign(S); assigned = {signs[i]: names[j] for i, j in zip(*np.nonzero(x))}; S = S0 + T.c_term(signs, names, occ, assigned) * n
    ex, gr, m1 = L.scores(signs, names, S); per = B.evaluate(signs, names, S, B.assign(S), B.FAM)["per"]
    return dict(exact=ex, m1=round(m1, 3), oil=(per.get("oil") or [None])[0], right=sorted(c for c, v in per.items() if v and v[1] == c))
if __name__ == "__main__":
    occ, _ = B.build(("Pylos",)); rooms = Z.doc_rooms(); out = {}
    out["presence"] = run(occ, {"W"}, presence=True); out["presence_rooms"] = run(occ, {"W", "R"}, rooms, presence=True)
    for a, ls in (("full", {"W", "A", "R", "C"}), ("W_only", {"W"}), ("W_A", {"W", "A"}), ("minus_R", {"W", "A", "C"}), ("minus_C", {"W", "A", "R"})):
        out[a] = run(occ, ls, rooms)
    for k, v in out.items(): print(k, v, flush=True)
    docs = sorted({o["doc"] for o in occ}); rng = random.Random(197); H = []
    for _ in range(20):
        h = set(rng.sample(docs, len(docs) // 2)); O = [o for o in occ if o["doc"] in h]
        H.append({a: run(O, ls, rooms)["exact"] for a, ls in (("full", {"W", "A", "R", "C"}), ("W_only", {"W"}), ("W_A", {"W", "A"}))})
    out["halves"] = H; out["halves_summary"] = {"full_gt_W_only": round(float(np.mean([x["full"] > x["W_only"] for x in H])), 2), "full_gt_W_A": round(float(np.mean([x["full"] > x["W_A"] for x in H])), 2),
                                                 "full_ge_W_A": round(float(np.mean([x["full"] >= x["W_A"] for x in H])), 2), "mean": {k: round(float(np.mean([x[k] for x in H])), 3) for k in H[0]}}
    print("halves", out["halves_summary"], flush=True)
    for name, sites in (("Thebes", ("Thebes",)), ("Mycenae+Tiryns", ("Mycenae", "Tiryns"))):
        o2, _ = B.build(sites); out[name] = {a: run(o2, ls) for a, ls in (("W_A_C", {"W", "A", "C"}), ("W_A", {"W", "A"}), ("W_only", {"W"}))}; print(name, {a: v["exact"] for a, v in out[name].items()}, flush=True)
    json.dump(out, open(B.ROOT + "/data/z198_summed_tree.json", "w"), indent=1)
