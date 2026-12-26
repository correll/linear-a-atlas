"""Z394 (data/z394_key.json): the weak clues added up. Names (Z392) and vessel words (Z393) are independent, so their p values
are combined per language family (best member, corrected for the number of members; Fisher's product). Known answer: Linear B
(Pylos persons with random fives of the 14 vessel names). Also challenges the two nearest misses of Z392 and Z393.
Writes data/z394_result.json."""
import os, sys, json, math, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path[:0] = [ROOT + "/analysis/co", ROOT + "/analysis/net"]
J = lambda f: json.load(open(f"{ROOT}/data/{f}_result.json"))
A, V = J("z392"), J("z393")
FAM = {"Greek": (["Greek"], ["Greek"]),
       "Semitic": (["Ugarit archives (Semitic, Hurrian)", "Neo-Assyrian archives", "Late Babylonian", "Hebrew"], ["Akkadian", "Hebrew", "Aramaic"]),
       "Anatolian": (["Hittite archives (Luwian, Hittite, Hurrian)"], ["Hittite", "Luwian, Lycian, Lydian, Palaic"]),
       "Sumerian": (["Sumerian"], ["Sumerian"])}
best = lambda t, ks: min(1.0, len(ks) * min(t[k]["p"] for k in ks))
def comb(names, ves):
    o = {}
    for f, (a, b) in FAM.items():
        q = best(names, a) * best(ves, b); o[f] = round(min(1.0, q * (1 - math.log(q))), 5)
    return dict(sorted(o.items(), key=lambda x: x[1]))
if __name__ == "__main__":
    import z393 as v
    rng = np.random.default_rng(394); r = random.Random(394); n = len(FAM); PY = A["known_answers"]["Pylos persons (Linear B)"]["table"]
    vv = {k: np.array([e[1] for e in v.R[k]]) for k in v.R}; D = {k: v.dm(v.z.LB, k) for k in v.R}
    win = dict.fromkeys(FAM, 0); ND = 100
    for _ in range(ND):
        rows = r.sample(range(len(v.z.LB)), 5); c = comb(PY, {k: v.test(D[k], vv[k], rows, rng, 300) for k in v.R})
        for f in FAM: win[f] += c[f] < .05 / n
    res = {"test": "Z394", "linear_b": {"all 14 vessel names": comb(PY, V["known_answer"]), "share of 100 draws of five with p < 0.05/4": {f: w / ND for f, w in win.items()}}}
    w = max(x for f, x in win.items() if f != "Greek") / ND; res["gate"] = "PASS" if win["Greek"] / ND >= .8 and w <= .05 else "FAIL"
    res["linear_a"] = comb(A["linear_a_account_words"], V["linear_a_HT31"]); res["supported"] = [f for f, p in res["linear_a"].items() if p < .05 / n]
    # challenge 1: Akkadian vessel names, one word left out at a time
    W = v.z.LA; DA = v.dm(W, "Akkadian"); a = vv["Akkadian"]
    res["akkadian_vessels_without"] = {W[i]: v.test(DA, a, [j for j in range(5) if j != i], rng, 5000)["p"] for i in range(5)}
    import z387
    # challenge 2: Sumerian names: which Linear A words are shared, and with how many other lists
    import z392 as m
    res["sumerian_shared"] = {"-".join("".join(s) for s in t): sum(z387.whole(t) in m.SETS[k] for k in m.SETS if k != "Sumerian") for t in z387.LAW if z387.whole(t) in m.SETS["Sumerian"]}
    q3 = [t for t in z387.LAW if len(t) > 3]; res["sumerian_names_4plus_signs"] = {k: x for k, x in m.test(q3, 1, 500).items() if k == "Sumerian"}
    print(json.dumps(res, indent=1, ensure_ascii=False)); json.dump(res, open(ROOT + "/data/z394_result.json", "w"), indent=1, ensure_ascii=False)
