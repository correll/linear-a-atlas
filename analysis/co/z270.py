"""Z270 (data/z270_key.json): Kober pairs overall and by consonant series, 2+ sign types, vs own Markov null."""
import os, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z269.py").read(); src = src[:src.index("rng = random.Random(269)")]
g = {"__name__": "z269part"}; exec(compile(src, "z269_part", "exec"), g)
LA2, LB2, chain, synth, cons = g["LA2"], g["LB2"], g["chain"], g["synth"], g["cons"]
def stats(W):
    stem = collections.defaultdict(set)
    for w in W: stem[w[:-1]].add(w[-1])
    pairs = same = 0; ser = collections.Counter()
    for ends in stem.values():
        e = sorted(ends)
        for i in range(len(e)):
            for j in range(i + 1, len(e)):
                pairs += 1
                if cons(e[i]) == cons(e[j]): same += 1; ser[cons(e[i])] += 1
    return (same / pairs if pairs else 0.0), ser, pairs
def test(W, W2, rng, nsyn=100):
    ch = chain(W2); lens = [len(w) for w in W]; k, ser, n = stats(W); S = [stats(synth(ch, lens, len(W), rng)) for _ in range(nsyn)]
    allc = set(ser) | {c for s in S for c in s[1]}
    per = {c: dict(real=ser[c], synth=round(float(np.mean([s[1][c] for s in S])), 2), p=round((1 + sum(s[1][c] >= ser[c] for s in S)) / (1 + nsyn), 3)) for c in sorted(allc)}
    return dict(K=round(k, 3), K_synth=round(float(np.mean([s[0] for s in S])), 3), p=round((1 + sum(s[0] >= k for s in S)) / (1 + nsyn), 3), pairs=n, per_series=per)
rng = random.Random(270); LA = sorted(LA2); LB = sorted(LB2)
lb = [test(random.Random(2000 + i).sample(LB, len(LA)), LB2, rng) for i in range(20)]
la = test(LA, LA2, rng)
ser = sorted(set(c for x in lb for c in x["per_series"]) | set(la["per_series"]))
lbper = {c: dict(excess=round(float(np.mean([x["per_series"].get(c, {"real": 0, "synth": 0})["real"] - x["per_series"].get(c, {"real": 0, "synth": 0})["synth"] for x in lb])), 2),
                 pass_p05=sum(x["per_series"].get(c, {"p": 1})["p"] < 0.05 for x in lb)) for c in ser}
res = dict(n_types=len(LA), LB_pass=sum(x["p"] < 0.05 for x in lb), LB_K=round(float(np.mean([x["K"] for x in lb])), 3), LB_K_synth=round(float(np.mean([x["K_synth"] for x in lb])), 3),
           LB_pairs_mean=round(float(np.mean([x["pairs"] for x in lb])), 1), LB_per_series=lbper,
           LA=dict(K=la["K"], K_synth=la["K_synth"], p=la["p"], pairs=la["pairs"]),
           LA_per_series={c: dict(v, excess=round(v["real"] - v["synth"], 2)) for c, v in la["per_series"].items() if v["real"] or v["synth"] >= 0.5})
res["P1"] = dict(holds=res["LB_pass"] >= 15); res["P2"] = dict(holds=la["p"] < 0.05)
res["P3_alternating_series"] = [c for c, v in la["per_series"].items() if v["p"] < 0.01]
json.dump(res, open(ROOT + "/data/z270_result.json", "w"), indent=1); print(json.dumps(res, indent=1))
