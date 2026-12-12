"""Z159: does lore narrow the candidates? Top-3 lists instead of one-to-one readings, with Linear A-like observables.
Builds on z158 (same corpus, lore, gold). obs='la': the measure class is reduced to measured (any measure sign) vs counted,
because Linear A writes fractions but has no separate dry / liquid / weight units; size and sex marks are kept.
M1 good -> signs: the true sign among the 3 best-scored signs of that good. M2 sign -> goods: the true good among the 3
best-scored goods of that sign; 'present' = lore goods only, 'with_absent' = lore goods + absent look-alikes (the owner's
'if there is no oil, then not'). Controls: lore permuted among present goods. Usage: z159.py run"""
import os, sys, json, math, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B
def la_spec(spec):
    m = spec["measured"]; cnt = m.get("count", 0.0)
    return dict(spec, measured={"measured": 1 - cnt, "count": cnt})
def la_occ(occ): return [dict(o, meas="count" if o["meas"] == "count" else "measured") for o in occ]
def unary(occ, concepts, obs, use_abund=True):
    if obs == "la":
        keep = B.MEAS; B.MEAS = ["measured", "count"]
        try: return B.unary(la_occ(occ), {c: la_spec(v) for c, v in concepts.items()}, use_abund)
        finally: B.MEAS = keep
    return B.unary(occ, concepts, use_abund)
def metrics(signs, names, Sm, k=3):
    avail = [c for c in names if c in B.PRES and any(B.gold_of(s) == c for s in signs)]
    m1 = np.mean([any(B.gold_of(signs[i]) == c for i in np.argsort(-Sm[:, names.index(c)])[:k]) for c in avail]) if avail else np.nan
    rows = [i for i, s in enumerate(signs) if B.gold_of(s) in B.PRES and B.gold_of(s) in names]
    m2 = np.mean([B.gold_of(signs[i]) in [names[j] for j in np.argsort(-Sm[i])[:k]] for i in rows]) if rows else np.nan
    return float(m1), float(m2), len(avail), len(rows)
def cell(occ, obs, rng=None, shuffle=False):
    C = B.PRES
    if shuffle:
        keys = sorted(B.PRES); specs = [B.PRES[k] for k in keys]; rng.shuffle(specs); C = {k: dict(s, family=B.PRES[k]["family"]) for k, s in zip(keys, specs)}
    s, n, Sm = unary(occ, C, obs); m1, m2, na, nr = metrics(s, n, Sm)
    out = dict(m1=m1, m2_present=m2, n_goods=na, n_signs=nr)
    if not shuffle:
        s2, n2, Sm2 = unary(occ, {**B.PRES, **B.ABS}, obs, use_abund=False); out["m2_with_absent"] = metrics(s2, n2, Sm2)[1]
        s3, n3, Sm3 = unary(occ, B.PRES, obs, use_abund=False); out["m2_present_noabund"] = metrics(s3, n3, Sm3)[1]
    return out
if __name__ == "__main__":
    occ, ctx = B.build(); res = []
    for site in ("Pylos", "Knossos"):
        O = [o for o in occ if o["site"] == site]; docs = sorted({o["doc"] for o in O})
        for n in (None, 250):
            for seed in ([0] if n is None else range(5)):
                rng = random.Random(11 * (n or 0) + seed); keep = set(docs) if n is None else set(rng.sample(docs, n)); Os = [o for o in O if o["doc"] in keep]
                for obs in ("full", "la"):
                    r = cell(Os, obs); sh = [cell(Os, obs, rng, True) for _ in range(100)]
                    r.update(site=site, size=n or len(docs), seed=seed, obs=obs,
                             sh_m1_mean=float(np.mean([x["m1"] for x in sh])), sh_m1_q95=float(np.quantile([x["m1"] for x in sh], .95)),
                             sh_m2_mean=float(np.mean([x["m2_present"] for x in sh])), sh_m2_q95=float(np.quantile([x["m2_present"] for x in sh], .95)))
                    res.append(r); print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
    json.dump(res, open(os.environ.get("Z159_OUT", B.ROOT + "/data/_scratch/z159.json"), "w"), indent=1)
