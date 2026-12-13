"""Z225 (data/z225_key.json): the cleaned corpus model (no votive emissions, NO_SOFTREG, NO_SLOT35) on the main held-out checks.
'python z225.py fit clean|cleanknown' -> data/_scratch/z225_{tag}.npz ; 'python z225.py report' -> data/z225_result.json"""
import os, sys, json, collections
os.environ["Z147_DATA"] = "/data/_scratch/z217_data.json"; os.environ["Z147_FACTORS"] = "/data/_scratch/z217_factors.json"
os.environ["NO_SOFTREG"] = "1"; os.environ["NO_SLOT35"] = "1"
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")

def setup_clean(known):
    """The cleaned model, ready to fit: returns (m, fit_kwargs)."""
    import z218_model as Q, z219_model as V, z147_model as m
    Q.setup(known, True, "clues"); V.install("wide")
    relig = frozenset(o["doc"] for o in m.D["occ"] if o["reg"] == "relig")
    return m, dict(sig=True, no_pairs=True, gibbs=False, drop_docs=relig)

if __name__ == "__main__" and sys.argv[1] == "fit":
    m, kw = setup_clean(sys.argv[2] == "cleanknown"); r = m.fit(**kw)
    np.savez(ROOT + f"/data/_scratch/z225_{sys.argv[2]}.npz", q=r["q"], lp=m.log_prior(), kof=m.KOF); sys.exit()
