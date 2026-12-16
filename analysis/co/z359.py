"""Z359: does the hand or the findspot improve the class of a word through the kind of its documents? (key data/z359_key.json)
  python analysis/co/z359.py hand|wide     writes data/z359_<key>.json ; join -> data/z359_result.json"""
import os, sys, json, math, random, collections, io, contextlib
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co"); MINF, DIV, SHUF = 3, 20, 200
def run(key):
    import numpy as np, aegean
    os.environ["GOLDSET"] = key; os.environ["KEEP"] = "1"
    src = open(ROOT + "/analysis/co/factor_graph_words_lb.py").read().split("folds = [gold_types")[0]; ns = {"__name__": "fgw", "__file__": ROOT + "/analysis/co/factor_graph_words_lb.py"}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "fgw", "exec"), ns)
    D, GOLD, CLS, GEN = ns["D"], ns["GOLD"], ns["CLS"], ns["GEN"]; CLS = sorted(CLS)
    hand = {d.id: str(d.meta.scribe) if getattr(d.meta, "scribe", None) else None for d in aegean.load("damos")}
    for x in D: x["hand"] = hand.get(x["id"])
    at = {s: {w for x in D if x["site"] == s for w in x["words"] if w in GOLD} for s in ("KN", "PY")}
    def kinds(R, hd, rm, use):
        keys = [lambda i: (R[i]["sig"],)] + ([lambda i: (R[i]["sig"], rm[i]) if rm[i] else None] if "F" in use else []) + ([lambda i: ((R[i]["sig"], rm[i]) if "F" in use else (R[i]["sig"],)) + (hd[i],) if hd[i] else None] if "H" in use else [])
        tabs = [collections.defaultdict(collections.Counter) for _ in keys]
        for t, k in zip(tabs, keys):
            for i, x in enumerate(R):
                if k(i) is not None: t[k(i)][x["truth"]] += 1
        out = []
        for i, x in enumerate(R):
            p = x["sig"]
            for t, k in zip(reversed(tabs), reversed(keys)):
                if k(i) is None: continue
                c = t[k(i)].copy(); c[x["truth"]] -= 1
                if sum(c.values()) >= MINF: p = max(sorted(c), key=c.get); break
            out.append(p)
        return out
    out = {"key": key, "sites": {}}
    for s in ("KN", "PY"):
        R = [x for x in D if x["site"] == s]; test = sorted(at[s] - at["PY" if s == "KN" else "KN"]); pool = sorted(at[s]); hd = [x["hand"] for x in R]; rm = [x["room"] for x in R]
        occ = collections.defaultdict(list)
        for i, x in enumerate(R):
            for w, fs in x["occ"]:
                if w in at[s]: occ[w].append((i, fs))
        folds = []
        for dv in range(DIV):
            t = test[:]; random.Random(359 + dv).shuffle(t); folds += [(dv, t[k::5]) for k in range(5)]
        def evaluate(G):
            """share right (sum over uses) and log probability (mean over uses), per test word, averaged over divisions; G None = no kinds"""
            hit = collections.Counter(); lp = collections.Counter()
            for dv, f in folds:
                F = set(f); slot = {c: collections.Counter() for c in CLS}; gen = {c: collections.Counter() for c in CLS}; pri = collections.Counter()
                for w in pool:
                    if w in F: continue
                    c = GOLD[w]
                    for i, fs in occ[w]:
                        pri[c] += 1; slot[c].update(fs)
                        if G: gen[c][G[i]] += 1
                V = {x for c in CLS for x in slot[c]}; n = {c: sum(slot[c].values()) + len(V) for c in CLS}; m = {c: sum(gen[c].values()) + len(GEN) for c in CLS}; N = sum(pri.values()) + len(CLS)
                for w in f:
                    ev = {c: [sum(math.log((slot[c][x] + 1) / n[c]) for x in fs if x in V) + (math.log((gen[c][G[i]] + 1) / m[c]) if G else 0) for i, fs in occ[w]] for c in CLS}
                    P = {c: math.log((pri[c] + 1) / N) for c in CLS}; hit[w] += max(CLS, key=lambda c: P[c] + sum(ev[c])) == GOLD[w]
                    q = {c: P[c] + sum(ev[c]) / len(ev[c]) for c in CLS}; z = max(q.values()); lp[w] += q[GOLD[w]] - z - math.log(sum(math.exp(v - z) for v in q.values()))
            return [hit[w] / DIV for w in test], [lp[w] / DIV for w in test]
        K = {"S": kinds(R, hd, rm, ""), "H": kinds(R, hd, rm, "H"), "F": kinds(R, hd, rm, "F"), "HF": kinds(R, hd, rm, "HF"), "true": [x["truth"] for x in R]}
        on = sorted({i for w in test for i, _ in occ[w]}); res = {k: evaluate(v) for k, v in {"none": None, **K}.items()}
        nul = {"H": [], "F": []}; a0 = sum(res["S"][0]) / len(test)
        for q in range(SHUF):
            for k, v in (("H", hd), ("F", rm)):
                have = [i for i in range(len(R)) if v[i]]; sh = have[:]; random.Random(1000 + q).shuffle(sh); u = v[:]
                for i, j in zip(have, sh): u[i] = v[j]
                nul[k].append(round(sum(evaluate(kinds(R, u if k == "H" else hd, u if k == "F" else rm, k))[0]) / len(test) - a0, 4))
            if q % 25 == 24: print(key, s, q + 1, flush=True)
        out["sites"][s] = dict(documents=len(R), with_hand=sum(map(bool, hd)), with_room=sum(map(bool, rm)), words=test, classes=dict(collections.Counter(GOLD[w] for w in test).most_common()), commonest=round(max(collections.Counter(GOLD[w] for w in test).values()) / len(test), 4),
            kinds_right={k: round(sum(v[i] == R[i]["truth"] for i in on) / len(on), 4) for k, v in K.items()}, documents_of_test_words=len(on), kinds_changed={k: sum(K[k][i] != K["S"][i] for i in on) for k in ("H", "F", "HF")},
            right={k: [round(x, 3) for x in v[0]] for k, v in res.items()}, logp={k: [round(x, 4) for x in v[1]] for k, v in res.items()}, shuffled=nul)
        json.dump(out, open(ROOT + f"/data/z359_{key}.json", "w"), ensure_ascii=False)
