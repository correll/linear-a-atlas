"""Do hands keep to their goods? (key data/goods_by_hand_key.json) Chance-corrected agreement of two tablets by one hand on
the class of goods, one class per tablet, as the exact expectation over which class is picked. Haghia Triada against
samples of the Mycenaean archives with its profile of hands, and against its own hands shuffled. The result does not depend
on the order of the documents. Writes data/goods_by_hand.json. Reads the tablets as net/specialisation.py does."""
import os, sys, json, random, contextlib, io
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; N = 10000; NS = 100000
s = open(ROOT + "/analysis/net/specialisation.py").read(); s = s[:s.index("res = {}\nfor la, T in LA.items()")]; g = {"__name__": "x", "__file__": ROOT + "/analysis/net/specialisation.py"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(s, "specialisation", "exec"), g)
key = lambda t: (t[0], sorted(t[2]), sorted(t[1]))
def prep(T):
    C = sorted({c for t in T for c in t[2]}); P = np.array([[(c in t[2]) / len(t[2]) for c in C] for t in T]); iu = np.triu_indices(len(T), 1)
    return (P @ P.T)[iu], np.unique([t[0] for t in T], return_inverse=True)[1], iu
def kap(M, h, iu):
    q = h[iu[0]] == h[iu[1]]; a, b = M[q].mean(), M[~q].mean(); return float((a - b) / (1 - b))
def agree(T): return kap(*prep(T))
def sample(name, prof, n=N):
    g["rng"] = random.Random("goods_by_hand " + name); T = [t for t in g["LB"][name] if t[2]]; f = g["matched_relaxed" if " " in name else "matched"]
    return np.array([agree(f(T, prof)) for _ in range(n)])
if __name__ == "__main__":
    T = sorted((t for t in g["LA"]["HT"] if t[2]), key=key); prof = g["profile"](T); M, h, iu = prep(T); k = kap(M, h, iu); r3 = lambda x: round(float(x), 4)
    out = dict(haghia_triada=dict(tablets=len(T), hands=len(prof), kappa=r3(k), profile=prof), archives={})
    for name in ("KN", "PY", "PY Room 8", "KN I3"):
        v = sample(name, prof); out["archives"][name] = dict(samples=N, mean=r3(v.mean()), p5=r3(np.percentile(v, 5)), p95=r3(np.percentile(v, 95)), lowest=r3(v.min()), at_or_below_haghia_triada=int((v <= k).sum())); print(name, out["archives"][name], flush=True)
    rng = np.random.default_rng(339); z = np.array([kap(M, rng.permutation(h), iu) for _ in range(NS)]); out["shuffled_hands"] = dict(draws=NS, p=round(float((1 + (z >= k).sum()) / (1 + NS)), 4), p95=r3(np.percentile(z, 95)))
    for n, f in (("with_total", lambda t: "KU-RO" in t[1]), ("without_total", lambda t: "KU-RO" not in t[1])): Q = [t for t in T if f(t)]; out[n] = dict(tablets=len(Q), hands=len({t[0] for t in Q}), same_hand_pairs=int(sum(a[0] == b[0] for i, a in enumerate(Q) for b in Q[:i])), kappa=r3(agree(Q)))
    out["no_departments"] = all(k < a["p5"] for a in out["archives"].values()); out["tie_shown"] = out["shuffled_hands"]["p"] < .05
    json.dump(out, open(ROOT + "/data/goods_by_hand.json", "w"), indent=1); print(out["haghia_triada"], out["shuffled_hands"], out["with_total"], out["without_total"], out["no_departments"], out["tie_shown"])
