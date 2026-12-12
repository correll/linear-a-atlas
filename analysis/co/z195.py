"""Z195: the full evidence tree with every layer dropped in turn. Layers (each a log likelihood ratio given the hidden
good, summed): W writing (Z162 rung 4: measure, sizes, sex marks), A abundance (rung 5 minus rung 4), R room finds
(Z193 strict; Pylos only), C goods on the same tablet (mean field: for each tablet, the goods currently assigned to the
OTHER signs on it; P(co-good linked to g) = 0.7 against the share of linked goods, linked = same family or a lore
'together' pair; two rounds of assign -> recompute C -> assign). Exact assignment as Z162. Arms: full, W only, and full
minus each of W, A, R, C. Sites: Pylos (all layers), Knossos (no R)."""
import os, sys, json, math, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L, z193 as Z
TOG = {tuple(sorted(p)) for p in B.TOG}
def linked(g, h): return g != h and (B.FAM.get(g) == B.FAM.get(h) or tuple(sorted((g, h))) in TOG)
def c_term(signs, names, occ, assigned):
    docs = collections.defaultdict(set)
    for o in occ: docs[o["doc"]].add(o["s"])
    by = collections.defaultdict(set)
    for o in occ: by[o["s"]].add(o["doc"])
    share = {g: sum(linked(g, h) for h in names) / (len(names) - 1) for g in names}
    T = np.zeros((len(signs), len(names)))
    for i, s in enumerate(signs):
        cos = [assigned[t] for d in by[s] for t in docs[d] if t != s and t in assigned]
        if not cos: continue
        for j, g in enumerate(names):
            T[i, j] = np.mean([math.log(0.7 / share[g]) if linked(g, h) else math.log(0.3 / (1 - share[g])) for h in cos])
    return T
def run(occ, layers, rooms=None):
    signs, names, W = L.unary(occ, L.rung_specs(4, occ)); _, _, W5 = L.unary(occ, L.rung_specs(5, occ)); A = W5 - W
    S = (W if "W" in layers else 0) + (A if "A" in layers else 0) + (Z.LAM * Z.room_term(signs, names, occ, rooms, "strict") if "R" in layers and rooms else 0)
    S = S + np.zeros((len(signs), len(names)))
    if "C" in layers:
        for _ in range(2):
            x = B.assign(S); assigned = {signs[i]: names[j] for i, j in zip(*np.nonzero(x))}
            S2 = S + c_term(signs, names, occ, assigned)
        S = S2
    ex, gr, m1 = L.scores(signs, names, S); per = B.evaluate(signs, names, S, B.assign(S), B.FAM)["per"]
    return dict(exact=ex, m1=round(m1, 3), right=sorted(c for c, v in per.items() if v and v[1] == c))
if __name__ == "__main__":
    out = {}
    for site in ("Pylos", "Knossos"):
        occ, _ = B.build((site,)); rooms = Z.doc_rooms() if site == "Pylos" else None
        full = {"W", "A", "R", "C"} if site == "Pylos" else {"W", "A", "C"}
        arms = {"full": full, "W_only": {"W"}, **{"minus_" + l: full - {l} for l in sorted(full)}}
        out[site] = {}
        for a, ls in arms.items():
            out[site][a] = run(occ, ls, rooms); print(site, a, out[site][a], flush=True)
    json.dump(out, open(B.ROOT + "/data/z195_tree_ablation.json", "w"), indent=1)
