"""Z320 (key data/z320_key.json): list-clue rates with transaction and function words among the targets.
Writes data/z320_result.json."""
import os, sys, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
src = open(ROOT + "/analysis/list_calibration.py").read(); g = {"__name__": "x", "ROOT": ROOT, "__file__": ROOT + "/analysis/list_calibration.py"}
exec(src[:src.index("out = {")], g); propagate, strengthC, GM = g["propagate"], g["strength"], g["GM"]
src = open(ROOT + "/analysis/co/second_evidence.py").read(); h = {"__name__": "x", "ROOT": ROOT, "__file__": ROOT + "/analysis/co/second_evidence.py"}
exec(src[:src.index('if __name__ == "__main__":')], h); LR, two_rounds = h["LR"], h["two_rounds"]
from lb_gold import GOLD
import unit_lists as U
TOT = {"to-so", "to-sa", "to-so-de", "to-sa-de", "o-pe-ro"}; keep = lambda i: i[:2] in ("KN", "PY")
EXTRA = {w for w, k in GOLD.items() if k in ("transaction", "function")} - TOT
K = {w: LR.k5(k) for w, k in GOLD.items()}; il, _ = U.scan("damos", keep)
share = lambda C: {k: dict(cases=n, right=round(a / n, 3)) for k, (a, n) in sorted(C.items())}
A = {m: collections.defaultdict(lambda: [0, 0]) for m in ("EXCL", "INCL")}; ADD = collections.defaultdict(lambda: [0, set()])
cal = J("list_calibration_certain")["Linear B, 42 known neighbours (30 draws)"]; H2 = 0.634
post = lambda a, b: a * b / (a * b + (1 - a) * (1 - b) / 4); comb = {"EXCL": [], "INCL": []}
for s in range(30):
    known = dict(random.Random(s).sample(sorted(GM.items()), 42)); near = propagate("damos", keep, known)
    for w in sorted(set(GM) | EXTRA):
        if w in known or not near.get(w): continue
        top, st = strengthC(near[w]); ok = top == GM.get(w)
        for m in (("EXCL", "INCL") if w in GM else ("INCL",)): A[m][st][0] += ok; A[m][st][1] += 1
        if w in EXTRA: ADD[st][0] += 1; ADD[st][1].add(w)
        if top == "person" and w in il and post(cal[st]["accuracy"], H2) >= .8:
            for m in (("EXCL", "INCL") if w in GM else ("INCL",)): comb[m].append((w, GM.get(w) == "person"))
D = LR.lists("damos", keep); present = sorted({w for E in D for w in E if w in K}); H = {k: v["accuracy"] for k, v in cal.items()}
B = {m: collections.defaultdict(lambda: [0, 0]) for m in ("EXCL", "INCL")}; P = {m: collections.defaultdict(lambda: [0, 0]) for m in ("EXCL", "INCL")}
for s in range(200):
    anc = {w: K[w] for w in random.Random(s).sample(present, 55)}; r1, r2 = two_rounds(D, anc, H)
    def put(C, key, w, ok):
        if w in TOT: return
        for m in (("INCL",) if K[w] == "transaction" else ("EXCL", "INCL")): C[m][key][0] += ok; C[m][key][1] += 1
    for w, (top, st, _h) in sorted(r1.items()):
        if w in K: put(B, ("inside" if w in il else "outside") + " | round 1 " + st, w, top == K[w])
    for w, (top, st) in sorted(r2.items()):
        if w not in K: continue
        old = r1.get(w)
        if old and old[1] == st and old[0] == top: continue
        key = ("new: " if not old else "raised: ") + st
        put(B, ("inside" if w in il else "outside") + " | round 2 " + key, w, top == K[w]); put(P, key, w, top == K[w])
R42, RIO, R2P = ({m: share(X[m]) for m in X} for X in (A, B, P))
sx = J("x2e_fine_outside_certain"); se = J("second_evidence_handkey_certain")
void = [(k, v["right"], cal[k]["accuracy"]) for k, v in R42["EXCL"].items() if abs(v["right"] - cal[k]["accuracy"]) > .002]
void += [(k, v["right"], sx[k]["share"]) for k, v in RIO["EXCL"].items() if k in sx and abs(v["right"] - sx[k]["share"]) > .002]
E = J("evidence"); ul = {r["word"] for r in E["rows"] if r["factor"] == "unit list"}; rows = []
for r in E["rows"]:
    if r["factor"] != "list": continue
    sec = "second round" in r["value"]; b = r["value"].replace(" (second round)", ""); a = {}
    for m in ("EXCL", "INCL"):
        base = r["hit_rate"] if m == "EXCL" else (R2P[m]["raised: " + b]["right"] if sec and "raised: " + b in R2P[m] else R42[m][b]["right"])
        o = RIO[m].get(("outside | round 2 raised: " if sec else "outside | round 1 ") + b, {}).get("right", base)
        a[m] = base if r["word"] in ul else min(base, o)
    rows.append((r["word"], r["value"], r["word"] in ul, a["EXCL"], a["INCL"]))
drop = float(np.mean([x[3] - x[4] for x in rows])); verdict = "VOID" if void else "HOLDS" if drop <= .03 else "LOWER"
cs = {m: dict(cases=len(v), words=len({w for w, _ in v}), right=round(float(np.mean([x for _, x in v])), 3)) for m, v in comb.items()}
by = collections.defaultdict(list); [by[(v, "inside unit list" if u else "outside")].append((x, y)) for _, v, u, x, y in rows]
out = dict(test="Z320", void=void, round1_42=R42, inside_outside=RIO, round2_pooled=R2P, round2_stored={k: v for k, v in se.items() if "round" in k.lower()},
           added={k: dict(cases=n, words=sorted(w)) for k, (n, w) in sorted(ADD.items())}, combination_80=cs,
           rows=len(rows), by_bin={f"{k[0]} | {k[1]}": dict(rows=len(v), excl=round(float(np.mean([a for a, _ in v])), 3), incl=round(float(np.mean([b for _, b in v])), 3)) for k, v in sorted(by.items())},
           mean_excl=round(float(np.mean([x[3] for x in rows])), 3), mean_incl=round(float(np.mean([x[4] for x in rows])), 3), drop=round(drop, 4), verdict=verdict)
json.dump(out, open(ROOT + "/data/z320_result.json", "w"), indent=1, ensure_ascii=False)
print(verdict, round(drop, 4), void[:5]); print(out["by_bin"]); print(cs); print(out["added"])
# The rates read here are those measured with certain known words (data/*_certain.json), because this test draws certain known words (Z352).
