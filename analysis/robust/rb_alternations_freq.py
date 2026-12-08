"""Alternations: the relabelling null gives every consonant pair the same expectation, so frequent consonants
produce many 'excess' pairs. Frequency-matched check: for each pair, expected count = the pair count after
shuffling the consonant of every syllable among all syllables of the vocabulary (keeps each consonant's frequency
and each word's vowels), 10,000 draws. Where does D~R stand, in Linear A and in Knossos Linear B?"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections, sys
import numpy as np, aegean
src = open(ROOT + "/analysis/alternations.py").read()
exec(src[:src.index("out = {}")])
rng = random.Random(44); N = 10000
def shuffle_cons(W):
    W = list(W); cs = [c for w in W for c, _ in w]; rng.shuffle(cs); it = iter(cs)
    return {tuple((next(it), v) for _, v in w) for w in W}
res = {}
for name, docs in (("Linear A", aegean.load("lineara")), ("Linear B Knossos", [d for d in aegean.load("damos") if d.id.startswith("KN")])):
    W = words(docs); obs = alternations(W); sims = collections.defaultdict(lambda: np.zeros(N))
    for i in range(N):
        for k, v in alternations(shuffle_cons(W)).items(): sims[k][i] = v
    rows = []
    for k in set(obs) | set(sims):
        s = sims[k]; o = obs.get(k, 0)
        rows.append(dict(pair="~".join(x or "Ø" for x in k), observed=o, expected=round(float(s.mean()), 2),
                         ratio=round(o / max(s.mean(), 0.05), 2), p=round(float(((s >= o).sum() + 1) / (N + 1)), 5)))
    rows.sort(key=lambda r: r["p"])
    dr = next((r for r in rows if r["pair"] == "D~R"), None); rank = [r["pair"] for r in rows].index("D~R") + 1 if dr else None
    res[name] = dict(words=len(W), pairs_tested=len(rows), D_R=dr, D_R_rank=rank, top=rows[:12])
    print(name, len(W), "D~R", dr, "rank", rank, "of", len(rows)); [print("  ", r) for r in rows[:8]]
json.dump(res, open(ROOT + "/data/alternations_freq.json", "w"), indent=1, ensure_ascii=False)
