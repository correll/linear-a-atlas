"""Z226 (data/z226_key.json): five-fold held-out known words, CLEAN vs Z220 configuration.
'python z226.py fit CLEAN|Z220 <fold>' -> data/_scratch/z226_{config}_{fold}.npz ; 'python z226.py report' -> data/z226_result.json"""
import os, sys, json, collections, random
os.environ["Z147_DATA"] = "/data/_scratch/z217_data.json"; os.environ["Z147_FACTORS"] = "/data/_scratch/z217_factors.json"
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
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
    rng = random.Random(226); by = collections.defaultdict(list)
    for w in WORDS: by[kind_of(w)].append(w)
    out = collections.defaultdict(list); n = 0
    for k in sorted(by):
        ws = by[k][:]; rng.shuffle(ws)
        for w in ws: out[n % 5].append(w); n += 1
    return {f: sorted(v) for f, v in out.items()}
FOLDS = folds()
if sys.argv[1] == "fit":
    cfg, f = sys.argv[2], int(sys.argv[3])
    if cfg == "CLEAN": os.environ["NO_SOFTREG"] = "1"; os.environ["NO_SLOT35"] = "1"
    import z217_model as K
    for w in FOLDS[f]: K.KNOWN.pop(w, None)
    import z218_model as Q, z219_model as V, z147_model as m
    Q.setup(True, True, "clues"); V.install("wide")
    drop = frozenset(o["doc"] for o in m.D["occ"] if o["reg"] == "relig") if cfg == "CLEAN" else frozenset()
    r = m.fit(sig=True, no_pairs=True, gibbs=False, drop_docs=drop)
    np.savez(ROOT + f"/data/_scratch/z226_{cfg}_{f}.npz", q=r["q"], lp=m.log_prior(), kof=m.KOF); sys.exit()
from scipy.stats import wilcoxon
def pct(col, i):
    v = np.nan_to_num(col, nan=-1e9, neginf=-1e9, posinf=1e9); return float((v < v[i]).mean() + 0.5 * ((v == v[i]).sum() - 1) / len(v))
res = {"folds": FOLDS}
for cfg in ("CLEAN", "Z220"):
    rows = []
    for f, ws in FOLDS.items():
        z = np.load(ROOT + f"/data/_scratch/z226_{cfg}_{f}.npz"); q, lp, kof = z["q"], z["lp"], z["kof"]
        with np.errstate(divide="ignore", invalid="ignore"): L = np.log(q) - lp
        REL = [c for c in CON if KINDS[kof[CI[c]]] == "religious"]
        for w in ws:
            i = WI[w]; e = KNALL[w]; cs = REL if "RELIGIOUS" in e["concepts"] else [c for c in e["concepts"] if c in CI]
            kp = [q[i, kof == k].sum() for k in range(len(KINDS))]
            rows.append(dict(word=w, fold=f, kind=kind_of(w), pred=KINDS[int(np.argmax(kp))], p_kind=round(float(kp[KINDS.index(kind_of(w))]), 3) if kind_of(w) != "mixed" else None,
                             percentile=round(float(np.mean([pct(L[:, CI[c]], i) for c in cs])), 3)))
    single = [r for r in rows if r["kind"] != "mixed"]; tot = collections.Counter(r["kind"] for r in single); hit = collections.Counter(r["kind"] for r in single if r["pred"] == r["kind"])
    pc = np.array([r["percentile"] for r in rows])
    res[cfg] = dict(by_kind={k: f"{hit[k]}/{tot[k]}" for k in sorted(tot)}, accuracy=round(sum(hit.values()) / len(single), 3), balanced=round(float(np.mean([hit[k] / tot[k] for k in tot])), 3),
                    mean_percentile=round(float(pc.mean()), 3), percentile_p=float(wilcoxon(pc - 0.5, alternative="greater").pvalue),
                    percentile_by_kind={k: round(float(np.mean([r["percentile"] for r in rows if r["kind"] == k])), 3) for k in sorted({r["kind"] for r in rows})},
                    KU_RO=[r for r in rows if r["word"] in ("KU-RO", "PO-TO-KU-RO", "KI-RO")], rows=rows)
c, z = res["CLEAN"], res["Z220"]
res["P1"] = dict(holds=c["balanced"] > z["balanced"])
res["P2"] = dict(holds=all(r["pred"] == "transaction" for cfg in ("CLEAN", "Z220") for r in res[cfg]["KU_RO"] if r["word"] == "KU-RO"))
res["P3"] = dict(holds=int(c["by_kind"]["transaction"].split("/")[0]) >= 6)
res["P4"] = dict(holds=c["mean_percentile"] >= 0.63)
json.dump(res, open(ROOT + "/data/z226_result.json", "w"), indent=1, ensure_ascii=False, default=lambda x: bool(x) if isinstance(x, np.bool_) else str(x))
print(json.dumps({k: ({kk: vv for kk, vv in v.items() if kk != "rows"} if isinstance(v, dict) and "rows" in v else v) for k, v in res.items() if k != "folds"}, indent=1, ensure_ascii=False, default=str))
