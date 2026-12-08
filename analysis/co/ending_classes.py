"""Plan P1, finer class inside 'person' by morphology: do designations (titles, occupations) share endings that
personal names lack? Linear B (Knossos + Pylos): hand-key persons and titles plus the format-key shepherds (persons);
for each word, its last sign; leave-one-out: guess 'title' if the word's last sign is more frequent among the other
titles than among the other persons (smoothed). Balanced accuracy against labels shuffled (10,000).
Linear A: among 'person' words, anchored names (Linear B name matches) against words under the same headings that
carry goods-sized amounts on 2+ tablets (the recipient-like group of step 20) and against all other list persons:
last-sign distributions and a chi-square style permutation test. The usage model's -RE/-RU feature is not used:
sets are defined by anchors, lists and quantities only. Writes data/ending_classes.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, sys, random
import numpy as np
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD; from anchors import anchors
last = lambda w: w.split("-")[-1].upper()
def loo_balanced(P, T):
    cp = collections.Counter(map(last, P)); ct = collections.Counter(map(last, T)); r = [0, 0]
    for w in T:
        e = last(w); a = (ct[e] - 1 + .5) / (len(T) - 1 + 1); b = (cp[e] + .5) / (len(P) + 1); r[0] += a > b
    for w in P:
        e = last(w); a = (ct[e] + .5) / (len(T) + 1); b = (cp[e] - 1 + .5) / (len(P) - 1 + 1); r[1] += b >= a
    return (r[0] / len(T) + r[1] / len(P)) / 2
if __name__ == "__main__":
    P = [w for w, k in {**SERIES_GOLD, **GOLD}.items() if k == "person"]; T = [w for w, k in GOLD.items() if k == "title"]
    obs = loo_balanced(P, T); rng = random.Random(3); allw = P + T; nl = []
    for _ in range(10000):
        rng.shuffle(allw); nl.append(loo_balanced(allw[:len(P)], allw[len(P):]))
    ct = collections.Counter(map(last, T)); cp = collections.Counter(map(last, P))
    out = {"Linear B": dict(persons=len(P), titles=len(T), balanced_accuracy=round(obs, 3), shuffled=round(float(np.mean(nl)), 3), p=float((sum(x >= obs for x in nl) + 1) / 10001),
                             title_endings=ct.most_common(8), person_endings=cp.most_common(8))}
    print(out["Linear B"])
    led = json.load(open(ROOT + "/data/evidence.json"))["ledger"]; FP = json.load(open(ROOT + "/data/frequency_prior.json"))["Linear A words on 4+ tablets"]
    A = anchors(); names = [w for w, (k, s) in A.items() if k == "person"]
    others = [w for w, x in led.items() if x["kind"] == "person" and x["posterior"] >= .8 and w not in A and "usage" not in x["factors"]]
    cn = collections.Counter(map(last, names)); co = collections.Counter(map(last, others))
    def tv(a, b): ks = set(a) | set(b); return sum(abs(a[k] / sum(a.values()) - b[k] / sum(b.values())) for k in ks) / 2
    obs2 = tv(cn, co); allw = names + others; nl2 = []
    for _ in range(10000):
        rng.shuffle(allw); nl2.append(tv(collections.Counter(map(last, allw[:len(names)])), collections.Counter(map(last, allw[len(names):]))))
    out["Linear A"] = dict(anchored_names=len(names), other_list_persons=len(others), distance=round(obs2, 3), shuffled=round(float(np.mean(nl2)), 3), p=float((sum(x >= obs2 for x in nl2) + 1) / 10001),
                           name_endings=cn.most_common(8), other_endings=co.most_common(8))
    print(out["Linear A"])
    json.dump(out, open(ROOT + "/data/ending_classes.json", "w"), indent=1, ensure_ascii=False)
