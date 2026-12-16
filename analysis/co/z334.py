"""Z334 (key data/z334_key.json): the step 'add one tablet' for the ledger itself, on Linear B. In the cut corpora of Z331 a
document is left out and added back; the ledger is computed both times and compared with the key. Argument 'dry' prints
only counts; otherwise writes data/z334_result.json."""
import os, sys, json, random, collections, math
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; DRY = "dry" in sys.argv[1:]; PER = 10
s1 = open(ROOT + "/analysis/co/z331.py").read(); sys.argv = ["z331"] + (["dry"] if DRY else []); G = {"__name__": "x", "SAVE": []}
a = "    sizes.append((len(take)"; assert s1.count(a) == 1; s1 = s1.replace(a, "    SAVE.append((s, list(take), anc))\n" + a); exec(compile(s1[:s1.index("def run(arm")], "z331", "exec"), G)
i, j = s1.index("    cut = Cut(take)"), s1.index("    SAVE.append("); body = s1[i:j]; b = "cases.append((s, w, n[w], C))"; assert body.count(b) == 1
exec(compile("def clues(take, anc, s=0):\n    cases = []; n = collections.Counter(w for i in take for w in WD[i]); pres = sorted(w for w in n if w in GOLD)\n" + body + "    return {w: (nn, C) for _s, w, nn, C in cases}\n", "clues", "exec"), G)
cases, T5, NAME, cls, STO, mk, ledger, GOLD, WD, RT, half, clues = (G[k] for k in ("cases", "T5", "NAME", "cls", "STO", "mk", "ledger", "GOLD", "WD", "RT", "half", "clues"))
full = collections.defaultdict(dict)
for s, w, nn, C in cases: full[s][w] = (nn, C)
def state(w, e, arm):
    """(log probability of the true class: five, pooled; label; stated; right) ; a word without a clue stands at the flat prior"""
    if e is None or not e[1]: return math.log(.2), math.log(.25), None, 0.0, False
    nn, C = e
    if arm == "stored": R = mk(w, C, STO); const = {}
    else:
        q = RT[half[w]]; un = any(f == "unit list" for f, _k, _y in C); R = mk(w, [(f, k, key + (" | in" if un else " | out")) if f == "list" else (f, k, key) for f, k, key in C], q)
        const = dict(SE=dict(coarse_rates=dict(list={k[1]: v for k, v in q.items() if k[0] == "class list"}, unit_list=q.get(("class unit list", "with list"), .5))), SL={}, _XO={}, _XE={"unit list, no list vote | person, title or place": dict(share=q.get(("class unit list", "alone"), .5))}, _XC={"unit only": 1}, _PCRATE=round(q.get(("people count", ""), .5), 3))
    if not R: return math.log(.2), math.log(.25), None, 0.0, False
    L, F = ledger(R, G["collections"].Counter({w: nn}), **const); x = L[w]; p, c = F[w]; t = T5[w]; return math.log(p[t]), math.log(c[cls(t)]), x["label"], x["label_p"], x["label"] == t or (x["label"] == "name" and t in NAME)
rec = {"stored": [], "cross-fitted": []}; docs = 0
for s, take, anc in G["SAVE"]:
    chk = clues(take, anc); assert chk == full[s], "the full cut must reproduce Z331"
    r = random.Random(3340 + s); pool = [d for d in take if len(set(WD[d])) >= 3]
    for d in r.sample(pool, min(PER, len(pool))):
        rest = [x for x in take if x != d]; B = clues(rest, anc); docs += 1
        for w, e in chk.items():
            if B.get(w) == e: continue
            for arm in rec: rec[arm].append((s, d, w, w in WD[d], state(w, B.get(w), arm), state(w, e, arm)))
print("documents", docs, "words with changed clues", len(rec["stored"]), "on the document", sum(x[3] for x in rec["stored"]))
if DRY: sys.exit()
g = np.random.default_rng(334); KW = sorted(GOLD)
def boot(v, w):
    W = sorted(set(w)); ix = np.array([W.index(x) for x in w]); S, N = np.bincount(ix, v), np.bincount(ix); return [round(float(np.quantile([(lambda j: S[j].sum() / N[j].sum())(g.integers(0, len(W), len(W))) for _ in range(5000)], q)), 3) for q in (.025, .975)]
res = {}
for arm, X in rec.items():
    R = {}
    for place, on in (("on the added document", True), ("elsewhere", False)):
        Z = [x for x in X if x[3] == on and (x[4][0] != x[5][0] or x[4][1] != x[5][1])]; Y = [x for x in Z if max(abs(math.exp(x[5][i]) - math.exp(x[4][i])) for i in (0, 1)) >= .005 or (x[4][2], round(x[4][3], 2)) != (x[5][2], round(x[5][3], 2))]   # a move as add_artifact.py reports it (Z353, amendment 1)
       ; w = [x[2] for x in Y]; d5, d4 = (np.array([x[5][i] - x[4][i] for x in Y]) for i in (0, 1))
        new = [x for x in Y if x[4][3] < .8 <= x[5][3]]; gone = [x for x in Y if x[5][3] < .8 <= x[4][3]]; o = np.mean([x[5][4] for x in new]) if new else None; null = []
        for _ in range(5000 if new else 0): m = dict(zip(KW, g.permutation([T5[k] for k in KW]))); null.append(np.mean([x[5][2] == m[x[2]] or (x[5][2] == "name" and m[x[2]] in NAME) for x in new]))
        R[place] = dict(moves=len(Y), any_change=dict(moves=len(Z), words=len({x[2] for x in Z}), mean_change_five=round(float(np.mean([x[5][0] - x[4][0] for x in Z])), 4), ci95_five=boot(np.array([x[5][0] - x[4][0] for x in Z]), [x[2] for x in Z])), words=len(set(w)), five_classes=dict(mean_change=round(float(d5.mean()), 3), ci95=boot(d5, w), share_up=round(float((d5 > 0).mean()), 3)), pooled_classes=dict(mean_change=round(float(d4.mean()), 3), ci95=boot(d4, w), share_up=round(float((d4 > 0).mean()), 3)),
                        newly_at_80=dict(cases=len(new), words=len({x[2] for x in new}), **(dict(stated=round(float(np.mean([x[5][3] for x in new])), 3), right=round(float(o), 3), ci95=boot(np.array([float(x[5][4]) for x in new]), [x[2] for x in new]), shuffled=round(float(np.mean(null)), 3), p=(sum(v >= o for v in null) + 1) / 5001) if new else {})), fell_below_80=dict(cases=len(gone), words=len({x[2] for x in gone}), were_wrong=round(float(np.mean([not x[4][4] for x in gone])), 3) if gone else None))
    v = R["on the added document"]["five_classes"]["ci95"]; R["verdict"] = "PASSES" if v[0] > 0 else "FAILS" if v[1] < 0 else "UNDECIDED"; res[arm] = R
json.dump(dict(test="Z334", documents=docs, arms=res), open(ROOT + "/data/z334_result.json", "w"), indent=1); print(json.dumps(res, indent=1))
