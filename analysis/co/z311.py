"""Z311 (key data/z311_key.json): Z310 with the tempered join. Evidence of n uses = n/(1+(n-1)rho) x mean evidence
(rho 0 = sum, 1 = mean). rho fitted at one Linear B site on the log probability of the true class, applied at the other.
Writes data/z311_result.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, math, random, collections, sys, io, contextlib
_os.environ["GOLDSET"] = "wide"; _os.environ["KEEP"] = "1"
sys.path.insert(0, ROOT + "/analysis/co")
src = open(ROOT + "/analysis/co/factor_graph_words_lb.py").read().split("folds = [gold_types")[0]
ns = {"__name__": "fgw", "__file__": ROOT + "/analysis/co/factor_graph_words_lb.py"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "fgw", "exec"), ns)
D, GOLD, CLS, GEN = ns["D"], ns["GOLD"], ns["CLS"], ns["GEN"]
by_site = collections.defaultdict(list)
for i, x in enumerate(D): by_site[x["site"]].append(i)
G0 = [None] * len(D)
for s in sorted(by_site):
    for i, k in zip(by_site[s], ns["infer_genres"]([D[i] for i in by_site[s]])): G0[i] = k
def tables(types, idx):
    slot = collections.defaultdict(collections.Counter); gen = collections.defaultdict(collections.Counter); pri = collections.Counter(); tt = set(types)
    for i in idx:
        for w, fs in D[i]["occ"]:
            if w in tt:
                c = GOLD[w]; pri[c] += 1; gen[c][G0[i]] += 1
                for f in fs: slot[c][f] += 1
    V = sorted({f for c in slot for f in slot[c]})
    LS = {c: {f: math.log((slot[c][f] + 1) / (sum(slot[c].values()) + len(V))) for f in V} for c in CLS}
    LG = {c: {g: math.log((gen[c][g] + 1) / (sum(gen[c].values()) + len(GEN))) for g in GEN} for c in CLS}
    LP = {c: math.log((pri[c] + 1) / (sum(pri.values()) + len(CLS))) for c in CLS}
    return LS, LG, LP
def post(uses, LS, LG, LP, rho):
    n = len(uses); k = (n / (1 + (n - 1) * rho)) / n if n else 0
    sc = {c: LP[c] + k * sum(sum(LS[c].get(f, 0) for f in fs) + LG[c][G0[i]] for i, fs in uses) for c in CLS}
    m = max(sc.values()); z = m + math.log(sum(math.exp(v - m) for v in sc.values()))
    return {c: sc[c] - z for c in CLS}
GRID = [0, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 1]
rng = random.Random(310); out = {}
for site in sorted(by_site):
    idx = by_site[site]; uses = collections.defaultdict(list)
    for i in idx:
        for w, fs in D[i]["occ"]:
            if w in GOLD: uses[w].append((i, fs))
    words = sorted(uses); rows = []
    for k in range(5):
        test = words[k::5]; ts = set(test); LS, LG, LP = tables([w for w in words if w not in ts], idx)
        for w in test:
            docs = sorted({i for i, _ in uses[w]}, key=lambda i: D[i]["id"]); d = rng.choice(docs)
            wo = [u for u in uses[w] if u[0] != d]; t = GOLD[w]; r = dict(word=w, true=t, docs=len(docs), new=D[d]["id"])
            for rho in GRID:
                bb = post(wo, LS, LG, LP, rho); aa = post(uses[w], LS, LG, LP, rho)
                r[str(rho)] = [round(bb[t], 4), round(aa[t], 4), max(CLS, key=lambda c: bb[c]) == t, max(CLS, key=lambda c: aa[c]) == t]
            rows.append(r)
    out[site] = rows
mean = lambda v: sum(v) / len(v)
fit = {s: {str(r): round(mean([x[str(r)][1] for x in out[s]]), 4) for r in GRID} for s in out}
best = {s: max(GRID, key=lambda r: (fit[s][str(r)], -r)) for s in out}
other = {"KN": "PY", "PY": "KN"}; res = dict(test="Z311", fit_log_true_all_uses=fit, rho_fitted_at=best, sites={})
def boot(v, seed=1):
    br = random.Random(seed); n = len(v); bs = sorted(sum(v[br.randrange(n)] for _ in range(n)) / n for _ in range(10000)); return [round(bs[250], 3), round(bs[9749], 3)]
for s in sorted(out):
    rho = str(best[other[s]]); R = out[s]; two = [x for x in R if x["docs"] >= 2]
    d_r = [x[rho][1] - x[rho][0] for x in two]; d_s = [x["0"][1] - x["0"][0] for x in two]; diff = [a - b for a, b in zip(d_r, d_s)]
    res["sites"][s] = dict(rho_used=float(rho), two_plus_words=len(two), mean_dlog=round(mean(d_r), 3), ci=boot(d_r), mean_dlog_sum=round(mean(d_s), 3), diff_vs_sum=round(mean(diff), 3), diff_ci=boot(diff),
        right_before=round(mean([x[rho][2] for x in two]), 3), right_after=round(mean([x[rho][3] for x in two]), 3), right_after_sum=round(mean([x["0"][3] for x in two]), 3),
        all_words=len(R), log_true_all=round(mean([x[rho][1] for x in R]), 3), log_true_all_sum=round(mean([x["0"][1] for x in R]), 3), log_true_all_mean=round(mean([x["1"][1] for x in R]), 3),
        right_all=round(mean([x[rho][3] for x in R]), 3), right_all_sum=round(mean([x["0"][3] for x in R]), 3), right_all_mean=round(mean([x["1"][3] for x in R]), 3))
S = res["sites"]; res["P1"] = all(S[s]["diff_ci"][0] > 0 for s in S); res["P2"] = all(S[s]["ci"][1] >= 0 for s in S)
res["P3"] = all(S[s]["log_true_all"] > S[s]["log_true_all_sum"] and S[s]["right_all"] >= S[s]["right_all_sum"] - 0.01 for s in S)
print(json.dumps(res, indent=1)); res["rows"] = out
json.dump(res, open(ROOT + "/data/z311_result.json", "w"), indent=1, ensure_ascii=False)
