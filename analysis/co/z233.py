"""Z233 (data/z233_key.json): fresh split (fold seed Z_FOLDSEED, default 226); NO_TEMPLATE=1 drops the place template.
'python z233.py fit <fold>' ; 'python z233.py report' -> data/z227_result.json"""
import os, sys, json, collections, random
os.environ["Z147_DATA"] = "/data/_scratch/z217_data.json"; os.environ["Z147_FACTORS"] = "/data/_scratch/z217_factors.json"
os.environ["NO_SOFTREG"] = "1"; os.environ["NO_SLOT35"] = "1"
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
class Z6: pass
KNALL = json.load(open(ROOT + "/data/lore/known_words_z217.json"))["words"]
META = json.load(open(ROOT + "/data/_scratch/z220_meta.json")); W, CON, KINDS = META["W"], META["concepts"], META["kinds"]; WI = {w: i for i, w in enumerate(W)}; CI = {c: i for i, c in enumerate(CON)}
KOF0 = np.load(ROOT + "/data/_scratch/z220_noknown.npz")["kof"]
def kind_of(w):
    e = KNALL[w]
    if "RELIGIOUS" in e["concepts"]: return "religious"
    ks = {KINDS[KOF0[CI[c]]] for c in e["concepts"] if c in CI}
    return ks.pop() if len(ks) == 1 else "mixed"
WORDS = sorted(w for w in KNALL if w in WI)
def folds():
    rng = random.Random(int(os.environ.get('Z_FOLDSEED', '226'))); by = collections.defaultdict(list)
    for w in WORDS: by[kind_of(w)].append(w)
    out = collections.defaultdict(list); n = 0
    for k in sorted(by):
        ws = by[k][:]; rng.shuffle(ws)
        for w in ws: out[n % 5].append(w); n += 1
    return {f: sorted(v) for f, v in out.items()}
FOLDS = folds()
def pct(col, i):
    v = np.nan_to_num(col, nan=-1e9, neginf=-1e9, posinf=1e9); return float((v < v[i]).mean() + 0.5 * ((v == v[i]).sum() - 1) / len(v))
for _n in ('KNALL','META','W','CON','KINDS','WI','CI','KOF0','kind_of','WORDS','folds','FOLDS','pct'): setattr(Z6, _n, globals()[_n])
if sys.argv[1] == "fit":
    f = int(sys.argv[2])
    import z217_model as K
    for w in Z6.FOLDS[f]: K.KNOWN.pop(w, None)
    import z218_model as Q, z219_model as V, z147_model as m
    Q.setup(True, True, "clues")
    adm = collections.Counter(o["w"] for o in m.D["occ"] if o["reg"] == "admin"); tot = collections.Counter(o["w"] for o in m.D["occ"])
    cnt = collections.Counter({k: 1.0 for k in m.KINDS})
    for w in K.KNOWN:
        if w in tot and adm[w] / tot[w] > 0.5 and Z6.kind_of(w) != "mixed": cnt[Z6.kind_of(w)] += 1
    n = sum(cnt.values()); V.SHARE["anch"] = {"admin": {k: cnt[k] / n for k in m.KINDS}}
    V.install("anch")
    SG = json.load(open(m.ROOT + "/data/_scratch/z148_signatures.json")); import math as _mt
    Usum = np.zeros((m.N, m.C))
    for w_, c_ in SG["counts"].items():
        if c_.get("sum") and w_ in m.WI: Usum[m.WI[w_], m.CI["total"]] += _mt.log(4) * c_["sum"]
    import formula_template as T
    assert T.W == m.W and T.CON == m.CONCEPTS
    hold = set(Z6.FOLDS[f]); cnt = collections.defaultdict(lambda: np.zeros(len(T.KINDS)))
    for i_, j_, w_, r_ in T.VAR:
        k_ = T.kind_of(w_)
        if k_ and w_ not in hold: cnt[r_][T.KINDS.index(k_)] += 1
    th = {r_: (cnt[r_] + 2 * T.REGV) / (cnt[r_].sum() + 2) for r_ in T.VROLES}
    if os.environ.get('NO_TEMPLATE') != '1': Usum = Usum + T.unary(th)
    lore1 = m.lore; m.lore = lambda *a, **k: (lambda r_: (r_[0] + Usum, r_[1]))(lore1(*a, **k))
    drop = frozenset(o["doc"] for o in m.D["occ"] if o["reg"] == "relig")
    r = m.fit(sig=True, no_pairs=True, gibbs=False, drop_docs=drop)
    np.savez(ROOT + f"/data/_scratch/z233_{os.environ['Z230_TAG']}_{f}.npz", q=r["q"], lp=m.log_prior(), kof=m.KOF, shares=json.dumps(V.SHARE["anch"]["admin"])); sys.exit()
