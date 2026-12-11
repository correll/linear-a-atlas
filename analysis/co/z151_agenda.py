"""Z151 (pre-registered in CLAUDE.md): research agenda by preposterior simulation on the Z148 model.
SCEN=a|b|c|d|e|base; 5 replicates (seeds 151+r) for a-d. Writes data/_scratch/z151_<scen>.json."""
import os, sys, json, importlib, collections
import numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import z147_model as M
SCEN = os.environ.get("SCEN", "base")
def H(q): return float(-(np.where(q > 0, q * np.log(np.where(q > 0, q, 1)), 0)).sum())
def Hk(q): return H(np.stack([q[:, M.KOF == k].sum(1) for k in range(len(M.KINDS))], 1))
GIBBS = os.environ.get("GIBBS") == "1"; NREP = int(os.environ.get("NREP", "5"))
def run(**kw):
    r = M.fit(gibbs=GIBBS, sig=True, **kw); m = r["marg"] if GIBBS else r["q"]; return Hk(m), H(m)
r0 = M.fit(gibbs=GIBBS, sig=True); q0 = r0["marg"] if GIBBS else r0["q"]; qk0 = np.stack([q0[:, M.KOF == k].sum(1) for k in range(len(M.KINDS))], 1)
H0k, H0c = Hk(q0), H(q0); res = []
_pg = M.pair_gain
def pair_gain(kind, ci, cj): return M.KOF[ci] == M.KOF[cj] if kind == "same_kind" else _pg(kind, ci, cj)
for rep in range(NREP if SCEN in "abcd" else 1):
    importlib.reload(M); rng = np.random.default_rng(151 + rep)
    truth = np.array([rng.choice(len(M.KINDS), p=qk0[i] / qk0[i].sum()) for i in range(M.N)])
    kw = {}
    if SCEN == "a":
        tab = np.array([o["cls"] == "tablet" for o in M.D["occ"]]); T = rng.dirichlet(np.ones(4), size=len(M.KINDS))
        ctx = np.array([rng.choice(4, p=T[truth[w]]) if tb else 4 for w, tb in zip(M.OW, tab)])
        M.FEATS.append(("ctx", ["palace", "villa", "house", "shrine", "none"])); M.OV.append(ctx)
    elif SCEN == "b":
        M.pair_gain = pair_gain
        seal = [(i, o) for i, o in enumerate(M.D["occ"]) if o["cls"] in ("roundel", "nodulus", "hanging", "other_sealing")]
        owners = collections.defaultdict(list)
        for i, o in seal:
            w = M.WI[o["w"]]; owners[(truth[w], rng.integers(8))].append(w)
        extra = [(a, b, "same_kind", 0.5) for ws in owners.values() for a, b in zip(ws, ws[1:]) if a != b]
        orig_lore = M.lore
        def lore2(*a, **k):
            U, P = orig_lore(*a, **k); return U, P + extra
        M.lore = lore2
    elif SCEN == "c":
        r = M.fit(gibbs=False, sig=True); th = r["theta"]
        ht = [i for i, o in enumerate(M.D["occ"]) if o["site"] == "Haghia Triada"]
        newOW = M.OW[ht]; newOV = [np.array([rng.choice(len(v), p=th[f][truth[w]]) for w in newOW]) for f, (_, v) in enumerate(M.FEATS)]
        M.OW = np.concatenate([M.OW, newOW]); M.OV = [np.concatenate([a, b]) for a, b in zip(M.OV, newOV)]
        M.D = dict(M.D); M.D["occ"] = M.D["occ"] + [dict(M.D["occ"][i], doc="SIM" + M.D["occ"][i]["doc"]) for i in ht]
    elif SCEN == "d":
        kw["clamp"] = {w: M.KINDS[truth[M.WI[w]]] for w in ["RE-ZA", "A-SI-JA-KA", "A-MI", "KA-RU", "KU-RA"]}
    elif SCEN == "e":
        SG = json.load(open(M.ROOT + "/data/_scratch/z148_signatures.json"))
        import aegean, re
        VIRD = {d.id for d in aegean.load("lineara") if any(t.kind.value == "logogram" and t.text.startswith("VIR") for t in d.tokens)}
        cnt = collections.Counter(o["w"] for o in M.D["occ"] if o["doc"] in VIRD and o["slot"] == "entry" and o["nb"] == "1")
        SG["match"]["ration"] = ["person", "workers"]
        for w, n in cnt.items(): SG["counts"].setdefault(w, {})["ration"] = n
        json.dump(SG, open(M.ROOT + "/data/_scratch/z148_signatures.json", "w"), indent=1, ensure_ascii=False)
        try: hk, hc = run()
        finally:
            for w in cnt: SG["counts"][w].pop("ration", None)
            SG["match"].pop("ration"); SG["counts"] = {w: c for w, c in SG["counts"].items() if c}
            json.dump(SG, open(M.ROOT + "/data/_scratch/z148_signatures.json", "w"), indent=1, ensure_ascii=False)
        res.append(dict(rep=rep, dHk=round(H0k - hk, 3), dHc=round(H0c - hc, 3), words_with_ration=len(cnt))); print(res[-1]); break
    hk, hc = run(**kw); res.append(dict(rep=rep, dHk=round(H0k - hk, 3), dHc=round(H0c - hc, 3))); print(res[-1], flush=True)
out = dict(scenario=SCEN, H0_kind=round(H0k, 2), H0_concept=round(H0c, 2), reps=res,
           mean_dHk=round(float(np.mean([r["dHk"] for r in res])), 3), mean_dHc=round(float(np.mean([r["dHc"] for r in res])), 3))
json.dump(out, open(M.ROOT + f"/data/_scratch/z151{'g' if GIBBS else ''}_{SCEN}.json", "w"), indent=1); print(out)
