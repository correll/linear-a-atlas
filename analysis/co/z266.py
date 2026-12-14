"""Z266 (data/z266_key.json): -RE/-RU share of the Knossos -o matches against synthetic Linear A."""
import os, json, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z265.py").read(); src = src[:src.index("real = count(LA)")]
g = {"__name__": "z265part"}; exec(compile(src, "z265_part", "exec"), g)
LA, forms, voc, synth = g["LA"], g["forms"], g["voc"], g["synth"]
def stat(words):
    R = O = 0; hits = []
    for s in words:
        F = forms(s)["last vowel -> o"]
        if F and F[0] in voc["KN"]:
            if s[-1] in ("RE", "RU"): R += 1
            else: O += 1
            hits.append("-".join(s))
    return R, O, hits
R, O, hits = stat(LA); rng = random.Random(266); S = [stat(synth(rng))[:2] for _ in range(200)]
pr = (1 + sum(r >= R for r, _ in S)) / 201; po = (1 + sum(o >= O for _, o in S)) / 201
sh = [r / (r + o) for r, o in S if r + o]
res = dict(real=dict(RE_RU=R, other=O, matches=hits), synth=dict(RE_RU_mean=round(float(np.mean([r for r, _ in S])), 2), other_mean=round(float(np.mean([o for _, o in S])), 2), share_RE_RU_mean=round(float(np.mean(sh)), 3)),
           p_RE_RU=round(pr, 4), p_other=round(po, 4), real_share=round(R / max(R + O, 1), 3),
           eligible_RE_RU=sum(1 for s in LA if s[-1] in ("RE", "RU")), eligible=sum(1 for s in LA if not s[-1].endswith("O")))
res["P1"] = dict(holds=pr < 0.01); res["P2"] = dict(holds=po > 0.05)
json.dump(res, open(ROOT + "/data/z266_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