if __name__ == "__main__" and sys.argv[1] == "report":
    from scipy.stats import wilcoxon
    import formula_template as T
    M = json.load(open(ROOT + "/data/_scratch/z220_meta.json")); W, CON, KINDS = M["W"], M["concepts"], M["kinds"]; WI = T.WI; CI = T.CI; KN = T.KN
    def lifts(path):
        z = np.load(path); q, lp, kof = z["q"], z["lp"], z["kof"]
        with np.errstate(divide="ignore", invalid="ignore"):
            L = np.log(q) - lp
            qk = np.stack([q[:, kof == k].sum(1) for k in range(len(KINDS))], 1); pk = np.stack([np.exp(lp[:, kof == k]).sum(1) for k in range(len(KINDS))], 1)
            KL = (np.log(qk) - np.log(pk))[:, kof]
        return q, L, KL, L - KL, kof
    def pct(col, i):
        v = np.nan_to_num(col, nan=-1e9, neginf=-1e9, posinf=1e9); return float((v < v[i]).mean() + 0.5 * ((v == v[i]).sum() - 1) / len(v))
    def ranking(path):
        q, L, KLc, WL, kof = lifts(path); RELC = [c for c in CON if KINDS[kof[CI[c]]] == "religious"]; rows = []
        for w, e in KN.items():
            if w not in WI: continue
            i = WI[w]; cs = RELC if "RELIGIOUS" in e["concepts"] else [c for c in e["concepts"] if c in CI]
            p_all = np.mean([pct(L[:, CI[c]], i) for c in cs]); wk = []
            for c in cs:
                j = CI[c]; top = np.nan_to_num(KLc[:, j], nan=-1e9) >= np.median(np.nan_to_num(KLc[:, j], nan=-1e9))
                if top[i] and top.sum() > 1:
                    v = np.nan_to_num(WL[top, j], nan=-1e9, neginf=-1e9, posinf=1e9); vi = np.nan_to_num(WL[i, j], nan=-1e9, neginf=-1e9, posinf=1e9)
                    wk.append(float((v < vi).mean() + 0.5 * ((v == vi).sum() - 1) / len(v)))
            ks = {KINDS[kof[CI[c]]] for c in cs}
            rows.append(dict(word=w, kind=ks.pop() if len(ks) == 1 else "mixed", percentile=round(p_all, 3), within_kind=round(float(np.mean(wk)), 3) if wk else None))
        def summ(rs, key):
            v = np.array([r[key] for r in rs if r[key] is not None])
            if len(v) < 2: return dict(n=len(v))
            return dict(n=len(v), mean=round(float(v.mean()), 3), p=float(wilcoxon(v - 0.5, alternative="greater").pvalue) if np.any(v != 0.5) else 1.0)
        return dict(all=summ(rows, "percentile"), within_kind=summ(rows, "within_kind"),
                    by_kind={k: summ([r for r in rows if r["kind"] == k], "percentile") for k in sorted({r["kind"] for r in rows})})
    def kinds_check(q, kof):
        tot, hit = collections.Counter(), collections.Counter()
        for w in KN:
            k = T.kind_of(w)
            if not k or w not in WI: continue
            p = q[WI[w]]; kp = [p[kof == j].sum() for j in range(len(KINDS))]
            tot[k] += 1; hit[k] += KINDS[int(np.argmax(kp))] == k
        n = sum(tot.values()); acc = sum(hit.values()) / n; bal = float(np.mean([hit[k] / tot[k] for k in tot]))
        return dict(by_kind={k: f"{hit[k]}/{tot[k]}" for k in tot}, accuracy=round(acc, 3), balanced=round(bal, 3), commonest_rule=round(max(tot.values()) / n, 3), commonest_balanced=round(1 / len(tot), 3))
    res = {}
    res["C1_ranking"] = dict(clean=ranking(ROOT + "/data/_scratch/z225_clean.npz"), z220_reference="all 0.603, within kind 0.576, religious 0.876, person 0.50")
    zc = np.load(ROOT + "/data/_scratch/z225_clean.npz"); z0 = np.load(ROOT + "/data/_scratch/z220_noknown.npz"); za = np.load(ROOT + "/data/_scratch/z223_R_a1.npz")
    res["C2_kinds"] = dict(clean=kinds_check(zc["q"], zc["kof"]), z220_noknown=kinds_check(z0["q"], z0["kof"]), z223_R_a1=kinds_check(za["q"], za["kof"]))
    # C3 template on the clean fit
    qR = zc["q"]; kof = zc["kof"]; K = KINDS
    def kp(lq):
        lq = lq - lq.max(); p = np.exp(lq); p /= p.sum(); return np.array([p[kof == k].sum() for k in range(len(K))])
    ths = {i: T.theta(T.ROLES0, i) for i in T.INS}; s0, s1, plc = [], [], []
    for i, j, w, r, k in T.ITEMS:
        lq = np.log(np.maximum(qR[WI[w]], 1e-300)); a = kp(lq); b = kp(lq + np.log(ths[i][r] / T.REGV)[kof]); ki = K.index(k)
        s0.append(np.log(max(a[ki], 1e-300))); s1.append(np.log(max(b[ki], 1e-300)))
        if r == "PLACE" and k == "place": plc.append((i, w, round(float(a[ki]), 3), round(float(b[ki]), 3), K[int(np.argmax(b))]))
    d = np.array(s1) - np.array(s0)
    res["C3_template"] = dict(logscore=round(float(np.mean(s0)), 3), logscore_template=round(float(np.mean(s1)), 3), p=float(wilcoxon(d, alternative="greater").pvalue), places=plc,
                              places_top=sum(x[4] == "place" for x in plc))
    c1 = res["C1_ranking"]["clean"]
    res["P1"] = dict(holds=c1["all"]["mean"] >= 0.58 and c1["by_kind"]["religious"]["mean"] < 0.876 and c1["by_kind"]["person"]["mean"] > 0.50)
    res["P2"] = dict(holds=res["C2_kinds"]["clean"]["balanced"] > res["C2_kinds"]["z220_noknown"]["balanced"] and res["C2_kinds"]["clean"]["balanced"] > 0.2)
    res["P3"] = dict(holds=res["C3_template"]["places_top"] == 5 and res["C3_template"]["p"] < 0.05)
    json.dump(res, open(ROOT + "/data/z225_result.json", "w"), indent=1, ensure_ascii=False, default=lambda x: bool(x) if isinstance(x, np.bool_) else str(x))
    print(json.dumps(res, indent=1, ensure_ascii=False, default=lambda x: bool(x) if isinstance(x, np.bool_) else str(x)))
