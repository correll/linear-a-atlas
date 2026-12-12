"""Z193: the owner's evidence tree, first two layers joined, on Pylos (known answer). Layer 1 (sign): hand Mycenaean lore
on how each good is written (Z162 rung 5: measure, sizes, sex marks, abundance). Layer 2 (find context): the room each
tablet was found in -> what was excavated there (data/lore/mycenaean/pylos_rooms.json) -> which family of goods the
room implies. Joined as conditionally independent evidence given the good: score(sign, good) = unary + LAM * mean over
the sign's occurrences of log[P(family(good) | room) / P(family)] (uniform family base rate; rooms without goods-specific
finds add 0). Exact assignment as Z162. Arms: unary only; + rooms (strict); + rooms (inclusive). Null: tablets' rooms
shuffled among all Pylos tablets (1,000 draws), same lore."""
import os, sys, re, json, random, collections, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L
LAM = 1.0
RL = json.load(open(B.ROOT + "/data/lore/mycenaean/pylos_rooms.json")); FAMS = RL["families"]
def room_of(f):
    m = re.search(r"Room (\d+)", f or ""); return "Room " + m.group(1) if m and "+" not in (f or "") else None
def doc_rooms():
    import aegean
    return {"Pylos:" + str(d.meta.name): room_of(d.meta.findspot) for d in aegean.load("damos") if d.meta.site == "Pylos" and d.meta.support == "tablet"}
def room_term(signs, names, occ, rooms, arm):
    R = {r: v["family"] for r, v in RL["rooms"].items() if v["arm"] == "strict" or arm == "inclusive"}
    by = collections.defaultdict(list)
    for o in occ: by[o["s"]].append(o)
    T = np.zeros((len(signs), len(names)))
    for j, c in enumerate(names):
        F = B.FAM[c]
        for i, s in enumerate(signs):
            v = [math.log((0.05 / len(FAMS) + 0.95 * R[rooms.get(o["doc"])].get(F, 0.0)) * len(FAMS)) if rooms.get(o["doc"]) in R else 0.0 for o in by[s]]
            T[i, j] = np.mean(v)
    return T
def run(occ, rooms, arm):
    specs = L.rung_specs(5, occ); signs, names, Sm = L.unary(occ, specs)
    if arm == "unary": return L.scores(signs, names, Sm), signs, names, Sm
    S2 = Sm + LAM * room_term(signs, names, occ, rooms, arm); return L.scores(signs, names, S2), signs, names, S2
if __name__ == "__main__":
    occ, _ = B.build(("Pylos",)); rooms = doc_rooms(); rng = random.Random(193); out = {}
    out["tablets_in_informative_rooms"] = {a: sum(1 for d, r in rooms.items() if r in RL["rooms"] and (RL["rooms"][r]["arm"] == "strict" or a == "inclusive")) for a in ("strict", "inclusive")}
    for arm in ("unary", "strict", "inclusive"):
        (ex, gr, m1), signs, names, S = run(occ, rooms, arm); x = B.assign(S)
        per = B.evaluate(signs, names, S, x, B.FAM)["per"]
        out[arm] = dict(exact=ex, greedy=gr, m1=round(m1, 3), right=sorted(c for c, v in per.items() if v and v[1] == c))
        if arm != "unary":
            keys = list(rooms); vals = list(rooms.values()); null = []
            for _ in range(1000):
                rng.shuffle(vals); (e2, g2, m2), *_ = run(occ, dict(zip(keys, vals)), arm); null.append((e2, m2))
            out[arm]["null_exact_mean"] = round(float(np.mean([a for a, _ in null])), 3); out[arm]["null_exact_q95"] = round(float(np.quantile([a for a, _ in null], .95)), 3)
            out[arm]["p_exact"] = (sum(a >= ex for a, _ in null) + 1) / 1001; out[arm]["null_m1_q95"] = round(float(np.quantile([b for _, b in null], .95)), 3)
        print(arm, out[arm], flush=True)
    json.dump(out, open(B.ROOT + "/data/z193_pylos_rooms.json", "w"), indent=1)
