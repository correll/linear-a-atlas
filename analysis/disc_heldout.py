"""A calibrated version of the Disc-Linear A fit test (improving on fitting and scoring the same pairs).
Free sign values are fitted on half the words of a text (14 anchor signs fixed), and the score is the share of
*held-out* pairs (in the other half, not seen in fitting, both signs seen) that occur inside Linear A words.
The same procedure is run on:
  disc        the Phaistos Disc (61 words), anchors = Davis's 14 shape matches
  relabel     the Disc with its signs relabelled at random (anchors land on other signs)
  linear_a    Disc-sized Linear A texts (same word lengths) drawn from held-out documents, values hidden except 14
              random anchors; Linear A pairs for scoring come only from the other documents  -> positive control
  linear_b    Disc-sized Knossos Linear B (Greek) texts, values hidden except 14 random anchors   -> negative control
Each draw: a random 70/30 split of Linear A documents (pairs from the 70%), 4 random half-splits of the text.
Writes data/disc_heldout.json."""
import json, random, collections, math, sys, os, re
import aegean
ROOT = os.environ.get("ATLAS_ROOT", "/home/claude/linear-a-atlas")
DISC = json.load(open(os.environ.get("DISC_TEXT", ROOT + "/data/disc_text.json")))
DW = [[s.zfill(2) for s in g if s not in ("46", "??")] for side in ("side_a", "side_b") for g in DISC[side]]
DW = [w for w in DW if w]; LENS = [len(w) for w in DW]
DAVIS = {"19": "DA", "31": "KU", "34": "PI", "12": "QE", "45": "RA₂", "22": "SA", "35": "TE", "25": "*86",
         "08": "I", "16": "KI", "29": "MA", "23": "NA", "36": "NI", "07": "TI"}
LADOCS = []
for d in aegean.load("lineara"):
    ws = [tuple(w.signs) for w in d.words if len(w.signs) >= 1]
    if ws: LADOCS.append(ws)
FREQ = collections.Counter(s for ws in LADOCS for w in ws for s in w)
VALUES = [v for v, c in FREQ.most_common() if (c >= 3 and not v.startswith("*")) or v == "*86"]
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
def lbsign(s): s = s.upper(); return re.sub(r"(?<=[A-Z])(\d)$", lambda m: m.group(1).translate(SUB), s)
LBW = []
for d in aegean.load("damos"):
    if d.id[:2] != "KN": continue
    for t in d.tokens:
        if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?⌞⌟̣]", t.text):
            LBW.append(tuple(lbsign(x) for x in t.text.split("-")))
def pairs(ws): return {(a, b) for w in ws for a, b in zip(w, w[1:])}
def fit(P, fixed, free, LP, rng, steps=30000):
    pool = [v for v in VALUES if v not in fixed.values()]
    if len(free) > len(pool): free = free[:len(pool)]
    vals = rng.sample(pool, len(free)); m = dict(fixed); m.update(zip(free, vals)); unused = [v for v in pool if v not in vals]
    sc = lambda: sum((m.get(a), m.get(b)) in LP for a, b in P); cur = sc()
    if not free: return m
    for t in range(steps):
        T = 2.0 * (1 - t / steps) + 0.01; s = rng.choice(free)
        if rng.random() < 0.5 and unused:
            k = rng.randrange(len(unused)); old = m[s]; m[s] = unused[k]; new = sc()
            if new >= cur or rng.random() < math.exp((new - cur) / T): unused[k] = old; cur = new
            else: m[s] = old
        else:
            s2 = rng.choice(free); m[s], m[s2] = m[s2], m[s]; new = sc()
            if new >= cur or rng.random() < math.exp((new - cur) / T): cur = new
            else: m[s], m[s2] = m[s2], m[s]
    return m
def heldout(words, fixed, LP, rng, splits=4):
    hits = tot = 0
    for _ in range(splits):
        idx = list(range(len(words))); rng.shuffle(idx); A = [words[i] for i in idx[:len(idx) // 2]]; B = [words[i] for i in idx[len(idx) // 2:]]
        PA = pairs(A); seen = {s for w in A for s in w} | set(fixed)
        free = sorted({s for w in A for s in w} - set(fixed)); m = fit(PA, fixed, free, LP, rng)
        H = [(a, b) for a, b in pairs(B) - PA if a in seen and b in seen]
        hits += sum((m.get(a), m.get(b)) in LP for a, b in H); tot += len(H)
    return hits / tot if tot else float("nan"), tot
def opaque(words, rng, keep=14):
    """hide sign values: relabel signs as opaque ids, keep `keep` random known-value signs as anchors"""
    signs = sorted({s for w in words for s in w}); ids = {s: f"x{i}" for i, s in enumerate(signs)}
    cand = [s for s in signs if s in VALUES]; anc = rng.sample(cand, min(keep, len(cand)))
    return [[ids[s] for s in w] for w in words], {ids[s]: s for s in anc}
def sample_text(pool_words, rng):
    by = collections.defaultdict(list)
    for w in pool_words: by[min(len(w), 7)].append(w)
    return [list(rng.choice(by[min(L, 7)] or by[3])) for L in LENS]
if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 50; out = collections.defaultdict(list)
    for i in range(N):
        rng = random.Random(i); docs = LADOCS[:]; rng.shuffle(docs); cut = int(.7 * len(docs))
        LP = {p for ws in docs[:cut] for w in ws for p in zip(w, w[1:])}; held = [w for ws in docs[cut:] for w in ws if len(w) >= 2]
        out["disc"].append(heldout(DW, DAVIS, LP, rng))
        signs = sorted({s for w in DW for s in w}); perm = signs[:]; rng.shuffle(perm); R = dict(zip(signs, perm))
        out["relabel"].append(heldout([[R[s] for s in w] for w in DW], DAVIS, LP, rng))
        W, fx = opaque(sample_text(held, rng), rng); out["linear_a"].append(heldout(W, fx, LP, rng))
        W, fx = opaque(sample_text(LBW, rng), rng); out["linear_b"].append(heldout(W, fx, LP, rng))
        if i % 5 == 0: print(i, {k: round(sum(x for x, n in v) / len(v), 3) for k, v in out.items()}, flush=True)
    res = {}
    for k, v in out.items():
        xs = sorted(x for x, n in v); res[k] = dict(mean_share=round(sum(xs) / len(xs), 3), lo=round(xs[int(.025 * len(xs))], 3), hi=round(xs[int(.975 * len(xs)) - 1], 3),
                                                   mean_heldout_pairs=round(sum(n for x, n in v) / len(v), 1))
    d = [x for x, n in out["disc"]]; dm = sum(d) / len(d)
    for k in ("relabel", "linear_a", "linear_b"):
        res[k]["share_of_draws_at_or_above_disc_mean"] = round(sum(x >= dm for x, n in out[k]) / len(out[k]), 3)
    res["draws"] = N
    json.dump(res, open(os.environ.get("OUT", ROOT + "/data/disc_heldout.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))
