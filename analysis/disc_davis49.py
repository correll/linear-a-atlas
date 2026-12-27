"""Phaistos Disc with Davis's own 45 sign values (Annual of the British School at Athens, online 2 Dec 2026, Table 49).

PLAN, fixed and committed before any run.
Davis started from 15 shape matches (his Table 1), changed 4 of them and chose the other 30 values so that as many of
the 115 distinct word-internal sign pairs as possible occur in Linear A; he reports 108 (94%).
Part 0 (check, no test): his 45 values scored on our Linear A corpus.
Control for all tests: the same Disc text with its signs relabelled at random, so that the 15 shape-based values sit on
  arbitrary signs, then fitted with the same freedom (45 distinct values, up to 4 of the 15 shape values given up).
  Same words, repeats and number of pairs; only the shape matches lose their place.
T1 fit      our fit of the real Disc (same search and effort) against the relabelled fits: pairs attested.
T2 trios    distinct three-sign sequences attested inside Linear A words, under Davis's values, against relabelled fits.
T3 place    how well each value's share of word-initial and of word-final uses on the Disc agrees with Linear A (mean of
            the two correlations, signs with 3+ uses on the Disc), under Davis's values, against relabelled fits.
  T2 and T3 were not what the values were chosen for (he used one trio, a-du-re; excluded from T2 by hand).
Pass: p < 0.05/3 = 0.0167. Any pass counts as support for Davis's hypothesis; no pass = no support beyond the fitting.
Also reported, not tests: T2 and T3 for our own fit of the real Disc; K = 0 (no shape value given up).
Power and false alarms: the same three tests on 60 Disc-sized Linear A texts (documents held out, 15 true anchors; pairs
  from the other documents) and on 60 Disc-sized Knossos Linear B texts (15 true anchors), 200 relabellings each; the
  share of texts passing at p < 0.05 is reported. A failure is informative only for a test that the Linear A texts
  pass at least half of the time.
Writes data/disc_davis49.json."""
import json, random, collections, ctypes, subprocess, tempfile, os, re, sys
from multiprocessing import Pool
import numpy as np, aegean
ROOT = os.environ.get("ATLAS_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAVIS49 = {"01": "TU", "02": "A", "03": "TA₂", "04": "RO", "05": "RA₂", "06": "RU", "07": "TI", "08": "I", "09": "DU", "10": "U", "11": "TO", "12": "KA", "13": "SE", "14": "DI", "15": "NE", "16": "KI", "17": "SI", "18": "NU", "19": "DA", "20": "O", "21": "WA", "22": "SA", "23": "NA", "24": "RA", "25": "TA", "26": "RI", "27": "RE", "28": "QI", "29": "MA", "30": "KO", "31": "KU", "32": "MI", "33": "PA", "34": "PI", "35": "TE", "36": "NI", "37": "*301", "38": "QE", "39": "JA", "40": "SU", "41": "QA", "42": "DE", "43": "WI", "44": "ZA", "45": "JU"}
SHAPE15 = {"19": "DA", "08": "I", "12": "QE", "16": "KI", "31": "KU", "29": "MA", "23": "NA", "36": "NI", "34": "PI", "38": "KA", "22": "SA", "25": "*86", "35": "TE", "07": "TI", "45": "RA₂"}
KMAX, STEPS, RESTARTS, NREL, NTXT, NREL2 = 4, 100000, 3, 5000, 60, 200
DISC = json.load(open(ROOT + "/data/disc_text.json"))
DW = [[s.zfill(2) for s in g if s not in ("46", "??")] for side in ("side_a", "side_b") for g in DISC[side]]
LENS = [len(w) for w in DW]
DOCS = [[tuple(w.signs) for w in d.words if len(w.signs) >= 1] for d in aegean.load("lineara")]; DOCS = [d for d in DOCS if d]
FREQ = collections.Counter(s for d in DOCS for w in d for s in w)
VALUES = [v for v, c in FREQ.most_common() if (c >= 3 and not v.startswith("*")) or v in ("*86", "*301", "QI")]   # QI is rare here but one of his values
VI = {v: i for i, v in enumerate(VALUES)}; NV = len(VALUES)
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
def lbsign(s): return re.sub(r"(?<=[A-Z])(\d)$", lambda m: m.group(1).translate(SUB), s.upper())
def lbwords():
    return [tuple(lbsign(x) for x in t.text.split("-")) for d in aegean.load("damos") if d.id[:2] == "KN" for t in d.tokens
            if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?⌞⌟̣]", t.text)]
LIB = None
def init(path):
    global LIB; LIB = ctypes.CDLL(path); LIB.fit.argtypes = [ctypes.c_int]*3 + [ctypes.c_void_p]*4 + [ctypes.c_int]*3 + [ctypes.c_uint64, ctypes.c_void_p]
def prep(words):
    """Linear A side: attested pairs, trios, initial and final shares per value (distinct words)"""
    A = np.zeros((NV, NV), np.uint8); tri = set(); n = np.zeros((NV, 3))
    for w in set(words):
        for a, b in zip(w, w[1:]):
            if a in VI and b in VI: A[VI[a], VI[b]] = 1
        for t in zip(w, w[1:], w[2:]):
            if all(x in VI for x in t): tri.add(tuple(VI[x] for x in t))
        if len(w) > 1:
            for i, x in enumerate(w):
                if x in VI: n[VI[x]] += (1, i == 0, i == len(w) - 1)
    pos = (n[:, 1:] + (n[:, 1:].sum(0) / n[:, 0].sum())) / (n[:, :1] + 1)
    return A, tri, pos
def text(words):
    signs = sorted({s for w in words for s in w}); ix = {s: i for i, s in enumerate(signs)}; W = [[ix[s] for s in w] for w in words]
    P = sorted({p for w in W for p in zip(w, w[1:])}); T = sorted({t for w in W for t in zip(w, w[1:], w[2:])})
    n = np.zeros((len(signs), 3))
    for w in W:
        if len(w) > 1:
            for i, x in enumerate(w): n[x] += (1, i == 0, i == len(w) - 1)
    keep = np.where(n[:, 0] >= 3)[0]
    return dict(signs=signs, pa=np.array([p[0] for p in P], np.int32), pb=np.array([p[1] for p in P], np.int32), T=T, keep=keep, pos=n[keep, 1:] / n[keep, :1])
def stats(tx, m, la, skip=()):
    A, tri, pos = la; m = np.asarray(m); q = pos[m[tx["keep"]]]
    return (int(A[m[tx["pa"]], m[tx["pb"]]].sum()), sum(tuple(int(m[x]) for x in t) in tri for t in tx["T"] if t not in skip),
            float(np.mean([np.corrcoef(tx["pos"][:, k], q[:, k])[0, 1] for k in (0, 1)])))
def fit(tx, anchor, A, K, seed):
    ns = len(tx["signs"]); an = np.full(ns, -1, np.int32); out = np.zeros(ns, np.int32)
    for i, v in anchor.items(): an[i] = v
    A = np.ascontiguousarray(A); LIB.fit(ns, NV, len(tx["pa"]), tx["pa"].ctypes.data, tx["pb"].ctypes.data, A.ctypes.data, an.ctypes.data, K, STEPS, RESTARTS, seed, out.ctypes.data)
    return out
def relabelled(tx, anchor, rng):
    at = rng.sample(range(len(tx["signs"])), len(anchor)); return dict(zip(at, anchor.values()))
def null_job(a):
    tx, anchor, la, K, seed, skip = a; rng = random.Random(seed)
    return stats(tx, fit(tx, relabelled(tx, anchor, rng), la[0], K, seed), la, skip)
def pval(obs, null): return (sum(x >= obs for x in null) + 1) / (len(null) + 1)
def text_job(a):
    kind, i, lbw = a; rng = random.Random(f"{kind}{i}"); docs = DOCS[:]; rng.shuffle(docs); cut = int(.7 * len(docs))
    la = prep([w for d in docs[:cut] for w in d]); src = [w for d in docs[cut:] for w in d if len(w) > 1] if kind == "la" else lbw
    by = collections.defaultdict(list)
    for w in src: by[min(len(w), 5)].append(w)
    tx = text([list(rng.choice(by[min(L, 5)])) for L in LENS]); cand = [j for j, s in enumerate(tx["signs"]) if s in VI]
    if len(tx["signs"]) > NV: return None
    anchor = {j: VI[tx["signs"][j]] for j in rng.sample(cand, 15)}
    obs = stats(tx, fit(tx, anchor, la[0], KMAX, i + 1), la); null = [null_job((tx, anchor, la, KMAX, 7000 * i + r + 1, ())) for r in range(NREL2)]
    return [pval(o, [n[k] for n in null]) for k, o in enumerate(obs)]
if __name__ == "__main__":
    tmp = tempfile.mkdtemp(); so = tmp + "/fit.so"; subprocess.check_call(["cc", "-O2", "-shared", "-fPIC", "-o", so, os.path.dirname(os.path.abspath(__file__)) + "/disc_davis49.c"]); init(so)
    la = prep([w for d in DOCS for w in d]); tx = text(DW); ix = {s: i for i, s in enumerate(tx["signs"])}
    miss = [v for v in DAVIS49.values() if v not in VI]; assert not miss, miss
    dm = [VI[DAVIS49[s]] for s in tx["signs"]]; anchor = {ix[s]: VI[v] for s, v in SHAPE15.items()}
    adure = {t for t in tx["T"] if [DAVIS49[tx["signs"][x]] for x in t] == ["A", "DU", "RE"]}
    dav = stats(tx, dm, la, adure); own = [stats(tx, fit(tx, anchor, la[0], KMAX, 900 + r), la, adure) for r in range(50)]; own0 = [stats(tx, fit(tx, anchor, la[0], 0, 900 + r), la, adure)[0] for r in range(50)]
    unatt = [f"{DAVIS49[tx['signs'][a]]}-{DAVIS49[tx['signs'][b]]}" for a, b in zip(tx["pa"], tx["pb"]) if not la[0][dm[a], dm[b]]]
    with Pool(6, init, (so,)) as p:
        null = p.map(null_job, [(tx, anchor, la, KMAX, 10_000 + r, adure) for r in range(NREL)], 50)
        null0 = [x[0] for x in p.map(null_job, [(tx, anchor, la, 0, 50_000 + r, adure) for r in range(NREL)], 50)]
        lbw = lbwords(); power = {k: [x for x in p.map(text_job, [(k, i, lbw if k == "lb" else None) for i in range(NTXT)], 1) if x] for k in ("la", "lb")}
    own_mean = [float(np.mean([o[k] for o in own])) for k in range(3)]; q = lambda v: [round(float(x), 3) for x in np.percentile(v, [2.5, 50, 97.5])]
    N = [[n[k] for n in null] for k in range(3)]
    res = dict(values_allowed=NV, distinct_pairs=len(tx["pa"]), trios=len(tx["T"]) - len(adure), place_signs=len(tx["keep"]),
               davis=dict(pairs=dav[0], trios=dav[1], place=round(dav[2], 3), pairs_not_attested_here=unatt),
               own_fit_mean=[round(x, 3) for x in own_mean], relabelled_2p5_50_97p5=dict(pairs=q(N[0]), trios=q(N[1]), place=q(N[2])), relabelled_max_pairs=max(N[0]),
               relabelled_at_or_above_davis_pairs=sum(x >= dav[0] for x in N[0]), runs=NREL,
               p=dict(T1_fit=pval(own_mean[0], N[0]), T2_trios=pval(dav[1], N[1]), T3_place=pval(dav[2], N[2])),
               own_fit_p=dict(trios=pval(own_mean[1], N[1]), place=pval(own_mean[2], N[2])),
               K0=dict(own_mean=float(np.mean(own0)), relabelled=q(null0), p=pval(float(np.mean(own0)), null0)),
               pass_rate_at_05={k: dict(texts=len(v), **{t: round(float(np.mean([x[j] < .05 for x in v])), 3) for j, t in enumerate(("fit", "trios", "place"))}) for k, v in power.items()})
    json.dump(res, open(os.environ.get("OUT", ROOT + "/data/disc_davis49.json"), "w"), ensure_ascii=False, indent=1); print(json.dumps(res, ensure_ascii=False, indent=1))
