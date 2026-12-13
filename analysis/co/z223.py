"""Z223 (data/z223_key.json): refit without votive word-use evidence, then the formula template.
'python z223.py fit R'   -> data/_scratch/z223_R.npz   (refit, votive documents dropped from the emissions)
'python z223.py fit RTF' -> data/_scratch/z223_RTF.npz (same + full-data template as a unary lore term)
'python z223.py report'  -> data/z223_result.json, data/z223_readings.json"""
import os, sys, json, collections
os.environ["Z147_DATA"] = "/data/_scratch/z217_data.json"; os.environ["Z147_FACTORS"] = "/data/_scratch/z217_factors.json"
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
if sys.argv[1] == "fit":
    import z218_model as Q, z219_model as V, z147_model as m
    Q.setup(False, True, "clues"); V.install("wide")
    relig = frozenset(o["doc"] for o in m.D["occ"] if o["reg"] == "relig")
    if sys.argv[2] == "RTF":
        import formula_template as T
        assert T.W == m.W and T.CON == m.CONCEPTS
        U = T.unary(T.theta(T.ROLES0)); orig = m.lore
        m.lore = lambda *a, **k: (lambda r: (r[0] + U, r[1]))(orig(*a, **k))
    r = m.fit(sig=True, no_pairs=True, gibbs=False, drop_docs=relig)
    np.savez(ROOT + f"/data/_scratch/z223_{sys.argv[2]}{os.environ.get('Z223_TAG', '')}.npz", q=r["q"], lp=m.log_prior(), kof=m.KOF, ndrop=len(relig))
    sys.exit()
from scipy.stats import wilcoxon
import formula_template as T
rng = np.random.default_rng(223); K = T.KINDS; PL = K.index("place")
TAG = os.environ.get("Z223_TAG", ""); R = np.load(ROOT + f"/data/_scratch/z223_R{TAG}.npz"); RTF = np.load(ROOT + f"/data/_scratch/z223_RTF{TAG}.npz"); Z0 = np.load(ROOT + "/data/_scratch/z220_noknown.npz")
qR, kof = R["q"], R["kof"]
def kinds(lq):
    lq = lq - lq.max(); p = np.exp(lq); p /= p.sum(); return np.array([p[kof == k].sum() for k in range(len(K))])
def lqR(w): return np.log(np.maximum(qR[T.WI[w]], 1e-300))
def lprior(w): l = Z0["lp"][T.WI[w]]; return l   # Z222 prior-only base
def run(roles, base=lqR):
    ths = {i: T.theta(roles, i) for i in T.INS}; s0, s1, rows = [], [], []
    for i, j, w, r, k in T.ITEMS:
        ki = K.index(k); rr = roles[(i, j)]
        a = kinds(base(w)); b = kinds(base(w) + np.log(ths[i][rr] / T.REGV)[kof])
        s0.append(np.log(max(a[ki], 1e-300))); s1.append(np.log(max(b[ki], 1e-300)))
        rows.append(dict(ins=i, word=w, role=rr, kind=k, R=dict(p_true=round(float(a[ki]), 4), top=K[int(np.argmax(a))]), RT=dict(p_true=round(float(b[ki]), 4), top=K[int(np.argmax(b))])))
    return np.array(s0), np.array(s1), rows
res = dict(dropped_documents=int(R["ndrop"]))
s0, s1, rows = run(T.ROLES0); d = s1 - s0; wx = wilcoxon(d, alternative="greater")
plc = [x for x in rows if x["role"] == "PLACE" and x["kind"] == "place"]
res["P1_check"] = dict(mean_logscore_R=round(float(s0.mean()), 3), mean_logscore_RT=round(float(s1.mean()), 3), wilcoxon_p=float(wx.pvalue),
                       places_top_R=sum(x["R"]["top"] == "place" for x in plc), places_top_RT=sum(x["RT"]["top"] == "place" for x in plc),
                       place_slot=[(x["ins"], x["word"], x["R"]["p_true"], x["RT"]["p_true"]) for x in plc])
