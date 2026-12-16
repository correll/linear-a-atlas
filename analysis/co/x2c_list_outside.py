"""X2c: class rate of list votes for words outside vs inside unit lists, Linear B hand key. Key: data/x2c_key.json."""
import os, sys, json, random, collections
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
src = open(ROOT + "/analysis/co/second_evidence.py").read(); g = {"__name__": "x", "ROOT": ROOT, "__file__": ROOT + "/analysis/co/second_evidence.py"}
exec(src[:src.index('if __name__ == "__main__":')], g)
LR, two_rounds, NAME = g["LR"], g["two_rounds"], g["NAME"]
from lb_gold import GOLD, TOTAL_WORDS
import unit_lists as U
import known_noise as KN_; NOISY = not __import__("os").environ.get("CLEANKNOWN")   # Z352: known words as uncertain as Linear A's
K = {w: LR.k5(k) for w, k in GOLD.items()}
keep = lambda i: i[:2] in ("KN", "PY")
D = LR.lists("damos", keep); present = sorted({w for E in D for w in E if w in K})
H = {k: v["accuracy"] for k, v in json.load(open(ROOT + "/data/list_calibration.json"))["Linear B, 42 known neighbours (30 draws)"].items()}
il, _ = U.scan("damos", keep)
C = collections.defaultdict(lambda: [0, 0]); W = collections.defaultdict(set)
for s in range(200):
    anc = {w: K[w] for w in random.Random(s).sample(present, 55)}; anc = KN_.noisy(anc, {w: K[w] for w in present}, s, also_person=()) if NOISY else anc; r1, _ = two_rounds(D, anc, H)
    for w, (top, st, h) in r1.items():
        if w not in K or w in TOTAL_WORDS or top not in NAME: continue
        key = ("inside" if w in il else "outside") + " | " + st; C[key][0] += K[w] in NAME; C[key][1] += 1; W[key].add(w)
out = {k: dict(cases=n, words=len(W[k]), name_class_share=round(a / n, 3)) for k, (a, n) in sorted(C.items())}
for k, v in out.items(): print(k, v)
o = out.get("outside | 1 vote, unanimous", {}); out["verdict"] = "HOLDS" if o.get("name_class_share", 0) >= 0.75 else "FAILS"; print(out["verdict"])
json.dump(out, open(ROOT + "/data/x2c_list_outside.json", "w"), indent=1)
