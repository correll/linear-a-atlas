"""X2d: entry-slot class rate for Linear B words with no list vote and no unit list. Key: data/x2d_key.json."""
import os, sys, json, random, collections
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
src = open(ROOT + "/analysis/co/second_evidence.py").read(); g = {"__name__": "x", "ROOT": ROOT, "__file__": ROOT + "/analysis/co/second_evidence.py"}
exec(src[:src.index('if __name__ == "__main__":')], g)
LR, two_rounds = g["LR"], g["two_rounds"]
from lb_gold import GOLD
import unit_lists as U
NAMEC = ("person", "title", "place")
K = {w: LR.k5(k) for w, k in GOLD.items()}
keep = lambda i: i[:2] in ("KN", "PY")
D = LR.lists("damos", keep); present = sorted({w for E in D for w in E if w in K})
longest = collections.defaultdict(int)
for E in D:
    for w in E: longest[w] = max(longest[w], len(E))
H = {k: v["accuracy"] for k, v in json.load(open(ROOT + "/data/list_calibration_certain.json"))["Linear B, 42 known neighbours (30 draws)"].items()}
il, _ = U.scan("damos", keep)
C = collections.defaultdict(lambda: [0, 0]); W = collections.defaultdict(set)
for s in range(200):
    anc = {w: K[w] for w in random.Random(s).sample(present, 55)}; r1, _ = two_rounds(D, anc, H)
    for w in GOLD:
        if w in anc or longest[w] < 6: continue
        key = "no list vote, no unit list" if (w not in r1 and w not in il) else "list vote or unit list"
        C[key][0] += GOLD[w] in NAMEC; C[key][1] += 1; W[key].add(w)
out = {k: dict(cases=n, words=len(W[k]), name_class_share=round(a / n, 3), kinds=dict(collections.Counter(GOLD[w] for w in W[k]))) for k, (a, n) in C.items()}
for k, v in out.items(): print(k, v)
o = out.get("no list vote, no unit list", {}); out["verdict"] = "HOLDS" if o.get("name_class_share", 0) >= 0.75 else "FAILS"; print(out["verdict"])
json.dump(out, open(ROOT + "/data/x2d_entry_outside.json", "w"), indent=1)
# The rates read here are those measured with certain known words (data/*_certain.json), because this test draws certain known words (Z352).
