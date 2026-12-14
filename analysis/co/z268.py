"""Z268 (data/z268_key.json): final-sign siblings of -RE/-RU words vs other words, real vs synthetic Linear A."""
import os, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z265.py").read(); src = src[:src.index("real = count(LA)")]
g = {"__name__": "z265part"}; exec(compile(src, "z265_part", "exec"), g)
LA, synth = g["LA"], g["synth"]
def stat(words, detail=False):
    st = collections.defaultdict(set)
    for w in words: st[w[:-1]].add(w[-1])
    sr = so = nr = no = 0; alt = collections.Counter()
    for w in words:
        sib = st[w[:-1]] - {w[-1]}; r = w[-1] in ("RE", "RU")
        if r: nr += 1; sr += bool(sib)
        else: no += 1; so += bool(sib)
        if detail and r:
            for x in sib: alt[x] += 1
    return (sr, so, nr, no, alt) if detail else (sr, so, nr, no)
sr, so, nr, no, alt = stat(LA, True); rng = random.Random(268); S = [stat(synth(rng)) for _ in range(200)]
res = dict(real=dict(RE_RU_with_sibling=sr, RE_RU_words=nr, other_with_sibling=so, other_words=no, share_RE_RU=round(sr / nr, 3), share_other=round(so / no, 3)),
           synth=dict(RE_RU_with_sibling_mean=round(float(np.mean([s[0] for s in S])), 2), RE_RU_words_mean=round(float(np.mean([s[2] for s in S])), 1),
                      other_with_sibling_mean=round(float(np.mean([s[1] for s in S])), 2),
                      share_RE_RU_mean=round(float(np.mean([s[0] / s[2] for s in S if s[2]])), 3), share_other_mean=round(float(np.mean([s[1] / s[3] for s in S])), 3)),
           p_RE_RU=round((1 + sum(s[0] >= sr for s in S)) / 201, 4), p_other=round((1 + sum(s[1] >= so for s in S)) / 201, 4),
           p_RE_RU_share=round((1 + sum(s[0] / s[2] >= sr / nr for s in S if s[2])) / 201, 4),
           alternates_with=alt.most_common(15), RE_RU_words=sorted("-".join(w) for w in LA if w[-1] in ("RE", "RU")))
res["P1"] = dict(holds=res["p_RE_RU"] < 0.05)
json.dump(res, open(ROOT + "/data/z268_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps({k: v for k, v in res.items() if k != "RE_RU_words"}, indent=1, ensure_ascii=False))
