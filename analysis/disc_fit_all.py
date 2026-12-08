"""Does a 94% fit of Phaistos Disc sign pairs to Linear A mean anything when most sign values are chosen to fit?
Davis (Annual of the British School at Athens, online 2 Dec 2026) fixed about 15 Disc signs by their likeness to
Linear A signs and derived values for the other ~30 from how they combine; with those values 108 of 115 distinct
word-internal Disc sign pairs occur inside Linear A words (as reported; his values are not used here).
This script asks how high that share goes when the free values are chosen by search to maximise it:
  real Disc      the 14 shape matches of Davis's earlier table fixed, every other Disc sign given a distinct
                 Linear A syllabic value by simulated annealing so that as many distinct Disc pairs as possible
                 occur inside Linear A words
  scrambled      the same search on Discs whose signs are shuffled over the text (word lengths kept), N times
If scrambled Discs reach about the same share, a high share after fitting is not evidence of a shared language.
Writes data/disc_fit_all.json."""
import json, random, collections, math, sys, os
import aegean
ROOT = os.environ.get("ATLAS_ROOT", "/home/claude/linear-a-atlas")
DISC = json.load(open(os.environ.get("DISC_TEXT", ROOT + "/data/disc_text.json")))
WORDS = [[s.zfill(2) for s in g if s not in ("46", "??")] for side in ("side_a", "side_b") for g in DISC[side]]
WORDS = [w for w in WORDS if w]
FIXED = {"19": "DA", "31": "KU", "34": "PI", "12": "QE", "45": "RA₂", "22": "SA", "35": "TE", "25": "*86",
         "08": "I", "16": "KI", "29": "MA", "23": "NA", "36": "NI", "07": "TI"}   # Davis's shape matches (2024, ch. 8, Table 8.2)
LP = set(); FREQ = collections.Counter(); LAW = set()
for d in aegean.load("lineara"):
    for w in d.words:
        s = tuple(w.signs); FREQ.update(s); LAW.add(s)
        LP.update(zip(s, s[1:]))
VALUES = [v for v, c in FREQ.most_common() if c >= 3 and not v.startswith("*") or v == "*86"]
def distinct_pairs(words): return sorted({(a, b) for w in words for a, b in zip(w, w[1:])})
def score(P, m): return sum((m[a], m[b]) in LP for a, b in P)
def fit(words, seed, steps=40000, restarts=3):
    P = distinct_pairs(words); signs = sorted({s for w in words for s in w}); free = [s for s in signs if s not in FIXED]
    pool = [v for v in VALUES if v not in FIXED.values()]; best = (-1, None)
    for r in range(restarts):
        rng = random.Random(seed * 100 + r); vals = rng.sample(pool, len(free)); m = dict(FIXED); m.update(zip(free, vals))
        unused = [v for v in pool if v not in vals]; cur = score(P, m); T = 2.0
        for t in range(steps):
            T = 2.0 * (1 - t / steps) + 0.01; s = rng.choice(free)
            if rng.random() < 0.5 and unused:                 # give s an unused value
                k = rng.randrange(len(unused)); old = m[s]; m[s] = unused[k]; new = score(P, m)
                if new >= cur or rng.random() < math.exp((new - cur) / T): unused[k] = old; cur = new
                else: m[s] = old
            else:                                              # swap values of two free signs
                s2 = rng.choice(free); m[s], m[s2] = m[s2], m[s]; new = score(P, m)
                if new >= cur or rng.random() < math.exp((new - cur) / T): cur = new
                else: m[s], m[s2] = m[s2], m[s]
        if cur > best[0]: best = (cur, dict(m))
    return best[0], len(P), best[1]
if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    hit, n, m = fit(WORDS, 0, steps=80000, restarts=10); fixed_only = sum((FIXED[a], FIXED[b]) in LP for a, b in distinct_pairs(WORDS) if a in FIXED and b in FIXED)
    flat = [s for w in WORDS for s in w]; lens = [len(w) for w in WORDS]; null = []
    for i in range(N):
        rng = random.Random(10_000 + i); f = flat[:]; rng.shuffle(f); it = iter(f); W = [[next(it) for _ in range(L)] for L in lens]
        h, k, _ = fit(W, 10_000 + i, restarts=2); null.append((h, k, h / k))
        if i % 10 == 0: print(i, h, k, round(h / k, 3), flush=True)
    sh = [x[2] for x in null]; mean = sum(sh) / len(sh); ge = sum(s >= hit / n for s in sh)
    out = dict(disc_words=len(WORDS), distinct_pairs=n, linear_a_values_allowed=len(VALUES), fixed_signs=len(FIXED),
               real=dict(pairs_found=hit, share=round(hit / n, 3)), fixed_pairs_only=fixed_only,
               scrambled=dict(runs=N, mean_share=round(mean, 3), min_share=round(min(sh), 3), max_share=round(max(sh), 3),
                              share_at_least_real=ge, p=(ge + 1) / (N + 1), mean_distinct_pairs=round(sum(x[1] for x in null) / N, 1)),
               davis_reported="108 of 115 (94%), with his own values (not used here)", mapping_found=m)
    json.dump(out, open(os.environ.get("OUT", ROOT + "/data/disc_fit_all.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "mapping_found"}, ensure_ascii=False, indent=1))
