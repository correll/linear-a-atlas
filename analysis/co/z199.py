"""Z199: confirm Z198's post-hoc finding (writing summed over uses + abundance beats the averaged versions on Pylos
halves) on Knossos: 20 random halves (seed 199) and the full corpus; summed W+A vs averaged W+A vs averaged W only."""
import os, sys, json, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z195 as T, z198 as S
if __name__ == "__main__":
    occ, _ = B.build(("Knossos",)); docs = sorted({o["doc"] for o in occ}); rng = random.Random(199); H = []
    f = lambda O: {"sum_WA": S.run(O, {"W", "A"})["exact"], "mean_WA": T.run(O, {"W", "A"})["exact"], "mean_W": T.run(O, {"W"})["exact"]}
    out = {"full_corpus": f(occ)}; print(out, flush=True)
    for _ in range(20):
        h = set(rng.sample(docs, len(docs) // 2)); H.append(f([o for o in occ if o["doc"] in h]))
    out["halves"] = H; out["summary"] = {"sum_gt_mean_WA": round(float(np.mean([x["sum_WA"] > x["mean_WA"] for x in H])), 2), "sum_ge_mean_WA": round(float(np.mean([x["sum_WA"] >= x["mean_WA"] for x in H])), 2),
                                          "mean": {k: round(float(np.mean([x[k] for x in H])), 3) for k in H[0]}}
    print(out["summary"]); json.dump(out, open(B.ROOT + "/data/z199_knossos_sum_vs_mean.json", "w"), indent=1)
