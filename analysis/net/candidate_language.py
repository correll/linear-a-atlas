"""Into which known language could Minoan have survived? A structural screen, not a decipherment.
Each candidate language's words are written the way the Linear B syllabary writes Greek (analysis/net/lbspell.py: open
CV syllables, final and pre-consonantal s, m, n, r dropped, other clusters with a dummy vowel, l -> r, voiced and
aspirated stops merged). The same word-type signatures are then measured on Linear A, Linear B (Knossos, Pylos) and
every candidate, each on m word types drawn without replacement (NRES draws), so all corpora are compared at one size:
  ending_entropy   entropy of word-final signs minus that of word-internal signs (3+ sign words), bits
  eo_last_first    share of e/o vowels in the last sign over that in the first sign
  vowel_initial    share of word types that begin with a bare vowel sign
  length           mean signs per word type
  vowel shares     share of a, e, i, o, u among all syllables (5 numbers)
  (distance_structural uses only ending_entropy, vowel_initial, length and affix_balance)
  affix balance    prefix pairs (w, s-w) over suffix pairs (w, w-s), each over a position-shuffled baseline
                   (fewer draws, NBAL, because each needs NP shuffles)
The pipeline check comes first: Homeric Greek (Iliad, Perseus) put through the spelling rules should land next to
Linear B Knossos and Pylos, not next to Linear A. Distance = Euclidean distance between mean signatures, each measure
scaled by its spread across the Linear B draws. Corpora are 'running text' (inflected forms as used) or 'lemma list'
(dictionary forms only, which lack inflectional endings); the Hittite pair (running text and lemma list) shows how much
that difference alone moves a language. Control languages with no claimed tie to Minoan (Universal Dependencies treebanks: Basque, Turkish, Finnish,
Hungarian, Latin, Akkadian, Indonesian, Georgian, Arabic, Tamil, Coptic) show how close an unrelated language lands by
chance. Writes data/candidate_language.json."""
import os, sys, json, math, random, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
sys.path.insert(0, ROOT + "/analysis/net")
from candidate_corpora import C, KIND
NRES = int(os.environ.get("NRES", 10000)); NBAL = int(os.environ.get("NBAL", 200)); NP = int(os.environ.get("NP", 20))
STREAM = os.environ.get("STREAM", "")
def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values()) if n else 0
def vow(x): return x[-1] if x and x[-1] in "AEIOU" else None
def sig(V):
    W = [w for w in V if len(w) >= 3]
    ee = H(collections.Counter(w[-1] for w in W)) - H(collections.Counter(x for w in W for x in w[1:-1]))
    f = np.mean([vow(w[0]) in ("E", "O") for w in W]); l = np.mean([vow(w[-1]) in ("E", "O") for w in W])
    vi = np.mean([w[0] in ("A", "E", "I", "O", "U") for w in V]); L = np.mean([len(w) for w in V])
    vc = collections.Counter(vow(x) for w in V for x in w); n = sum(vc[v] for v in "AEIOU")
    return [ee, l / f if f else float("nan"), vi, L] + [vc[v] / n for v in "AEIOU"]
STRUCT = [0, 2, 3, 9]
NAMES = ["ending_entropy", "eo_last_first", "vowel_initial", "length", "share_a", "share_e", "share_i", "share_o", "share_u"]
def counts(V):
    S = set(V); p = s = 0
    for w in S:
        if len(w) >= 3: p += w[1:] in S; s += w[:-1] in S
    return p, s
def pseudo(V, r):
    by = collections.defaultdict(list)
    for w in sorted(V): by[len(w)].append(list(w))
    out = set()
    for L, ws in by.items():
        cols = [[w[i] for w in ws] for i in range(L)]
        for c in cols: r.shuffle(c)
        out |= {tuple(c[j] for c in cols) for j in range(len(ws))}
    return out
def balance(V, r):
    p, s = counts(V); P = [counts(pseudo(V, r)) for _ in range(NP)]
    ep = p / max(np.mean([x[0] for x in P]), .5); es = s / max(np.mean([x[1] for x in P]), .5)
    return ep / es if es else float("nan")
