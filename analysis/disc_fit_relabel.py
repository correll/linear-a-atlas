"""Second control for disc_fit_all.py: keep the Disc text exactly (same words, same repeats, same 115 distinct
pairs) but give its signs a random relabelling, so the 14 shape-matched values land on other signs; then fit the
free values by the same search. Tests whether placing the shape-matched values on the signs Davis chose matters."""
import json, random, sys, os
import disc_fit_all as D
if __name__ == "__main__":
    N = int(sys.argv[1]); signs = sorted({s for w in D.WORDS for s in w}); res = []
    for i in range(N):
        rng = random.Random(50_000 + i); perm = signs[:]; rng.shuffle(perm); R = dict(zip(signs, perm))
        W = [[R[s] for s in w] for w in D.WORDS]; h, k, _ = D.fit(W, 50_000 + i, restarts=2); res.append(h / k)
        if i % 20 == 0: print(i, h, k, flush=True)
    json.dump(dict(runs=N, shares=[round(x, 4) for x in res]), open(os.environ.get("OUT2", D.ROOT + "/data/disc_fit_relabel.json"), "w"))
    print("mean", sum(res) / N, "max", max(res))
