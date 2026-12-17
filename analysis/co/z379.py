"""Z379 (key data/z379_key.json): ties through shared words and rooms with a longer search, in both directions. Model, weights and search as in
co/factor_graph_lb.py (weights tuned on the other site: 2 and 0.5 from Knossos, 2 and 1 from Pylos), but 5 restarts of 40 sweeps and ten seeds, of
which the state with the highest score is taken; interval from resampling whole hands. At Pylos also by sets of tied words. Writes data/z379_result.json."""
import os, sys, io, json, re, random, contextlib, collections
from concurrent.futures import ProcessPoolExecutor
import numpy as np
os.environ.update(NORELIG="1", RESTARTS="5", SWEEPS="40"); [os.environ.pop(k, None) for k in ("HUB", "CONC", "TIEKEY")]
ROOT = os.environ["ATLAS_ROOT"]; sys.path[:0] = [ROOT + "/analysis", ROOT + "/analysis/co"]; SEEDS = range(3790, 3800)
src = open(ROOT + "/analysis/co/factor_graph_lb.py").read().split("GRID_C = ")[0]; a = "return best[1]"; assert src.count(a) == 1 and src.count("D.append(dict(site=") == 1
src = src.replace(a, "return best").replace("D.append(dict(site=", 'D.append(dict(id=d.id, hand=getattr(d.meta, "scribe", None), site='); F = {"__name__": "fg"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "fg", "exec"), F)
def docs(site, part):
    T = [dict(x) for x in F["D"] if x["site"] == site]; on = collections.defaultdict(list); [on[w].append(x["truth"]) for x in T for w in x["words"]]
    top = lambda w: max(collections.Counter(on[w]).values()) / len(on[w]); keep = {"all words": lambda w: True, "on 20 tablets or fewer": lambda w: len(on[w]) <= 20, "on more than 20": lambda w: len(on[w]) > 20, "on more than 20, at least 70% of one kind": lambda w: len(on[w]) > 20 and top(w) >= .7}[part]
    for x in T: x["words"] = sorted(w for w in x["words"] if keep(w))   # sorted: no dependence on hash order
    return T
def job(a):
    site, part, c, e, seed = a; other = "KN" if site == "PY" else "PY"; T = docs(site, part); L = F["calib"]([x for x in F["D"] if x["site"] == other]); E, g = F["infer"](T, L, 1.0, c, e, seed); return a, E, [int(k == x["truth"]) for k, x in zip(g, T)]
if __name__ == "__main__":
    W = {"PY": (2.0, .5), "KN": (2.0, 1.0)}; J = [(s, p, *W[s], z) for s, p in [("PY", "all words"), ("KN", "all words"), ("PY", "on 20 tablets or fewer"), ("PY", "on more than 20"), ("PY", "on more than 20, at least 70% of one kind")] for z in SEEDS]; R = collections.defaultdict(list)
    with ProcessPoolExecutor(6) as ex:
        for a, E, h in ex.map(job, J): R[a[:2]].append((E, a[4], h))
    out = dict(test="Z379", restarts=5, sweeps=40, seeds=len(SEEDS), cells={}); rng = np.random.default_rng(379)
    for (s, p), v in R.items():
        T = docs(s, p); L = F["calib"]([x for x in F["D"] if x["site"] != s]); base = np.array([max(F["GEN"], key=lambda k: L[x["sig"]][k]) == x["truth"] for x in T], float); E, z, h = max(v, key=lambda x: (x[0], -x[1])); d = np.array(h, float) - base
        U = collections.defaultdict(list); [U[str(x["hand"]) if x["hand"] else x["id"]].append(i) for i, x in enumerate(T)]; ks = sorted(U); su = np.array([d[U[k]].sum() for k in ks]); nu = np.array([len(U[k]) for k in ks]); I = np.concatenate([(lambda q: su[q].sum(1) / nu[q].sum(1))(rng.integers(0, len(ks), (1000, len(ks)))) for _ in range(10)]); o = np.argsort(-su)
        out["cells"][f"{s} | {p}"] = dict(tablets=len(T), from_signs=round(float(base.mean()), 4), right=round(float(np.mean(h)), 4), gain=round(float(d.mean()), 4), ci95=[round(float(q), 4) for q in np.quantile(I, [.025, .975])], over_seeds=[round(float(min(np.mean(x[2]) for x in v)), 4), round(float(max(np.mean(x[2]) for x in v)), 4)], score=[round(min(x[0] for x in v), 1), round(E, 1)], net_tablets=int(d.sum()), largest_hands={ks[i]: int(su[i]) for i in o[:3]}, gain_without_largest=round(float((d.sum() - su[o[0]]) / (len(T) - nu[o[0]])), 4))
    c = out["cells"]; p, k = c["PY | all words"], c["KN | all words"]; out["verdict"] = "PASSES AT BOTH SITES" if min(p["ci95"][0], k["ci95"][0]) > 0 else "PASSES AT PYLOS ONLY" if p["ci95"][0] > 0 else "PASSES AT KNOSSOS ONLY" if k["ci95"][0] > 0 else "NOT SHOWN"
    out["predictions"] = dict(P1=p["gain"] >= .044, P2=k["gain"] < .01, P3=c["PY | on more than 20"]["gain"] >= .8 * p["gain"]); json.dump(out, open(ROOT + "/data/z379_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
