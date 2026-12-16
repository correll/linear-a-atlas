"""X2e: fine list-vote accuracy outside unit lists; unit-list class rate without list votes. Key: data/x2e_key.json."""
import os, sys, json, random, collections
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
src = open(ROOT + "/analysis/co/second_evidence.py").read(); g = {"__name__": "x", "ROOT": ROOT, "__file__": ROOT + "/analysis/co/second_evidence.py"}
exec(src[:src.index('if __name__ == "__main__":')], g)
LR, two_rounds = g["LR"], g["two_rounds"]
from lb_gold import GOLD, TOTAL_WORDS
import unit_lists as U
import known_noise as KN_; NOISY = not __import__("os").environ.get("CLEANKNOWN")   # Z352: known words as uncertain as Linear A's
K = {w: LR.k5(k) for w, k in GOLD.items()}
keep = lambda i: i[:2] in ("KN", "PY")
D = LR.lists("damos", keep); present = sorted({w for E in D for w in E if w in K})
H = {k: v["accuracy"] for k, v in json.load(open(ROOT + "/data/list_calibration.json"))["Linear B, 42 known neighbours (30 draws)"].items()}
il, _ = U.scan("damos", keep)
C = collections.defaultdict(lambda: [0, 0]); W = collections.defaultdict(set)
def add(key, ok, w): C[key][0] += ok; C[key][1] += 1; W[key].add(w)
for s in range(200):
    anc = {w: K[w] for w in random.Random(s).sample(present, 55)}; anc = KN_.noisy(anc, {w: K[w] for w in present}, s, also_person=()) if NOISY else anc; r1, r2 = two_rounds(D, anc, H)
    for w, (top, st, h) in r1.items():
        if w not in K or w in TOTAL_WORDS: continue
        add(("inside" if w in il else "outside") + " | round 1 " + st, top == K[w], w)
    for w, (top, st) in r2.items():
        if w not in K or w in TOTAL_WORDS: continue
        old = r1.get(w)
        if old and old[1] == st and old[0] == top: continue
        add(("inside" if w in il else "outside") + " | round 2 " + ("new: " if not old else "raised: ") + st, top == K[w], w)
    if NOISY: anc = {w: K[w] for w in random.Random(s).sample(present, 55)}; r1, _ = two_rounds(D, anc, H)   # the unit list uses no known word: its rate stays the one measured with certain known words (Z352, amendment 2)
    for w in il:
        if w in K and w not in anc and w not in r1: add("unit list, no list vote | person, title or place", GOLD[w] in ("person", "title", "place"), w)
out = {k: dict(cases=n, words=len(W[k]), share=round(a / n, 3)) for k, (a, n) in sorted(C.items())}
for k, v in out.items(): print(k, v)
a = out.get("outside | round 2 raised: 3+ votes, unanimous", {}).get("share", 0); b = out.get("unit list, no list vote | person, title or place", {}).get("share", 0)
out["verdict"] = dict(A="HOLDS" if a >= .75 else "FAILS", B="HOLDS" if b >= .75 else "FAILS"); print(out["verdict"])
json.dump(out, open(ROOT + "/data/x2e_fine_outside.json", "w"), indent=1)
