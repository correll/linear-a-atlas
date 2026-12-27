"""How many pairs are enough? Two descriptive runs for the preprint on disc.html (not planned in advance).
1 needed: the score the Disc needs to beat its controls (15 values on random signs, settings of disc_power_disc.py) at p < 0.05 and < 0.01.
2 length: texts of n words from a readable script, all sign values hidden, fitted with nothing fixed. Known words: about 995 distinct
  words of Linear B documents (as many as Linear A has) or 70% of the Linear A documents; the text comes from other documents, words
  drawn without replacement. The best of 8 searches is compared with the correct reading. 'wrong_wins': the search finds a reading with
  more pairs than the correct one and with fewer than half of the signs right. 'from_truth': a search at low temperature started from the
  correct reading, to see whether the correct reading is itself stable. 'recovered': the best reading has at least half of the signs right.
  More search can only find better wrong readings, so the lengths near the change-over get 4 and 16 times the steps (effort) and 40
  texts; where a wrong reading wins every time at effort 1, more search cannot change that.
Writes data/disc_length.json (about four minutes on 11 cores)."""
import collections, ctypes, json, math, os, random, re, subprocess, tempfile
from multiprocessing import Pool
import numpy as np, disc_davis49 as D
aegean = D.aegean; HERE = os.path.dirname(os.path.abspath(__file__))
def lb():
    out = []
    for d in aegean.load("damos"):
        w = [tuple(t.text.split("-")) for t in d.tokens if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?⌞⌟̣]", t.text)]
        if w: out.append(w)
    return out
def init(a, b):
    global L, C; D.init(a); L = ctypes.CDLL(b); L.fit.argtypes = [ctypes.c_int]*4 + [ctypes.c_void_p]*4 + [ctypes.c_double, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p]
    C = {"lb": lb(), "la": [w for w in ([w for w in d if len(w) > 1] for d in D.DOCS) if w]}
def null(a):
    tx, an, la, K, s = a; D.STEPS, D.RESTARTS = 30000, 2
    return D.stats(tx, D.fit(tx, D.relabelled(tx, an, random.Random(s)), la[0], K, s), la)[0]
def length(a):
    k, n, i, effort, nfix = (*a, 0)[:5]; nk = a[5] if len(a) > 5 else 995; docs = C[k][:]; r = random.Random(f"{k}{n}/{i}"); r.shuffle(docs)
    F = collections.Counter(s for d in C[k] for w in d for s in w); vals = [v for v, c in F.most_common() if c >= 3][:87 if k == "lb" else 65]; vi = {v: j for j, v in enumerate(vals)}; nv = len(vals)
    ok = lambda w: all(s in vi for s in w); known = set(); j = 0
    while (j < .7 * len(docs)) if k == "la" else len(known) < nk: known |= {w for w in docs[j] if ok(w)}; j += 1
    words = r.sample([w for d in docs[j:] for w in d if ok(w)], n); A = np.zeros((nv, nv), np.uint8)
    for w in known:
        for x, y in zip(w, w[1:]): A[vi[x], vi[y]] = 1
    sg = sorted({s for w in words for s in w}); ix = {s: q for q, s in enumerate(sg)}; P = sorted({(ix[x], ix[y]) for w in words for x, y in zip(w, w[1:])})
    pa, pb = (np.array(z, np.int32) for z in zip(*P)); tr = np.array([vi[s] for s in sg], np.int32); ns = len(sg); nfree = ns - nfix
    if nfix:  # the fixed signs, chosen at random, go last
        q = r.sample(range(ns), ns); back = np.argsort(q); pa, pb, tr = back[pa].astype(np.int32), back[pb].astype(np.int32), tr[q]
    rest = [v for v in range(nv) if v not in set(tr[nfree:].tolist())]; rnd = lambda: np.concatenate([np.array(r.sample(rest, nfree), np.int32), tr[nfree:]]).astype(np.int32)
    def f(st, T0, seed):
        o = np.zeros(ns, np.int32); b = L.fit(ns, nfree, nv, len(P), pa.ctypes.data, pb.ctypes.data, A.ctypes.data, st.ctypes.data, T0, 400000 * effort, seed, o.ctypes.data); return b, float((o == tr)[:nfree].mean())
    best = max(f(rnd(), 3., s + 1) for s in range(8)); near = max(f(tr.copy(), .6, s + 99) for s in range(4))
    if len(a) >= 5:  # pairs with a free sign; how many a correct and a random reading finds; size of the key
        u = (pa < nfree) | (pb < nfree); return ns, len(P), int(A[tr[pa], tr[pb]].sum()), *best, *near, int(u.sum()), float(A[tr[pa], tr[pb]][u].mean()), float(np.mean([A[m[pa], m[pb]][u].mean() for m in (rnd() for _ in range(200))])), (math.lgamma(nv - nfix + 1) - math.lgamma(nv - ns + 1)) / math.log(2)
    return ns, len(P), int(A[tr[pa], tr[pb]].sum()), *best, *near
if __name__ == "__main__":
    t = tempfile.mkdtemp(); so = []
    for c in ("disc_davis49", "disc_length"): so.append(f"{t}/{c}.so"); subprocess.check_call(["cc", "-O2", "-shared", "-fPIC", "-o", so[-1], f"{HERE}/{c}.c"])
    la = D.prep([w for d in D.DOCS for w in d]); tx = D.text(D.DW); ix = {s: i for i, s in enumerate(tx["signs"])}; an = {ix[s]: D.VI[v] for s, v in D.SHAPE15.items()}
    runs = [("lb", n, 1, 100) for n in (61, 120, 180)] + [("lb", 240, 4, 100), ("lb", 360, 1, 100), ("lb", 360, 4, 100)] + [("lb", n, 16, 40) for n in (300, 360, 420, 480, 600)] + [("la", n, 1, 100) for n in (61, 120, 180, 240)]; out = dict(needed={}, length=[])
    with Pool(11, init, so) as p:
        for K in (0, 4):
            x = p.map(null, [(tx, an, la, K, r + 1) for r in range(5000)], 50); out["needed"][f"K{K}"] = {q: next(s for s in range(200) if D.pval(s, x) < float(q)) for q in ("0.05", "0.01")}
        jobs = sorted(((k, n, i, e) for k, n, e, m in runs for i in range(m)), key=lambda a: -a[1] * a[3]); J = dict(zip(jobs, p.map(length, jobs, 1)))
    for k, n, e, m in runs:
        ns, N, tr, b, br, w, wr = np.array([J[k, n, i, e] for i in range(m)], float).T
        out["length"].append(dict(script=k, words=n, effort=e, texts=m, pairs=round(float(N.mean()), 1), correct_share=round(float((tr / N).mean()), 3), fit_share=round(float((b / N).mean()), 3), fit_right=round(float(br.mean()), 3), wrong_wins=round(float(((b > tr) & (br < .5)).mean()), 3), recovered=round(float((br >= .5).mean()), 3), from_truth_right=round(float(wr.mean()), 3)))
    json.dump(out, open(os.environ.get("OUT", D.ROOT + "/data/disc_length.json"), "w"), indent=1); print(out["needed"]); [print(x) for x in out["length"]]
