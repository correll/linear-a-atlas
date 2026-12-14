"""Z310 (key data/z310_key.json): known-answer test of the update step on Linear B. For a held-out key word, one of its
tablets is withheld and added back; does the probability of the word's true class rise? Tables as in fg_transfer_lb.py
(slot evidence + inferred document kind, learned inside the archive from the other folds). Writes data/z310_result.json."""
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
def post(uses, LS, LG, LP):
    sc = {c: LP[c] + sum(sum(LS[c].get(f, 0) for f in fs) + LG[c][G0[i]] for i, fs in uses) for c in CLS}
    m = max(sc.values()); z = m + math.log(sum(math.exp(v - m) for v in sc.values()))
    return {c: sc[c] - z for c in CLS}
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
            b = post([u for u in uses[w] if u[0] != d], LS, LG, LP); a = post(uses[w], LS, LG, LP); t = GOLD[w]
            rows.append(dict(word=w, true=t, docs=len(docs), new=D[d]["id"], before=max(CLS, key=lambda c: b[c]), after=max(CLS, key=lambda c: a[c]), dlog=round(a[t] - b[t], 4), p_before=round(math.exp(b[t]), 4), p_after=round(math.exp(a[t]), 4)))
    def part(R):
        if not R: return None
        dl = [r["dlog"] for r in R]; br = random.Random(1); n = len(dl); bs = sorted(sum(dl[br.randrange(n)] for _ in range(n)) / n for _ in range(10000))
        up = sum(r["after"] == r["true"] and r["before"] != r["true"] for r in R); dn = sum(r["before"] == r["true"] and r["after"] != r["true"] for r in R)
        ch = [r for r in R if r["before"] != r["after"]]
        sign_p = sum(math.comb(up + dn, j) for j in range(up, up + dn + 1)) / 2 ** (up + dn) if up + dn else 1.0
        return dict(words=n, mean_dlog=round(sum(dl) / n, 3), ci=[round(bs[250], 3), round(bs[9749], 3)], median_dlog=round(sorted(dl)[n // 2], 3), share_dlog_up=round(sum(x > 0 for x in dl) / n, 3),
                    right_before=round(sum(r["before"] == r["true"] for r in R) / n, 3), right_after=round(sum(r["after"] == r["true"] for r in R) / n, 3), became_right=up, became_wrong=dn, sign_p=round(sign_p, 5),
                    label_changed=len(ch), changed_to_true=sum(r["after"] == r["true"] for r in ch))
    out[site] = dict(two_plus=part([r for r in rows if r["docs"] >= 2]), one=part([r for r in rows if r["docs"] == 1]), rows=rows)
S = sorted(out); P1 = all(out[s]["two_plus"]["ci"][0] > 0 for s in S); P2 = all(out[s]["two_plus"]["right_after"] >= out[s]["two_plus"]["right_before"] for s in S)
P3 = all(out[s]["one"]["right_after"] > out[s]["one"]["right_before"] and out[s]["one"]["sign_p"] < 0.05 for s in S)
res = dict(test="Z310", sites=out, P1=P1, P2=P2, P3=P3)
print(json.dumps({s: {k: v for k, v in out[s].items() if k != "rows"} for s in S}, indent=1), P1, P2, P3)
json.dump(res, open(ROOT + "/data/z310_result.json", "w"), indent=1, ensure_ascii=False)
