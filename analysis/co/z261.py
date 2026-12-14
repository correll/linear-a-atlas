"""Z261 (data/z261_key.json): agreement between the crib channel (Z258) and cross-script company (Z260)."""
import os, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
def part(f, stop):
    src = open(ROOT + f).read(); src = src[:src.index(stop)]; g = {"__name__": "p"}; exec(compile(src, f, "exec"), g); return g
A = part("/analysis/co/z258.py", "rng = random.Random(258)")
B = part("/analysis/co/z260.py", "pred = predict(LA)")
cons = B["cons"]; KNOWN = B["KNOWN"]; plain = sorted(set(A["plain"]) | set(x for x in B["cntA"] if B["PLAIN"].match(x)))
def both(m=None):
    rows, _, _ = A["gate"](A["IDX"]["KN"], A["RULES"], m)
    words = B["LA"] if m is None else {tuple(m.get(x, x) for x in w) for w in B["LA"]}
    comp = B["predict"](words)
    agree = [X for X in KNOWN if X in rows and rows[X]["cons"] == cons(comp[X][0])]
    return agree, sum(cons(X) == rows[X]["cons"] for X in agree), sum(1 for X in KNOWN if X in rows), rows, comp
agree, right, covered, rows, comp = both()
rng = random.Random(261); NR, NA = [], []
for _ in range(int(os.environ.get("NPERM", 1000))):
    p = plain[:]; rng.shuffle(p); a, r, _, _, _ = both(dict(zip(plain, p))); NR.append(r); NA.append(len(a))
res = dict(covered_by_both=covered, agree=len(agree), agree_right=right, agree_signs={X: rows[X]["cons"] for X in agree},
           null_agree=round(float(np.mean(NA)), 2), null_agree_right=round(float(np.mean(NR)), 2), p=float(np.mean([x >= right for x in NR])))
res["P1"] = dict(holds=len(agree) > 0 and right / len(agree) >= 0.7, rate=round(right / max(len(agree), 1), 2)); res["P2"] = dict(holds=res["p"] < 0.01)
und = {}
for X in B["TARGET"]:
    if X in KNOWN: continue
    v, n = A["votes"](X, A["IDX"]["KN"], A["RULES"]) if X in A["TG"] else (collections.Counter(), 0)
    cc = collections.Counter()
    for x, c in v.items(): cc[A["cv"](x)[0]] += c
    ctop = [k for k, _ in cc.most_common(2)]; ptop = [cons(y) if B["PLAIN"].match(y) else y for y in comp[X][:3]]
    und[X] = dict(crib_words=n, crib_top2=ctop, company_top3=comp[X], agree_top1=bool(ctop) and ctop[0] == ptop[0], overlap=sorted(set(ctop) & set(ptop)))
res["P3_undeciphered"] = und
json.dump(res, open(ROOT + "/data/z261_result.json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in res.items() if k != "P3_undeciphered"})
for X, v in und.items(): print(X, v)
