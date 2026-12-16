"""Meaning search, step 15: how far can a kind spread along a list be trusted? Step 5 gave once-used Linear A words
the commonest kind of the labelled entry words on the same documents. Here the Linear B leave-one-out run is split
by the strength of that evidence (how many labelled neighbours vote for the kind, and whether any vote against), so
each Linear A word gets the hit rate of Linear B words with evidence as strong. Also Linear B at Linear A's label
count: only a random 42 gold words serve as known neighbours (30 draws). Writes data/list_calibration.json."""
import json, collections, random, sys, importlib.util, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, "list_homogeneity.py")).read()
g = {"__name__": "x"}; exec(src[:src.index("LAB = json.load")] + src[src.index("def propagate"):src.index("# blind Linear B")], g)
propagate = g["propagate"]
from lb_gold import GOLD, TOTAL_WORDS
def strength(c):
    top, v = c.most_common(1)[0]; tot = sum(c.values())
    return top, ("1 vote" if v == 1 else "2 votes" if v == 2 else "3+ votes") + (", unanimous" if v == tot else ", mixed")
def calib(near, gold, words):
    B = collections.defaultdict(lambda: [0, 0])
    for w in words:
        if not near.get(w): continue
        top, s = strength(near[w]); B[s][0] += top == gold[w]; B[s][1] += 1
    return {k: dict(words=n, accuracy=round(r / n, 3)) for k, (r, n) in sorted(B.items())}
sys.path.insert(0, os.path.join(HERE, "co")); import known_noise as KN_; NOISY = not os.environ.get("CLEANKNOWN")   # Z352: known words as uncertain as Linear A's
GM = {w: k for w, k in GOLD.items() if k in ("person", "place", "religious", "title", "goods", "qualifier")}
GT = {**GM, **{w: "transaction" for w, k in GOLD.items() if k in ("transaction", "function") and w not in TOTAL_WORDS}}   # targets: every class the clue meets in Linear A (Z320, 15 Dec)
keep = lambda i: i[:2] in ("KN", "PY")
out = {"Linear B, all gold words as neighbours": calib(propagate("damos", keep, GM), GT, GT)}
rows = collections.defaultdict(lambda: [0, 0])
for s in range(30):
    known = KN_.noisy(dict(random.Random(s).sample(sorted(GM.items()), 42)), GM, s) if NOISY else dict(random.Random(s).sample(sorted(GM.items()), 42)); near = propagate("damos", keep, known)
    for w in GT:
        if w in KN_.drawn(known) or not near.get(w): continue
        top, st = strength(near[w]); rows[st][0] += top == GT[w]; rows[st][1] += 1
out["Linear B, 42 known neighbours (30 draws)"] = {k: dict(words=n, accuracy=round(r / n, 3)) for k, (r, n) in sorted(rows.items())}
sys.path.insert(0, os.path.join(HERE, "co")); from anchors import anchors
LAB = {w: k for w, (k, s) in anchors().items()}   # 8 Dec: roles3 labels plus Linear B name matches from Younger's lexicon
LABM = {w: k for w, k in LAB.items() if k != "transaction"}
nearA = propagate("lineara", lambda i: True, LABM)
out["Linear A labelled words (leave-one-out)"] = calib(nearA, LABM, LABM)
cal = out["Linear B, 42 known neighbours (30 draws)"]
words = {}
for w, c in nearA.items():
    if w in LAB or w in ("KU-RO", "PO-TO-KU-RO", "KI-RO"): continue
    top, s = strength(c); words[w] = dict(kind=top, evidence=s, votes=dict(c), linear_b_hit_rate=cal.get(s, {}).get("accuracy"))
out["Linear A words given a kind by their list"] = dict(count=len(words), by_evidence=dict(collections.Counter(x["evidence"] for x in words.values())), words=words)
for k, v in out.items():
    if k.startswith("Linear A words"): print(k, v["count"], v["by_evidence"])
    else: print(k); [print("   ", a, b) for a, b in v.items()]
json.dump(out, open(os.path.join(os.path.dirname(HERE), "data/list_calibration.json"), "w"), indent=1, ensure_ascii=False)
