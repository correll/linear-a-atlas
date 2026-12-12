"""Z211: lore ladder on Linear A's known goods by log score (rho 0.2, no abundance). Key: data/z211_key.json."""
import os, sys, json, copy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z164 as A, z209 as Y, z210 as P
if __name__ == "__main__":
    la = A.build(); out = {}
    full = Y.lore_tables()
    flat = {c: dict(pm=np.ones(2) / 2, ps=np.ones(len(B.SIZES)) / len(B.SIZES), q=0.3) for c in Y.NAMES}
    r1 = {c: dict(pm=full[c]["pm"], ps=np.ones(len(B.SIZES)) / len(B.SIZES), q=0.3) for c in Y.NAMES}
    r2 = {c: dict(pm=full[c]["pm"], ps=np.ones(len(B.SIZES)) / len(B.SIZES), q=full[c]["q"]) for c in Y.NAMES}
    for name, T in (("rung0_flat", flat), ("rung1_measured", r1), ("rung2_plus_sex", r2), ("rung3_plus_sizes", full)):
        out[name] = Y.evaluate(la, T); print(name, out[name], flush=True)
    g = lambda k: out[k]["logscore"] - out["rung0_flat"]["logscore"]
    out["share_of_gain_rung2"] = round(g("rung2_plus_sex") / g("rung3_plus_sizes"), 3) if g("rung3_plus_sizes") else None
    out["verdict"] = "GENERAL KNOWLEDGE CARRIES IT" if out["share_of_gain_rung2"] is not None and out["share_of_gain_rung2"] >= 0.75 else "FAILS"
    print(out["share_of_gain_rung2"], out["verdict"]); json.dump(out, open(B.ROOT + "/data/z211_la_lore_ladder.json", "w"), indent=1)
