"""Z205: is the hand lore's win in Z202 leakage? Key: data/z205_key.json."""
import os, sys, json, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z201 as Z, z202 as Y
def js(p, q):
    p = p / p.sum(); q = q / q.sum(); m = (p + q) / 2
    kl = lambda a, b: float(np.sum(a * np.log2(a / b)))
    return (kl(p, m) + kl(q, m)) / 2
def ev(occ, T, names):
    s, S = Y.score(occ, T, names); return round(Z.logscore(s, names, S), 3), Y.tie_exact(s, names, S, k=50)
if __name__ == "__main__":
    names = sorted(B.PRES); Lo = Y.lore_tables(); kn, _ = B.build(("Knossos",)); py, _ = B.build(("Pylos",))
    CK, CP, CB = Y.counted(kn), Y.counted(py), Y.counted(kn + py); DK, DP, DB = Y.data_tables(CK), Y.data_tables(CP), Y.data_tables(CB)
    goods = [c for c in names if CK[c]["n"] >= 5 and CP[c]["n"] >= 5]
    dist = {}
    for tab in ("pm", "ps"):
        dist[tab] = {pair: round(float(np.mean([js(A[c][tab], Bt[c][tab]) for c in goods])), 3) for pair, A, Bt in
                     (("lore_knossos", Lo, DK), ("lore_pylos", Lo, DP), ("lore_pooled", Lo, DB), ("knossos_pylos", DK, DP))}
    out = dict(goods_compared=goods, js=dist); print(out, flush=True)
    rng = random.Random(205)
    for name, occ, other in (("Pylos", py, DK), ("Knossos", kn, DP)):
        r = dict(lore=ev(occ, Lo, names), other_palace=ev(occ, other, names), pooled_leak=ev(occ, DB, names))
        docs = sorted({o["doc"] for o in occ}); H = []
        for _ in range(20):
            a = set(rng.sample(docs, len(docs) // 2)); A = [o for o in occ if o["doc"] in a]; Bo = [o for o in occ if o["doc"] not in a]
            H.append((ev(Bo, Lo, names), ev(Bo, Y.data_tables(Y.counted(A)), names)))
        r["halves_lore"] = [round(float(np.mean([h[0][k] for h in H])), 3) for k in (0, 1)]
        r["halves_same_palace_counts"] = [round(float(np.mean([h[1][k] for h in H])), 3) for k in (0, 1)]
        r["halves_counts_beat_lore_logscore"] = round(float(np.mean([h[1][0] > h[0][0] for h in H])), 2)
        out[name] = r; print(name, r, flush=True)
    j = dist; leak_js = all(j[t]["lore_pooled"] < j[t]["knossos_pylos"] for t in ("pm", "ps"))
    leak_score = all(abs(out[s]["pooled_leak"][0] - out[s]["lore"][0]) <= 0.3 for s in ("Pylos", "Knossos"))
    held = all(out[s]["halves_same_palace_counts"][0] > out[s]["halves_lore"][0] for s in ("Pylos", "Knossos"))
    out["verdict"] = dict(js_lore_closer_to_pooled=leak_js, pooled_within_0_3=leak_score, heldout_counts_beat_lore=held,
                          leakage="HOLDS" if leak_js and leak_score and held else "PARTLY" if leak_js or leak_score else "NO")
    print(out["verdict"]); json.dump(out, open(B.ROOT + "/data/z205_lore_leakage.json", "w"), indent=1)
