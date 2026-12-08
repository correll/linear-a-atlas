"""Do suffixes change a word's place in the document? For every pair 'word' / 'word + one sign' with both forms used
2+ times, compare where each form stands (heads the text, closes a list, entry with a quantity, other: total
variation distance between the two role profiles). Null: the longer form replaced by a random word with a similar
number of uses (10,000 draws). In Greek (Linear B), endings mark case (-de 'to', -jo 'of'), so suffixed forms should
move; Linear B is cut to Linear A's number of documents (20 draws). Writes data/affix_roles.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, random, sys
import numpy as np
src = open(ROOT + "/analysis/role_cv.py").read(); exec(src[:src.index("def run(")])
ROLES = ["head", "close", "entry", "other"]
def profiles(D):
    P = collections.defaultdict(collections.Counter)
    for v in D.values():
        for w, r in v: P[w][r] += 1
    return {w: c for w, c in P.items() if sum(c.values()) >= 2}
def tv(a, b):
    na, nb = sum(a.values()), sum(b.values()); return 0.5 * sum(abs(a[r] / na - b[r] / nb) for r in ROLES)
def test(D, rng, n=10000):
    P = profiles(D); words = sorted(P)
    pairs = [(w, x) for x in words for w in [x.rsplit("-", 1)[0]] if "-" in w and w in P]
    if len(pairs) < 3: return None
    obs = float(np.mean([tv(P[a], P[b]) for a, b in pairs]))
    byn = collections.defaultdict(list)
    for w in words: byn[min(sum(P[w].values()), 8)].append(w)
    pools = [byn[min(sum(P[b].values()), 8)] for _, b in pairs]
    null = np.array([np.mean([tv(P[a], P[rng.choice(pl)]) for (a, _), pl in zip(pairs, pools)]) for _ in range(n)])
    return dict(pairs=len(pairs), mean_distance=round(obs, 3), random_mean=round(float(null.mean()), 3),
                p_more=round(float(((null >= obs).sum() + 1) / (n + 1)), 5), p_less=round(float(((null <= obs).sum() + 1) / (n + 1)), 5),
                examples=[(a, b, round(tv(P[a], P[b]), 2)) for a, b in pairs][:15])
rng = random.Random(9)
LA = load("lineara", lambda i: True); out = {"Linear A": test(LA, rng)}; print("LA", {k: v for k, v in out["Linear A"].items() if k != "examples"}); print(out["Linear A"]["examples"])
LB = load("damos", lambda i: i[:2] in ("KN", "PY")); keys = sorted(LB); R = []
for s in range(20):
    r2 = random.Random(300 + s); r = test({k: LB[k] for k in r2.sample(keys, len(LA))}, r2, 2000)
    if r: R.append(r)
out["Linear B, same number of documents (20 draws, 2,000 each)"] = dict(draws=len(R), median_pairs=float(np.median([r["pairs"] for r in R])),
    median_distance=float(np.median([r["mean_distance"] for r in R])), median_random=float(np.median([r["random_mean"] for r in R])),
    more_than_random=sum(r["p_more"] < 0.05 for r in R), less_than_random=sum(r["p_less"] < 0.05 for r in R))
out["Linear B, all Knossos + Pylos"] = test(LB, rng)
for k, v in list(out.items())[1:]: print(k, {a: b for a, b in v.items() if a != "examples"})
json.dump(out, open(ROOT + "/data/affix_roles.json", "w"), indent=1, ensure_ascii=False)