def join():
    import numpy as np
    rng = np.random.default_rng(359); out = {"test": "Z359"}
    for key in ("hand", "wide"):
        d = json.load(open(ROOT + f"/data/z359_{key}.json"))["sites"]; o = {}
        for s, x in d.items():
            o[s] = dict({k: x[k] for k in ("documents", "with_hand", "with_room", "classes", "commonest", "kinds_right", "documents_of_test_words", "kinds_changed")}, words=len(x["words"]), right={k: round(float(np.mean(v)), 4) for k, v in x["right"].items()}, logp={k: round(float(np.mean(v)), 4) for k, v in x["logp"].items()})
        o["gains"] = {}
        for k in ("H", "F", "HF", "true"):
            g = {}
            for m in ("right", "logp"):
                df = {s: np.array(x[m][k]) - np.array(x[m]["S"]) for s, x in d.items()}; bt = {s: v[rng.integers(0, len(v), (10000, len(v)))] for s, v in df.items()}
                pool = np.concatenate(list(df.values())).mean(); bp = np.concatenate(list(bt.values()), 1).mean(1); ci = lambda b: [round(float(q), 4) for q in np.percentile(b, [2.5, 97.5])]
                g[m] = dict({s: dict(gain=round(float(v.mean()), 4), ci95=ci(bt[s].mean(1))) for s, v in df.items()}, pooled=dict(gain=round(float(pool), 4), ci95=ci(bp)))
            if k in "HF" and k != "HF": g["p_shuffled"] = {s: round((sum(q >= g["right"][s]["gain"] - 1e-9 for q in x["shuffled"][k]) + 1) / (len(x["shuffled"][k]) + 1), 4) for s, x in d.items()}; g["shuffled_mean"] = {s: round(float(np.mean(x["shuffled"][k])), 4) for s, x in d.items()}
            o["gains"][k] = g
        for k in ("H", "F"):
            r = o["gains"][k]["right"]; p = r["pooled"]; o["gains"][k]["verdict"] = "PASSES" if r["KN"]["gain"] > 0 and r["PY"]["gain"] > 0 and p["ci95"][0] > 0 else "FAILS" if p["gain"] <= 0 or p["ci95"][1] < .02 else "UNDECIDED"
        out[key] = o
    h = out["hand"]["gains"]; out["verdict"] = {"hand": h["H"]["verdict"], "findspot": h["F"]["verdict"]}
    out["predictions"] = {"P1": h["H"]["verdict"] != "PASSES" and all(h["H"]["right"][s]["gain"] < .03 for s in ("KN", "PY")), "P2": h["F"]["verdict"] != "PASSES", "P3": all(h["true"]["right"][s]["gain"] < .05 for s in ("KN", "PY"))}
    json.dump(out, open(ROOT + "/data/z359_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
if __name__ == "__main__": join() if sys.argv[1] == "join" else run(sys.argv[1])