from scipy.stats import wilcoxon
KINDS, CON, CI, WI, KN = Z6.KINDS, Z6.CON, Z6.CI, Z6.WI, Z6.KNALL
rows, shares = [], {}
for f, ws in Z6.FOLDS.items():
    z = np.load(ROOT + f"/data/_scratch/z233_{os.environ['Z230_TAG']}_{f}.npz"); q, lp, kof = z["q"], z["lp"], z["kof"]; shares[f] = json.loads(str(z["shares"]))
    with np.errstate(divide="ignore", invalid="ignore"): L = np.log(q) - lp
    REL = [c for c in CON if KINDS[kof[CI[c]]] == "religious"]
    for w in ws:
        i = WI[w]; e = KN[w]; cs = REL if "RELIGIOUS" in e["concepts"] else [c for c in e["concepts"] if c in CI]
        kp = [q[i, kof == k].sum() for k in range(len(KINDS))]
        rows.append(dict(word=w, kind=Z6.kind_of(w), pred=KINDS[int(np.argmax(kp))], percentile=round(float(np.mean([Z6.pct(L[:, CI[c]], i) for c in cs])), 3)))
single = [r for r in rows if r["kind"] != "mixed"]; tot = collections.Counter(r["kind"] for r in single); hit = collections.Counter(r["kind"] for r in single if r["pred"] == r["kind"])
def tiers(rr):
    out = {}
    for t in (1, 2):
        xs = [r for r in rr if r["kind"] != "mixed" and KN[r["word"]]["tier"] == t]
        out[t] = dict(n=len(xs), right=sum(r["pred"] == r["kind"] for r in xs), accuracy=round(sum(r["pred"] == r["kind"] for r in xs) / max(len(xs), 1), 3))
    return out
pc = np.array([r["percentile"] for r in rows]); ref = json.load(open(ROOT + "/data/z226_result.json"))["CLEAN"]
res = dict(shares_by_fold={f: {k: round(v, 3) for k, v in s.items()} for f, s in shares.items()}, by_kind={k: f"{hit[k]}/{tot[k]}" for k in sorted(tot)},
           accuracy=round(sum(hit.values()) / len(single), 3), balanced=round(float(np.mean([hit[k] / tot[k] for k in tot])), 3),
           mean_percentile=round(float(pc.mean()), 3), percentile_p=float(wilcoxon(pc - 0.5, alternative="greater").pvalue),
           confusion=dict(collections.Counter(f"{r['kind']}->{r['pred']}" for r in single)))
ref = json.load(open(ROOT + "/data/z227_result.json")); pr = {r["word"]: r["pred"] for r in rows}
res["z227"] = dict(balanced=ref["balanced"], by_kind=ref["by_kind"]); res["tiers_SUMFIX"] = tiers(rows); res["tiers_Z227"] = tiers(ref["rows"])
res["P1"] = dict(KU_RO=pr.get("KU-RO"), PO_TO_KU_RO=pr.get("PO-TO-KU-RO"), holds=pr.get("KU-RO") == "transaction")
res["P2"] = dict(holds=res["balanced"] >= ref["balanced"] - 0.01)
res["P3"] = dict(holds=res["tiers_SUMFIX"][1]["accuracy"] > 0.29)
res["rows"] = rows
json.dump(res, open(ROOT + f"/data/z233_result_{os.environ['Z230_TAG']}.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1, ensure_ascii=False))
