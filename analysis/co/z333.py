"""Z333 (key data/z333_key.json): rates pulled towards chance by m pseudo-words, m fitted on other key words; three parts of
the key words as in Z332 (rates / m / test). Argument 'dry' prints no answers; otherwise writes data/z333_result.json."""
import os, sys, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; DRY = "dry" in sys.argv[1:]
s2 = open(ROOT + "/analysis/co/z332.py").read(); sys.argv = ["z332"] + (["dry"] if DRY else []); G = {"__name__": "x"}; exec(compile(s2[:s2.index("A5, A4 = logs(None")], "z332", "exec"), G)
CC, KW, T5, NAME, WI, logs, shown, ok_, loss = (G[k] for k in ("CC", "KW", "T5", "NAME", "WI", "logs", "shown", "ok_", "loss")); US, UR = G["G"]["US"], G["G"]["UR"]; assert not UR.TABLE; SPLITS = 2 if DRY else 40; MM = [0, 1, 2, 4, 8, 16, 32, 64]
def tally(words):
    R = collections.defaultdict(lambda: collections.defaultdict(list))
    for s, w, nn, C in CC:
        if w not in words: continue
        F = {f for f, _k, _y in C}
        for f, k, key in C:
            kk = key + (" | in" if "unit list" in F else " | out") if f == "list" else key; R[(f, kk)][w].append(float(T5[w] == k if k != "name" else T5[w] in NAME))
            if k in NAME: R[("class " + f, kk)][w].append(float(T5[w] in NAME))
    n_ = collections.defaultdict(set); [n_[UR.range_of(k[1])].update(d) for k, d in R.items() if k[0] == "usage"]; f_ = US(R)
    return {k: (float(np.mean([x for v in d.values() for x in v])), len(d)) for k, d in R.items()}, f_, {i: len(n_[i]) for i in range(4)}   # the smooth usage rate, and the words behind each range of it
def shrink(T, m):
    T, f_, n_ = T; return UR.Rates({k: (p * W + m * (.25 if k[0].startswith("class ") or k[0] in ("people count", "entry slot") else .2)) / (W + m) for k, (p, W) in T.items()}, lambda s: (f_(s) * n_[UR.range_of(s)] + m * .2) / (n_[UR.range_of(s)] + m) if n_[UR.range_of(s)] + m else f_(s))
rng = random.Random(333); rec = collections.defaultdict(list); ms = []
for sp in range(SPLITS):
    o = rng.sample(KW, len(KW)); part = [set(o[i::3]) for i in range(3)]; pid = np.array([next(j for j in range(3) if c[1] in part[j]) for c in CC]); acc = collections.defaultdict(list)
    for j in range(3):
        T = tally(part[j]); fi, te = np.where(pid == (j + 1) % 3)[0], np.where(pid == (j + 2) % 3)[0]; LG = {m: logs(shrink(T, m), np.concatenate([fi, te])) for m in MM}; P0, Q0 = LG[0]
        fi = fi[~np.isnan(P0[0, fi, 0])]; te = te[~np.isnan(P0[0, te, 0])]; v = fi[shown(P0[0, fi], Q0[0, fi])[0] >= .5]; t5 = te[shown(P0[0, te], Q0[0, te])[0] >= .5]; m = MM[int(np.argmin([loss(*LG[m], 1.0, "all", v).mean() for m in MM]))]; ms.append(m)
        for form, mm in (("pulled", m), ("as counted", 0)):
            P, Q = LG[mm]; st, b, nm = shown(P[0, te], Q[0, te]); h = st >= .8; acc[form].append((st[h], ok_(b, nm, te)[h], WI[te][h], loss(P, Q, 1.0, "all", t5)))
    for form, v in acc.items(): st, o_, wi, lo = (np.concatenate([x[i] for x in v]) for i in range(4)); rec[form].append((len(st), len(set(wi)), st.mean() if len(st) else np.nan, o_.mean() if len(o_) else np.nan, lo.mean()))
out = dict(test="Z333", splits=SPLITS, m_chosen=dict(sorted(collections.Counter(ms).items())))
for form, v in rec.items():
    v = np.array(v, float); out[form] = dict(cases_80=float(np.median(v[:, 0])), words_80=float(np.median(v[:, 1])), stated_80=round(float(np.nanmean(v[:, 2])), 3), right_80=round(float(np.nanmean(v[:, 3])), 3), right_80_range_over_splits=[round(float(x), 3) for x in np.nanquantile(v[:, 3], (.025, .975))], log_loss=round(float(v[:, 4].mean()), 4))
R = out["pulled"]; out["verdict"] = "UNDERPOWERED" if R["words_80"] < 10 else "HOLDS" if R["right_80"] >= .8 and R["stated_80"] - R["right_80"] <= .05 and R["log_loss"] < out["as counted"]["log_loss"] else "FAILS"
if DRY: print("dry run complete, nothing written"); sys.exit()
json.dump(out, open(ROOT + "/data/z333_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
