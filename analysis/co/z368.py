"""Z368 (key data/z368_key.json): all clues of a word against its strongest clue alone, with clues as P(observation | class) (the form of
Z367), on 200 further cuts of Linear B. Writes data/z368_result.json. 'dry': sizes only."""
import os, sys, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; DRY = "dry" in sys.argv[1:]; s = open(ROOT + "/analysis/co/z367.py").read(); sys.argv = ["z367"] + (["dry"] if DRY else []); a = 's2 = open(ROOT + "/analysis/co/z332.py").read()'; assert s.count(a) == 1
b = 's1 = open(ROOT + "/analysis/co/z331.py").read()'; assert open(ROOT + "/analysis/co/z332.py").read().count(b) == 1 and open(ROOT + "/analysis/co/z331.py").read().count("3310 + s") == 2
s = s.replace(a, a + ".replace('''" + b + "''', '''" + b + ".replace(\"3310 + s\", \"36800 + s\")''')"); G = {"__name__": "x"}; exec(compile(s[:s.index("if DRY: print(\"cases\"")], "z367", "exec"), G)
CC, KW, WI, ix5, ix4, OB, table, measure, logs, shown, ok_ = (G[k] for k in ("CC", "KW", "WI", "ix5", "ix4", "OB", "table", "measure", "logs", "shown", "ok_")); SPLITS = 2 if DRY else 40
two = np.array([len(c[3]) > 1 for c in CC]); print("cases", len(CC), "with two or more clues", int(two.sum()), "words", len(set(WI[two])))
def norm(L): L = L - L.max(-1, keepdims=True); return L - np.log(np.exp(L).sum(-1, keepdims=True))
def forms(T, prior, idx):
    A, B = [], []
    for i in idx:
        v = {f: T.get((f, o), T[f, None]) for f, o in OB[i].items()}; A.append(prior + sum(v.values())); one = [norm(prior + v[f]) for f in OB[i] if OB[i][f] != "none"]; B.append(max(one, key=lambda x: x.max()))
    return {"all clues": norm(np.array(A)), "strongest clue": np.array(B), "no clue": np.tile(norm(prior), (len(idx), 1))}
pool = lambda L: np.stack([np.logaddexp(L[:, 0], L[:, 1]), L[:, 2], L[:, 3], L[:, 4]], 1)
if DRY: T, pr = table(set(KW[::2])); forms(T, pr, range(5)); print("dry run complete"); sys.exit()
FL = np.full(5, np.log(.2)); K_ = [(p, f) for p in ("explicit prior", "flat prior") for f in ("all clues", "strongest clue", "no clue")] + [("ledger form", "all clues")]; S = {k: np.zeros((2, 2, len(KW))) for k in K_}; N = np.zeros((2, len(KW))); hit = {k: [] for k in K_}; rng = random.Random(368)
for sp in range(SPLITS):
    o = rng.sample(KW, len(KW)); half = [set(o[::2]), set(o[1::2])]; acc = {k: [] for k in K_}
    for j in (0, 1):
        te = np.array([i for i, c in enumerate(CC) if c[1] not in half[j]]); P, Q = logs(measure(half[j]), te); te = te[~np.isnan(P[0, te, 0])]; T, pr = table(half[j]); r = np.arange(len(te)); t2 = two[te].astype(float)
        for q, wt in enumerate((np.ones(len(te)), t2)): N[q] += np.bincount(WI[te], wt, len(KW))
        X = {("explicit prior", f): L for f, L in forms(T, pr, te).items()}; X.update({("flat prior", f): L for f, L in forms(T, FL, te).items()}); X = {k: (L, pool(L)) for k, L in X.items()}; X[("ledger form", "all clues")] = (P[0, te], Q[0, te])
        for k, (p, q4) in X.items():
            for q, wt in enumerate((np.ones(len(te)), t2)): S[k][0, q] += np.bincount(WI[te], -wt * p[r, ix5[te]], len(KW)); S[k][1, q] += np.bincount(WI[te], -wt * q4[r, ix4[te]], len(KW))
            st, b_, nm = shown(p, q4); h = st >= .8; acc[k].append((st[h], ok_(b_, nm, te)[h].astype(float), WI[te][h]))
    for k in K_: st, y, w = (np.concatenate(x) for x in zip(*acc[k])); hit[k].append((len(st), len(set(w)), st.mean() if len(st) else np.nan, y.mean() if len(y) else np.nan))
g = np.random.default_rng(368); J = g.integers(0, len(KW), (10000, len(KW)))
def diff(a, b, lev, q):
    d = S[a][lev, q] - S[b][lev, q]; return dict(difference=round(float(d.sum() / N[q].sum()), 4), ci95=[round(float(v), 4) for v in np.quantile(d[J].sum(1) / N[q][J].sum(1), (.025, .975))])
out = dict(test="Z368", splits=SPLITS, cases=len(CC), words=len(KW), cases_two=int(two.sum()), words_two=len(set(WI[two])), arms={})
for k in K_: H = np.array(hit[k], float); out["arms"][" | ".join(k)] = dict(log_loss_five=round(float(S[k][0, 0].sum() / N[0].sum()), 4), log_loss_pooled=round(float(S[k][1, 0].sum() / N[0].sum()), 4), log_loss_five_two_clues=round(float(S[k][0, 1].sum() / N[1].sum()), 4), log_loss_pooled_two_clues=round(float(S[k][1, 1].sum() / N[1].sum()), 4), cases_80=float(np.median(H[:, 0])), words_80=float(np.median(H[:, 1])), stated_80=round(float(np.nanmean(H[:, 2])), 3), right_80=round(float(np.nanmean(H[:, 3])), 3))
for p in ("explicit prior", "flat prior"):
    x = {f"{n}, {m}": diff((p, "all clues"), (p, "strongest clue"), lev, q) for lev, n in enumerate(("five classes", "pooled classes")) for q, m in ((1, "two or more clues"), (0, "every word"))}
    f5, f4 = (x[f"{n}, two or more clues"]["ci95"][1] < 0 for n in ("five classes", "pooled classes")); out[p + ": all clues minus strongest"] = dict(x, verdict="SHOWN" if f5 and f4 else "SHOWN ON ONE LEVEL ONLY" if f5 or f4 else "NOT SHOWN")
out["repeat of Z367, five classes"] = diff(("explicit prior", "all clues"), ("ledger form", "all clues"), 0, 0); out["repeat of Z367, flat prior, five classes"] = diff(("flat prior", "all clues"), ("ledger form", "all clues"), 0, 0); out["repeat of Z367, flat prior, pooled classes"] = diff(("flat prior", "all clues"), ("ledger form", "all clues"), 1, 0)
out["verdict"] = out["explicit prior: all clues minus strongest"]["verdict"]; out["predictions"] = dict(P1=out["verdict"] == "SHOWN", P2=out["flat prior: all clues minus strongest"]["five classes, two or more clues"]["ci95"][1] < 0, P3=out["repeat of Z367, five classes"]["ci95"][1] < 0)
json.dump(out, open(ROOT + "/data/z368_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