res["P1_check"]["holds"] = wx.pvalue < 0.05 and res["P1_check"]["places_top_RT"] >= 3
# P2: votive-only words, R vs prior-only base
D = json.load(open(ROOT + "/data/_scratch/z217_data.json")); regs = collections.defaultdict(set)
for o in D["occ"]: regs[o["w"]].add(o["reg"])
vo = [w for w, s in regs.items() if s == {"relig"}]
diff = [np.abs(kinds(lqR(w)) - kinds(lprior(w))).sum() / 2 for w in vo]
res["P2"] = dict(n_votive_only=len(vo), mean_abs_diff=round(float(np.mean(diff)), 4), max=round(float(np.max(diff)), 3), holds=float(np.mean(diff)) < 0.05)
# P3: known-kind accuracy, R vs Z220 (no known priors)
acc = {"R": collections.Counter(), "Z220": collections.Counter()}; tot = collections.Counter()
for w in T.KN:
    k = T.kind_of(w)
    if not k or w not in T.WI: continue
    tot[k] += 1
    acc["R"][k] += K[int(np.argmax(kinds(lqR(w))))] == k
    acc["Z220"][k] += K[int(np.argmax(kinds(np.log(np.maximum(Z0["q"][T.WI[w]], 1e-300)))))] == k
res["P3"] = dict(total=dict(tot), R=dict(acc["R"]), Z220=dict(acc["Z220"]))
res["P3"]["holds"] = all(abs(acc["R"][k] - acc["Z220"][k]) <= 2 for k in tot if k != "religious") and acc["R"]["religious"] >= 15
# P4: role shuffle
keys = list(T.ROLES0); labs = [T.ROLES0[k] for k in keys]; g = []
for _ in range(1000):
    a, b, _ = run(dict(zip(keys, rng.permutation(labs)))); g.append(float((b - a).mean()))
g = np.array(g); res["P4_control"] = dict(true_gain=round(float(d.mean()), 3), shuffled_mean=round(float(g.mean()), 3), share_below_true=round(float((g < d.mean()).mean()), 4))
res["P4_control"]["holds"] = res["P4_control"]["share_below_true"] >= 0.95
# P5: full refit with template vs post-hoc
Uf = T.unary(T.theta(T.ROLES0)); vw = sorted({w for _, _, w, _ in T.VAR}); dd = []
for w in vw:
    a = kinds(np.log(np.maximum(RTF["q"][T.WI[w]], 1e-300))); b = kinds(lqR(w) + Uf[T.WI[w]]); dd.append(np.abs(a - b).sum() / 2)
res["P5_consistency"] = dict(n_words=len(vw), mean_abs_diff=round(float(np.mean(dd)), 4), max=round(float(np.max(dd)), 3), holds=float(np.mean(dd)) < 0.05)
res["items"] = rows
json.dump(res, open(ROOT + f"/data/z223_result{TAG}.json", "w"), indent=1, ensure_ascii=False, default=lambda x: bool(x) if isinstance(x, np.bool_) else float(x))
LONG = ["PKZa11", "IOZa2", "KOZa1", "PKZa12", "TLZa1", "ZAZb3", "KNZa10", "PKZa8", "PLZf1", "APZa2"]; rd = {}
CONS = T.CON
for i in LONG:
    th = T.theta(T.ROLES0, i); rd[i] = []
    for w, r in T.AL[i]:
        l = lqR(w) + (np.log(th[r] / T.REGV)[kof] if r in th else 0); kp = kinds(l)
        p = np.exp(l - l.max()); p /= p.sum(); top = np.argsort(-p)[:3]
        rd[i].append(dict(word=w, role=r, kinds={K[k]: round(float(kp[k]), 3) for k in np.argsort(-kp)[:3]}, top_concepts=[(CONS[c], round(float(p[c]), 3)) for c in top]))
json.dump(dict(note="Z223 readings: refit without votive word-use evidence (no known priors) x formula template (leave-one-inscription-out). Hypotheses.", readings=rd),
          open(ROOT + f"/data/z223_readings{TAG}.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in res.items() if k != "items"}, indent=1, ensure_ascii=False, default=lambda x: bool(x) if isinstance(x, np.bool_) else float(x)))
