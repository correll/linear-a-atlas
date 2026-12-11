"""Z142b (pre-registered in CLAUDE.md before running): replication with the stability threshold fixed at 0.5."""
import os, json, random, collections, numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
SEEDS = range(147, 157)
def test(rows, seed_key):
    sd = np.array([r[0] for r in rows]); S = np.array([r[1] for r in rows]); C = np.array([r[2] for r in rows])
    d = lambda S_: C[S_ >= .5].mean() - C[S_ < .5].mean()
    obs = d(S); rng = random.Random(1422); ge = 0
    for _ in range(10000):
        S2 = S.copy()
        for s in SEEDS:
            m = np.where(sd == s)[0]; v = list(S2[m]); rng.shuffle(v); S2[m] = v
        ge += d(S2) >= obs
    return dict(n=len(rows), stable=int((S >= .5).sum()), stable_accuracy=round(float(C[S >= .5].mean()), 3), unstable_accuracy=round(float(C[S < .5].mean()), 3),
                difference=round(float(obs), 3), p_val=(ge + 1) / 10001)
tab, wrd = [], []
for s in SEEDS:
    O = json.load(open(ROOT + f"/data/_scratch/z142_lb_out_{s}.json")); acc = collections.defaultdict(list)
    for v in O.values():
        tab.append((s, v["stability"], v["correctness"]))
        for w in v["words"]: acc[w["word"]].append((w["share"], w["modal"] == w["truth"]))
    wrd += [(s, float(np.mean([a for a, _ in L])), float(np.mean([b for _, b in L]))) for L in acc.values()]
out = dict(tablet_level=test(tab, 0), word_level=test(wrd, 0))
t = out["tablet_level"]; w = out["word_level"]
out["PASS"] = all(x["stable_accuracy"] >= .75 and x["difference"] >= .15 and x["p_val"] < .05 for x in (t, w))
json.dump(out, open(ROOT + "/data/z142b_stability.json", "w"), indent=1); print(json.dumps(out, indent=1))
