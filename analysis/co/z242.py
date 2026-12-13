"""Z242 (data/z242_key.json): word length and internal 2-sign echoes of the gold pin / ink cups."""
import os, json, collections, random, itertools
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z239.py").read(); src = src[:src.index("rng = random.Random(239)")]
g = {"__name__": "z239part"}; exec(compile(src, "z239_part", "exec"), g)
by, D, sg, GROUPS, pool, FORM, role, NONACC = g["by"], g["D"], g["sg"], g["GROUPS"], g["pool"], g["FORM"], g["role"], None
ins = GROUPS["all3"]; T = [o["w"] for d in ins for o in by[d]]
AT = sorted({o["w"] for o in D["occ"] if o["reg"] == "admin" and o["doc"] not in ins})
rng = random.Random(242); L = lambda ws: float(np.mean([len(sg(w)) for w in ws]))
null = [L(rng.sample(AT, len(T))) for _ in range(10000)]
fixed = sorted({o["w"] for d in FORM for o in by[d] if role(o["w"]) is not None})
cribs = json.load(open(ROOT + "/data/lore/known_words_z217.json"))["words"]
cp = [w for w, e in cribs.items() if e["concepts"] == ["person"]]   # code fix: the file stores concepts, not kind
res = dict(P1=dict(mean_len=round(L(T), 2), account_types_mean=round(float(np.mean(null)), 2), p_longer=float(np.mean([x >= L(T) for x in null])),
                   fixed_formula_mean=round(L(fixed), 2), known_persons_mean=round(L(cp), 2) if cp else None))
res["P1"]["holds"] = res["P1"]["p_longer"] < 0.05
bg = lambda w: {tuple(sg(w)[i:i + 2]) for i in range(len(sg(w)) - 1)}
def shared(texts):
    n = 0; ex = []
    for ws in texts:
        for a, b in itertools.combinations(ws, 2):
            c = bg(a) & bg(b)
            if c: n += 1; ex.append((a, b, ["-".join(x) for x in c]))
    return n, ex
tx = [[o["w"] for o in by[d]] for d in ins]; o2, ex = shared(tx)
nl = [shared([[rng.choice(pool[min(len(sg(w)), 8)]) for w in ws] for ws in tx])[0] for _ in range(10000)]
long_f = [[o["w"] for o in by[d]] for d in FORM if len(by[d]) >= 5]; of, exf = shared(long_f)
nf = [shared([[rng.choice(pool[min(len(sg(w)), 8)]) for w in ws] for ws in long_f])[0] for _ in range(2000)]
res["P2"] = dict(pairs_sharing=o2, null_mean=round(float(np.mean(nl)), 2), p=float(np.mean([x >= o2 for x in nl])), holds=float(np.mean([x >= o2 for x in nl])) < 0.05,
                 formula_long_texts=dict(pairs_sharing=of, null_mean=round(float(np.mean(nf)), 2), p=float(np.mean([x >= of for x in nf]))))
res["P3"] = dict(pin_cups=ex, formula=exf)
json.dump(res, open(ROOT + "/data/z242_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
