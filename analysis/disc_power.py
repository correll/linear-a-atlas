"""How many of 15 shape matches must be right before a text as short as the Phaistos Disc can show its language?

PLAN, fixed and committed before the run. Texts of the Disc's word lengths are drawn from Linear A documents (pairs for
scoring come only from the other 70% of documents) and their sign values hidden except 15 anchors, of which R are right
and 15 - R carry the value of some other sign. Test: fit all other values (as in disc_davis49.py), count attested pairs,
compare with 200 fits of the same text with the 15 anchor values on randomly chosen signs; pass at p < 0.05.
R = 15, 12, 9, 6, 3, 0; for Knossos Linear B texts R = 15 only (same signs, other language: false alarms).
K = 0: no anchor may be given up (a test fixed in advance). K = 4: up to four may be (Davis's freedom).
150 texts per condition; 60,000 annealing steps in 2 restarts, the same for text and null.
Reading, fixed now: the smallest R with a pass rate of at least 0.5 is what a decisive test needs; the claim "a text of
this size can be tested by shape matches" holds only if R = 15, K = 0 passes at least half of the time AND at least twice
as often as the Linear B texts. R = 0 should pass about 5% of the time (check of the test itself).
Writes data/disc_power.json."""
import json, random, collections, os, subprocess, tempfile, sys
from multiprocessing import Pool
import numpy as np
import disc_davis49 as D
D.STEPS, D.RESTARTS = 30000, 2; NT, NN = 150, 200
def job(a):
    kind, R, i, lbw = a; D.STEPS, D.RESTARTS = 30000, 2; rng = random.Random(f"{kind}{i}"); docs = D.DOCS[:]; rng.shuffle(docs); cut = int(.7 * len(docs))
    la = D.prep([w for d in docs[:cut] for w in d]); src = [w for d in docs[cut:] for w in d if len(w) > 1] if kind == "la" else lbw
    by = collections.defaultdict(list)
    for w in src: by[min(len(w), 5)].append(w)
    tx = D.text([list(rng.choice(by[min(L, 5)])) for L in D.LENS]); cand = [j for j, s in enumerate(tx["signs"]) if s in D.VI]
    if len(tx["signs"]) > D.NV or len(cand) < 15: return None
    at = rng.sample(cand, 15); true = {j: D.VI[tx["signs"][j]] for j in at}; anchor = {j: true[j] for j in at[:R]}
    pool = [v for v in range(D.NV) if v not in anchor.values()]
    for j in at[R:]:
        v = rng.choice([x for x in pool if x != true[j]]); pool.remove(v); anchor[j] = v
    out = []
    for K in (0, 4):
        f = lambda an, s: D.stats(tx, D.fit(tx, an, la[0], K, s), la)[0]
        obs = f(anchor, 10**6 + i); null = [f(D.relabelled(tx, anchor, random.Random(f"{i}{r}")), 1000 * i + r + 1) for r in range(NN)]
        out.append(D.pval(obs, null))
    return out
if __name__ == "__main__":
    so = tempfile.mkdtemp() + "/fit.so"; subprocess.check_call(["cc", "-O2", "-shared", "-fPIC", "-o", so, os.path.dirname(os.path.abspath(__file__)) + "/disc_davis49.c"])
    lbw = D.lbwords(); conds = [("la", R) for R in (15, 12, 9, 6, 3, 0)] + [("lb", 15)]
    with Pool(8, D.init, (so,)) as p: res = p.map(job, [(k, R, i, lbw if k == "lb" else None) for k, R in conds for i in range(NT)], 5)
    out = {}
    for c, (k, R) in enumerate(conds):
        v = [x for x in res[c * NT:(c + 1) * NT] if x]; out[f"{k}_{R}_right"] = dict(texts=len(v), **{f"K{K}": round(float(np.mean([x[j] < .05 for x in v])), 3) for j, K in enumerate((0, 4))})
    json.dump(out, open(os.environ.get("OUT", D.ROOT + "/data/disc_power.json"), "w"), indent=1); print(json.dumps(out, indent=1))