def summ(v):
    v = np.array([x for x in v if x == x]); return dict(mean=round(float(v.mean()), 3), p5=round(float(np.percentile(v, 5)), 3), p95=round(float(np.percentile(v, 95)), 3)) if len(v) else None
res = {"draws": NRES, "balance_draws": NBAL, "shuffles": NP, "tiers": {}}
SD = None
for M in (int(os.environ.get("M1", 100)), len(C["Linear A"])):
    tier = {}; keep = [k for k, V in C.items() if len(V) >= M]; DRAWS = {}
    for k in keep:
        rng = random.Random(f"{k}:{M}" + STREAM); V = C[k]
        D = np.array([sig(rng.sample(V, M)) for _ in range(NRES if len(V) > M else 1)])
        B = [balance(rng.sample(V, M) if len(V) > M else V, rng) for _ in range(NBAL if len(V) > M else 1)]
        tier[k] = dict(kind=KIND[k], word_types=len(V), **{n: summ(D[:, i]) for i, n in enumerate(NAMES)}, affix_balance=summ(B), _mean=list(np.nanmean(D, 0)) + [float(np.nanmean(B))])
        DRAWS[k] = (D, np.array(B))
        print(M, k, len(V), [round(x, 3) for x in tier[k]["_mean"]], flush=True)
    # scale each measure by its spread across Linear B draws at the small size (pooled KN and PY sd, first tier),
    # the same scale for both tiers; distances over the measures defined for both corpora
    if SD is None:
        SD = []
        for i, n in enumerate(NAMES + ["affix_balance"]):
            s = [(tier[k][n]["p95"] - tier[k][n]["p5"]) / 3.29 for k in ("Linear B KN", "Linear B PY") if k in tier and tier[k][n]]
            SD.append(max(np.mean(s), 1e-3) if s else 1.0)
    sd = SD
    mu = {k: np.array(v["_mean"]) / np.array(sd) for k, v in tier.items()}
    def dist(a, b):
        ok = np.isfinite(a) & np.isfinite(b); return round(float(np.linalg.norm(a[ok] - b[ok]) * math.sqrt(len(a) / ok.sum())), 2)
    for k in tier:
        tier[k]["distance_to"] = {t: dist(mu[k], mu[t]) for t in ("Linear A", "Linear B KN", "Linear B PY") if t in mu}
        # vowel-free: ending entropy, vowel-initial share, length, affix balance (vowel quality depends on how each
        # script or transliteration writes vowels, e.g. cuneiform and abjads hardly write o)
        tier[k]["distance_structural"] = {t: dist(mu[k][STRUCT], mu[t][STRUCT]) for t in ("Linear A", "Linear B KN", "Linear B PY") if t in mu}
        del tier[k]["_mean"]
    # uncertainty of the ranking: pair the i-th draw of every corpus (balance draw i mod its count) and record which
    # corpus lands nearest the i-th Linear A draw; corpora with one possible draw (whole vocabulary) reuse it
    def vec(k, i):
        D, B = DRAWS[k]; return np.append(D[i % len(D)], B[i % len(B)]) / np.array(sd)
    others = [k for k in tier if k != "Linear A"]
    for key, idx in (("nearest_share", slice(None)), ("nearest_share_structural", STRUCT)):
        win = collections.Counter()
        for i in range(NRES):
            a = vec("Linear A", i)[idx]; d = {k: dist(vec(k, i)[idx], a) for k in others}; win[min(d, key=d.get)] += 1
        for k in others: tier[k][key] = round(win[k] / NRES, 4)
    res["tiers"][f"m={M}"] = dict(scale_sd=dict(zip(NAMES + ["affix_balance"], [round(float(x), 4) for x in sd])), corpora=tier)
    print(json.dumps({k: v["distance_to"] for k, v in tier.items()}, indent=0), flush=True)
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/candidate_language.json", "w"), indent=1)
