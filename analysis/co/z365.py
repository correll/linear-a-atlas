"""Z365 (key data/z365_key.json): are list votes for 'person' right as often as the ledger states? The ledger's rates pool votes for every
class and come from known words drawn at random from the Linear B key; on Linear A nearly all votes are for 'person' and most known words in
lists are persons. Writes data/z365_result.json. 'dry' prints sizes only."""
import os, sys, json, random, collections, re
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; [sys.path.insert(0, ROOT + p) for p in ("/analysis", "/analysis/co")]; DRY = "dry" in sys.argv
import list_rules as LR, unit_lists as U, known_noise as KN_
from lb_gold import GOLD, TOTAL_WORDS; from anchors import anchors
J = lambda n: json.load(open(f"{ROOT}/data/{n}.json")); keep = lambda i: i[:2] in ("KN", "PY"); DRAWS = 5 if DRY else 400; BOOT = 10000
K = {w: LR.k5(k) for w, k in GOLD.items()}; D = LR.lists("damos", keep); present = sorted({w for E in D for w in E if w in K}); IL = set(U.scan("damos", keep)[0])
# Linear A: known words that stand in lists (they alone can vote), and the rows of the ledger
LA = LR.lists("lineara", lambda i: True); inl = {w for E in LA for w in E}; A = {w: k for w, (k, s) in anchors().items() if k != "transaction" and w in inl}; mixA = collections.Counter(A.values())
E_ = J("evidence"); UL = {r["word"] for r in E_["rows"] if r["factor"] == "unit list"}; cellA = collections.Counter(); rateA = {}
for r in E_["rows"]:
    if r["factor"] == "list" and r["kind"] == "person": c = ("in" if r["word"] in UL else "out", r["value"]); cellA[c] += 1; rateA[c] = r["rate_used"]
have = collections.Counter(K[w] for w in present if K[w] != "transaction")
size = {k: min(n, have[k] * 2 // 3) for k, n in mixA.items()}; f = min(size[k] / mixA[k] for k in mixA); size = {k: max(1, round(f * n)) for k, n in mixA.items()}   # one scale for all classes; at least a third of each class stays to be scored
print("Linear A known words in lists", dict(mixA), "| Linear B key words in lists", dict(have), "| drawn with Linear A's mix", size, "| person rows", sum(cellA.values()), dict(cellA))
def draw(s, arm):
    g = random.Random(f"{s} {arm}")
    kn = g.sample(present, 55) if arm == "random mix" else [w for k, n in sorted(size.items()) for w in g.sample([w for w in present if K[w] == k], n)]
    anc = {w: K[w] for w in kn}; return anc if arm.endswith("certain") else KN_.noisy(anc, {w: K[w] for w in present}, f"{s} {arm}", also_person=())
def run(arm):
    T = collections.defaultdict(lambda: collections.defaultdict(list))   # (in/out, strength, class voted) -> word -> right or not
    for s in range(DRAWS):
        anc = draw(s, arm); dr = KN_.drawn(anc)
        for w, L in LR.neigh(D, anc).items():
            if w in anc or w in dr or w not in K or w in TOTAL_WORDS: continue
            top, st = LR.strength(L); T["in" if w in IL else "out", st, top][w].append(float(top == K[w]))
    return T
ARMS = ("random mix", "Linear A's mix", "Linear A's mix, certain"); R = {a: run(a) for a in ARMS}
if DRY: print({a: {str(c): (sum(len(v) for v in R[a][c + ("person",)].values()), len(R[a][c + ("person",)])) for c in cellA} for a in ARMS}); sys.exit()
N = sum(cellA.values()); stated = sum(cellA[c] * rateA[c] for c in cellA) / N; out = dict(test="Z365", draws=DRAWS, linear_a_known_in_lists=dict(mixA), drawn_with_linear_a_mix=size, linear_b_key_in_lists=dict(have), person_rows=N, stated=round(stated, 4), arms={})
for a, T in R.items():
    words = sorted({w for c in cellA for w in T[c + ("person",)]}); ix = {w: i for i, w in enumerate(words)}; S = {c: np.zeros((2, len(words))) for c in cellA}
    for c in cellA:
        for w, v in T[c + ("person",)].items(): S[c][:, ix[w]] = sum(v), len(v)
    def mean(m):   # the Linear B rate of each cell, weighted by the Linear A rows in it; cells without a case are left out
        x = [(cellA[c], (S[c][0] * m).sum() / (S[c][1] * m).sum()) for c in cellA if (S[c][1] * m).sum() > 0]; return sum(n * r for n, r in x) / sum(n for n, r in x)
    g = np.random.default_rng(365); b = [mean(np.bincount(g.integers(0, len(words), len(words)), minlength=len(words))) for _ in range(BOOT)]; one = np.ones(len(words))
    allv = lambda T, p: [x for c, d in T.items() if p(c) for v in d.values() for x in v]
    out["arms"][a] = dict(right=round(float(mean(one)), 4), right_95=[round(float(x), 4) for x in np.percentile(b, [2.5, 97.5])], words=len(words), cells={f"{c[0]} | {c[1]}": dict(linear_a_rows=cellA[c], stated=rateA[c], right=round(float(S[c][0].sum() / S[c][1].sum()), 4) if S[c][1].sum() else None, words=int((S[c][1] > 0).sum())) for c in sorted(cellA)},
                          every_vote=round(float(np.mean(allv(T, lambda c: True))), 4), votes_for_person=round(float(np.mean(allv(T, lambda c: c[2] == "person"))), 4), votes_for_place=round(float(np.mean(allv(T, lambda c: c[2] == "place"))), 4))
m = out["arms"]["Linear A's mix"]; out["verdict"] = "OVERSTATED" if m["right_95"][1] < stated else "UNDERSTATED" if m["right_95"][0] > stated else "AGREES" if abs(m["right"] - stated) <= .05 else "UNDECIDED"
out["predictions"] = dict(P1=out["arms"]["random mix"]["votes_for_person"] < out["arms"]["random mix"]["every_vote"], P2=m["right"] < stated, P3=m["right"] < out["arms"]["Linear A's mix, certain"]["right"])
json.dump(out, open(ROOT + "/data/z365_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, ensure_ascii=False, indent=1))
