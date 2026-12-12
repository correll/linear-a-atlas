"""Z194: can the find-context layer stand in for a weak writing layer (the Linear A situation)? Pylos, as Z193, but the
sign layer is presence lore only (Z162 rung 0: every good equally likely to be written any way). Arms: presence only;
presence + rooms (strict, Z193 lore unchanged). Null: tablets' rooms shuffled (1,000). Reported: exact, and whether oil
is assigned its sign."""
import os, sys, json, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L, z193 as Z
def run(occ, rooms, with_rooms, level=0):
    signs, names, Sm = L.unary(occ, L.rung_specs(level, occ))
    if with_rooms: Sm = Sm + Z.LAM * Z.room_term(signs, names, occ, rooms, "strict")
    x = B.assign(Sm); per = B.evaluate(signs, names, Sm, x, B.FAM)["per"]
    return L.scores(signs, names, Sm)[0], per.get("oil")
if __name__ == "__main__":
    occ, _ = B.build(("Pylos",)); rooms = Z.doc_rooms(); rng = random.Random(194); out = {}
    for name, wr in (("presence", False), ("presence_rooms", True)):
        ex, oil = run(occ, rooms, wr); out[name] = dict(exact=ex, oil_sign=oil[0] if oil else None)
        if wr:
            keys = list(rooms); vals = list(rooms.values()); null = []
            for _ in range(1000):
                rng.shuffle(vals); e2, o2 = run(occ, dict(zip(keys, vals)), True); null.append((e2, bool(o2 and o2[1] == "oil")))
            out[name].update(null_exact_q95=round(float(np.quantile([a for a, _ in null], .95)), 3), null_exact_mean=round(float(np.mean([a for a, _ in null])), 3),
                             p_exact=(sum(a >= ex for a, _ in null) + 1) / 1001, null_oil_right_share=round(float(np.mean([b for _, b in null])), 3))
        print(name, out[name], flush=True)
    json.dump(out, open(B.ROOT + "/data/z194_rooms_vs_presence.json", "w"), indent=1)
