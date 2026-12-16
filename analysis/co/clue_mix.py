"""On which combinations of measured clues do the Linear A words at 80% rest, and how often are labels with these combinations
right in the whole-ledger check on Linear B (Z331)? A description made after that check had been read, no test and no verdict.
'lb' repeats the draws of Z331 and stores the cases by combination and word (data/clue_mix_lb.json, about a few minutes);
without argument: the Linear A words, the shares, and the share for the mix of combinations that Linear A has
(data/clue_mix.json; interval: key words resampled). The name-match rows rest on simulated matches, independent of the layout."""
import os, sys, json, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; LBF = ROOT + "/data/clue_mix_lb.json"; MEAS = {"usage", "list", "unit list", "people count", "entry slot", "name match"}; NOTE = {"bench"}
if "lb" in sys.argv[1:]:
    s = open(ROOT + "/analysis/co/z331.py").read(); sys.argv = ["z331"]; i, j, k = s.index("res = {}\nfor arm"), s.index("def matched("), s.index("_mp = matched()"); G = {"__name__": "x"}
    exec(compile(s[:i] + s[j:k], "z331", "exec"), G); out = {}
    for arm in ("stored", "cross-fitted"):
        D = collections.defaultdict(lambda: [0, 0])
        for x in G["run"](arm):
            if x["p"] >= .8: c = D[(x["f"], x["w"])]; c[0] += 1; c[1] += bool(x["ok"])
        out[arm] = [[f, w, n, r] for (f, w), (n, r) in sorted(D.items())]
    D = collections.defaultdict(lambda: [0, 0])
    for x in G["matched"]():
        if x["p"] >= .8 and "name match" in x["f"]: c = D[(x["f"], x["w"])]; c[0] += 1; c[1] += bool(x["ok"])
    out["name matches"] = [[f, w, n, r] for (f, w), (n, r) in sorted(D.items())]
    json.dump(out, open(LBF, "w"), ensure_ascii=False); print({k: len(v) for k, v in out.items()})
LB = json.load(open(LBF)); E = json.load(open(ROOT + "/data/evidence.json")); R = collections.defaultdict(set)
for r in E["rows"]:
    if r["factor"] not in NOTE and r.get("hit_rate"): R[r["word"]].add(r["factor"])
LA = collections.defaultdict(list)
for w, x in E["ledger"].items():
    if x["label_p"] >= .8 and R[w] <= MEAS: LA[" + ".join(sorted(R[w]))].append(w)
g = np.random.default_rng(331); out = dict(words_on_measured_clues=sum(map(len, LA.values())), min_key_words=10, arms={})
for arm in ("stored", "cross-fitted"):
    C = collections.defaultdict(dict)
    for f, w, n, r in LB[arm] + (LB["name matches"] if arm == "stored" else []): C[f][w] = (n, r)
    T = {f: dict(linear_a=len(v), key_words=len(C[f]), cases=sum(n for n, _r in C[f].values()), right=round(sum(r for _n, r in C[f].values()) / max(1, sum(n for n, _r in C[f].values())), 4) if C[f] else None) for f, v in sorted(LA.items(), key=lambda t: (-len(t[1]), t[0]))}
    use = [f for f in T if T[f]["key_words"] >= 10]; W = sorted({w for f in use for w in C[f]}); ix = {w: i for i, w in enumerate(W)}; N = np.zeros((len(use), len(W))); K = N.copy()
    for a, f in enumerate(use):
        for w, (n, r) in C[f].items(): N[a, ix[w]] = n; K[a, ix[w]] = r
    m = np.array([T[f]["linear_a"] for f in use], float)
    def share(c):
        n = N @ c; ok = n > 0; return float((m[ok] * ((K @ c)[ok] / n[ok])).sum() / m[ok].sum())
    B = [share(np.bincount(g.integers(0, len(W), len(W)), minlength=len(W)).astype(float)) for _ in range(10000)]
    out["arms"][arm] = dict(by_clues=T, mix=dict(linear_a_words=int(m.sum()), key_words=len(W), right=round(share(np.ones(len(W))), 4), ci95=[round(float(np.quantile(B, q)), 4) for q in (.025, .975)]), words_on_combinations_right_at_80=int(sum(T[f]["linear_a"] for f in use if T[f]["right"] >= .8)), words_below=int(sum(T[f]["linear_a"] for f in use if T[f]["right"] < .8)), words_on_combinations_with_too_few_key_words=int(sum(T[f]["linear_a"] for f in T if f not in use)))
P = {w: E["ledger"][w]["label_p"] for v in LA.values() for w in v}; S_ = out["arms"]["stored"]["by_clues"]
for x in out["arms"].values(): x["mix"]["stated"] = round(float(np.mean([P[w] for f in LA for w in LA[f] if x["by_clues"][f]["key_words"] >= 10])), 4)
out["with_usage"] = dict(linear_a=sum(len(v) for f, v in LA.items() if "usage" in f), linear_b_cases=round(sum(n for f, _w, n, _r in LB["stored"] if "usage" in f) / sum(n for _f, _w, n, _r in LB["stored"]), 4))
out["on_weak_combinations"] = sum(x["linear_a"] for x in S_.values() if x["key_words"] >= 10 and x["right"] < .75)   # below the line for a combination (Section 2.4)
out["words"] = {f: sorted(v) for f, v in sorted(LA.items())}
json.dump(out, open(ROOT + "/data/clue_mix.json", "w"), indent=1, ensure_ascii=False)
for a, x in out["arms"].items(): print(a, {k: v for k, v in x.items() if k != "by_clues"}); [print("  ", f, v) for f, v in x["by_clues"].items()]
