"""Z374 (key data/z374_key.json): the kind of a commodity sign (crop, animal, people) from the statements about the society and from a rule that uses
only sex marks and fractions, on equal terms: both choose among the same three kinds. Z168 and Z173 let the statements also answer with a metal, a
cloth or a vessel, which the rule cannot. Linear A: the signs of known kind. Linear B: cuts of 250 tablets a site, signs of these three kinds only,
with the observations Linear A has. Writes data/z374_result.json. 'dry': numbers of signs only."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L2, z159 as Z9, z164 as A, z165 as K, z166 as LA, z168 as ZA, z173 as ZB
ONLY_SIZES = "dry" in sys.argv[1:]; DRAWS = 200; THREE = ("crop", "animal", "people")
def pick(scores, kinds, limited):
    J = [j for j, k in enumerate(kinds) if k in THREE or not limited]; return kinds[J[int(np.argmax(np.asarray(scores)[J]))]]
def linear_a():
    occ = A.build(); s, n, Sm = LA.unary(occ, LA.specs(3)); S = K.shrink(s, Sm, occ, 20); s = list(s); signs = set(s); kinds = [ZA.KIND.get(A.LORE[g]["family"], "other") for g in n]
    known = {x: ZA.KIND[A.LORE[g]["family"]] for x, g in sorted(A.GOLD.items()) if x in signs}; rule = ZA.rule_kinds(occ)
    return {x: dict(kind=k, statements=pick(S[s.index(x)], kinds, False), statements_three_kinds=pick(S[s.index(x)], kinds, True), rule=rule[x]) for x, k in known.items()}
def linear_b(site, OCC):
    O = [o for o in OCC if o["site"] == site]; docs = sorted({o["doc"] for o in O}); rows = []
    for seed in range(DRAWS):
        keep = set(random.Random(f"374/{site}/{seed}").sample(docs, 250)); Os = [o for o in O if o["doc"] in keep]; on = collections.defaultdict(set)
        for o in Os: on[o["s"]].add(o["doc"])
        known = {x: ZB.KIND[B.PRES[B.gold_of(x)]["family"]] for x in sorted(on) if len(on[x]) >= 2 and B.gold_of(x) in B.PRES}; known = {x: k for x, k in known.items() if k in THREE}
        if ONLY_SIZES: rows.append(len(known)); continue
        m = B.MEAS; B.MEAS = ["measured", "count"]
        try: s, n, Sm = L2.unary(Z9.la_occ(Os), {c: Z9.la_spec(v) for c, v in L2.rung_specs(5, Os).items()})
        finally: B.MEAS = m
        s = list(s); kinds = [ZB.KIND[B.PRES[g]["family"]] for g in n]; rule = ZB.rule_kinds(Os, "la"); f = lambda p: float(np.mean([p(x) == k for x, k in known.items()]))
        rows.append((len(known), f(lambda x: pick(Sm[s.index(x)], kinds, False)), f(lambda x: pick(Sm[s.index(x)], kinds, True)), f(lambda x: rule.get(x)), f(lambda x: "crop")))
    return rows
if __name__ == "__main__":
    OCC, _ = B.build(); T = linear_a() if not ONLY_SIZES else None; R = {x: linear_b(x, OCC) for x in ("Pylos", "Knossos")}
    if ONLY_SIZES: print({k: (min(v), float(np.median(v)), max(v)) for k, v in R.items()}); sys.exit()
    out = dict(test="Z374", linear_a=dict(signs=len(T), statements=sum(v["statements"] == v["kind"] for v in T.values()), statements_three_kinds=sum(v["statements_three_kinds"] == v["kind"] for v in T.values()), rule=sum(v["rule"] == v["kind"] for v in T.values()), always_crop=sum(v["kind"] == "crop" for v in T.values()), by_sign=T), linear_b={})
    for k, v in R.items():
        a = np.array(v); d = a[:, 2] - a[:, 3]; out["linear_b"][k] = dict(draws=len(v), signs=round(float(a[:, 0].mean()), 1), statements=round(float(a[:, 1].mean()), 3), statements_three_kinds=round(float(a[:, 2].mean()), 3), rule=round(float(a[:, 3].mean()), 3), always_crop=round(float(a[:, 4].mean()), 3), statements_minus_rule=round(float(d.mean()), 3), middle_95_of_draws=[round(float(q), 3) for q in np.quantile(d, [.025, .975])])
    g = [v["statements_minus_rule"] for v in out["linear_b"].values()]; out["verdict"] = "RULE BETTER" if max(g) <= -.05 else "STATEMENTS BETTER" if min(g) >= .05 else "NO CLEAR DIFFERENCE"
    out["predictions"] = dict(P1=all(v["statements_three_kinds"] > v["statements"] for v in out["linear_b"].values()), P2=max(map(abs, g)) < .05)
    json.dump(out, open(B.ROOT + "/data/z374_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps({k: v for k, v in out.items() if k != "linear_a"}, indent=1), {k: v for k, v in out["linear_a"].items() if k != "by_sign"})
