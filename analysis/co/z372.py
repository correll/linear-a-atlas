"""Z372 (key data/z372_key.json): how often are word classes told from chance on Linear B cut to Linear A's size, on the hand-made key as well as
on the wide key used for Fig. 2A? Same question and code as 'classes' in answer/answerability.py (four channels, five classes, best of 20 label
shuffles), the same 100 cuts for both keys, at one, two and four times Linear A's text. Writes data/z372_result.json. 'dry': key words per cut only."""
import os, sys, json, time, random, math
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; ONLY_SIZES = "dry" in sys.argv[1:]; src = open(ROOT + "/analysis/answer/answerability.py").read(); os.environ["Q"] = "classes"
ns = {"__name__": "x"}; exec(compile(src[:src.index("# ---- territory")], "answerability", "exec"), ns); KEYS = {"wide key": ns["SERIES_GOLD"], "hand-made key": {}}; N = 3 if ONLY_SIZES else 100; out = dict(test="Z372", draws=N, cells={}, chance=round(1 / 21, 4))
def wilson(k, n): z = 1.96; p = k / n; c = (p + z * z / 2 / n) / (1 + z * z / n); h = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / (1 + z * z / n); return [round(c - h, 3), round(c + h, 3)]
for f in (1, 2, 4):
    R = {k: [] for k in KEYS}; ns["rng"].seed(f"z372:{f}"); t = time.time()
    for _ in range(N):
        docs = ns["sample"](ns["LB"], f * ns["LA_TOK"])
        for k, g in KEYS.items(): ns["SERIES_GOLD"] = g; R[k].append(ns["q_classes"](docs))
    for k, v in R.items():
        if ONLY_SIZES: print(f, k, "key words", [x[1]["gold"] for x in v], "seconds", round(time.time() - t)); continue
        n = sum(o for o, _ in v); i = [x[1] for x in v if "bal" in x[1]]; out["cells"][f"{k} | {f}"] = dict(told_from_chance=n / N, ci95=wilson(n, N), key_words=round(float(np.mean([x[1]["gold"] for x in v])), 1), balanced=round(float(np.mean([x["bal"] for x in i])), 3), shuffled_max=round(float(np.mean([x["shuffled_max"] for x in i])), 3)); print(f, k, out["cells"][f"{k} | {f}"], flush=True)
if ONLY_SIZES: sys.exit()
h = out["cells"]["hand-made key | 1"]; out["verdict"] = "ANSWERABLE" if h["told_from_chance"] >= .8 else "ABOVE CHANCE, BELOW THE LINE" if h["ci95"][0] > 1 / 21 else "NOT TOLD FROM CHANCE"
out["predictions"] = dict(P1=out["cells"]["wide key | 1"]["told_from_chance"] >= .7, P2=h["told_from_chance"] < .5, P3=out["cells"]["hand-made key | 4"]["told_from_chance"] >= .8)
json.dump(out, open(ROOT + "/data/z372_result.json", "w"), indent=1); print(out["verdict"], out["predictions"])
