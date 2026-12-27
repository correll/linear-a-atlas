"""Shannon's estimate of the text needed, applied to the pair count of disc.html, and a test of it.
Shannon (1949): a solution becomes unique when the information in the text exceeds the entropy of the key.
Key: log2 of the number of ways to give the free signs distinct values. Information per pair (Kullback-Leibler): s log2(s/r) +
(1-s) log2((1-s)/(1-r)), s and r the shares of pairs that a correct and a random reading finds. Only pairs with a free sign count.
Ratio = pairs x information / key.
Written down before the run: (1) in every condition with a ratio below 1 a wrong reading wins (more pairs than the correct one, fewer
than half of the free signs right) in more than half of the texts; (2) the change-over (correct reading found in half of the texts)
lies at a ratio of 1 or more, not below; (3) conditions with different lengths and numbers of fixed signs fall on one curve
of the ratio (Spearman correlation of ratio and share found above 0.9). The ratio is a lower bound, not an exact threshold, because pairs that
share a sign are not independent.
Conditions: texts of 61, 120 and 240 words, 0 to 40 signs fixed at their correct values (random signs), 4 times the basic search effort,
40 texts each; the runs with nothing fixed of disc_length.py are added. Writes data/disc_shannon.json (about 3 minutes on 10 cores)."""
import json, math, os, subprocess, tempfile
from multiprocessing import Pool
import numpy as np, disc_length as Z
D = Z.D; NT = 40
def info(s, r): return s * math.log2(s / r) + (1 - s) * math.log2((1 - s) / (1 - r))
def theory(a): return Z.length((a[0], a[1], a[2], 0, a[3]))
def key(nv, ns, k): return (math.lgamma(nv - k + 1) - math.lgamma(nv - ns + 1)) / math.log(2)
if __name__ == "__main__":
    t = tempfile.mkdtemp(); so = []
    for c in ("disc_davis49", "disc_length"): so.append(f"{t}/{c}.so"); subprocess.check_call(["cc", "-O2", "-shared", "-fPIC", "-o", so[-1], f"{Z.HERE}/{c}.c"])
    cond = [(s, 61, k) for s in ("la", "lb") for k in (0, 10, 15, 20, 25, 30, 35)] + [("lb", 120, k) for k in (0, 15, 30, 40)] + [("lb", 240, k) for k in (0, 15, 30)]
    old = [(q["script"], q["words"], q["effort"], q["texts"]) for q in json.load(open(D.ROOT + "/data/disc_length.json"))["length"]]; best = {}
    for s, n, e, m in old: best[s, n] = max(best.get((s, n), (0, 0)), (e, m))
    jobs = sorted(((s, n, i, 4, k) for s, n, k in cond for i in range(NT)), key=lambda a: -a[1]); lens = sorted(best); tj = [(s, n, i, 0) for s, n in lens for i in range(NT)]
    with Pool(10, Z.init, so) as p: R = dict(zip(jobs, p.map(Z.length, jobs, 1))); T = dict(zip(tj, p.map(theory, tj, 1)))
    def row(s, n, k, L):
        m = np.array(L, float); ns, N, tr, b, br, w, wr, u, c, r, H = m.T; i = info(c.mean(), r.mean())
        return dict(script=s, words=n, fixed=k, pairs=round(float(N.mean()), 1), free_pairs=round(float(u.mean()), 1), correct=round(float(c.mean()), 3), random=round(float(r.mean()), 3), bits_per_pair=round(i, 3), key_bits=round(float(H.mean()), 1), ratio=round(float(u.mean()) * i / float(H.mean()), 3)), (b, tr, br)
    out = dict(texts=NT, conditions=[], lengths=[])
    for s, n, k in cond:
        q, (b, tr, br) = row(s, n, k, [R[s, n, i, 4, k] for i in range(NT)]); q.update(wrong_wins=round(float(((b > tr) & (br < .5)).mean()), 3), found=round(float((br >= .5).mean()), 3), right=round(float(br.mean()), 3)); out["conditions"].append(q)
    LJ = json.load(open(D.ROOT + "/data/disc_length.json"))["length"]
    for s, n in lens:
        q, _ = row(s, n, 0, [T[s, n, i, 0] for i in range(NT)]); m = next(x for x in LJ if (x["script"], x["words"], x["effort"]) == (s, n, best[s, n][0])); q.update(wrong_wins=m["wrong_wins"], found=m["recovered"], right=m["fit_right"]); out["lengths"].append(q)
    allq = [q for q in out["conditions"] if not (q["fixed"] == 0)] + out["lengths"]; rank = lambda v: np.argsort(np.argsort(v)); x, y = [q["ratio"] for q in allq], [q["found"] for q in allq]
    def avg(v): v = np.array(v); return np.array([((v < a).sum() + ((v == a).sum() - 1) / 2) for a in v])
    out["spearman"] = round(float(np.corrcoef(avg(x), avg(y))[0, 1]), 3)
    la = next(q for q in out["lengths"] if q["script"] == "la" and q["words"] == 61); i = la["bits_per_pair"]; ns, nv, P = 45, 65, 115
    out["disc"] = dict(bits_per_pair=i, key_bits=round(key(nv, ns, 0), 1), text_bits=round(P * i, 1), pairs_needed=round(key(nv, ns, 0) / i), key_bits_15=round(key(nv, ns, 15), 1), pairs_needed_15=round(key(nv, ns, 15) / i), fixed_needed=next(k for k in range(46) if key(nv, ns, k) <= P * i))
    json.dump(out, open(os.environ.get("OUT", D.ROOT + "/data/disc_shannon.json"), "w"), indent=1)
    for q in out["lengths"] + out["conditions"]: print(*(q[z] for z in ("script", "words", "fixed", "pairs", "free_pairs", "correct", "random", "bits_per_pair", "key_bits", "ratio", "wrong_wins", "found", "right")))
    print(out["spearman"], out["disc"])
