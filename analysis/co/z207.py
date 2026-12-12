"""Z207: lore rules (labelling functions, accuracies from the other archive) vs word statistics (anchors in the test
archive) vs both, at the word-kind layer on Linear B. Key: data/z207_key.json."""
import os, sys, json, random, collections, math
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
src = open(ROOT + "/analysis/co/z155_lore_bind.py").read().split("B = {k: {w for w")[0]
ns = {"__file__": ROOT + "/analysis/co/z155_lore_bind.py"}; exec(compile(src, "z155_lore_bind", "exec"), ns)   # records + rule conditions, no file writes
REC_OF, OCC, COND, ARCH = ns["REC_OF"], ns["occ"], ns["COND"], ns["arch"]
zs = open(ROOT + "/analysis/co/z153_lb_scaling.py").read(); z = {}; exec(compile(zs.split("def build(docs)")[0], "z153", "exec"), z)
GK, KINDS = z["GKIND"], z["KINDS"]; K = len(KINDS); KI = {k: i for i, k in enumerate(KINDS)}
RHO = 0.2; RULES = [r for r in COND if r.startswith("R")]
def eta(n): return (n / (1 + (n - 1) * RHO)) / n if n else 0.0
def words_in(a):
    return {w: [r for r in OCC[w] if ARCH(r) == a] for w in OCC if len({r["doc"] for r in OCC[w]}) >= 2 and w in GK and any(ARCH(r) == a for r in OCC[w])}
def fired(w, O):
    return [r for r in RULES if (COND[r](OCC[w]) if r == "R11_both_archives" else COND[r](O))]
def lf_tables(train, gk):
    base = np.ones(K); T = {r: np.ones(K) for r in RULES}
    for w, O in train.items():
        k = KI[gk[w]]; base[k] += 1
        for r in fired(w, O): T[r][k] += 1
    base /= base.sum(); return {r: np.log(v / v.sum()) - np.log(base) for r, v in T.items()}
def lore_score(test, LF):
    S = {}
    for w, O in test.items():
        f = fired(w, O); S[w] = eta(len(f)) * sum((LF[r] for r in f), np.zeros(K))
    return S
def feats(r): return ("slot:" + str(r["slot"]), "fam:" + str(r["fam"]), "nb:" + str(r["nb"]))
def data_score(test, anchors):
    bg = collections.Counter(f for O in test.values() for r in O for f in feats(r)); nbg = sum(bg.values()) / 3
    cnt = [collections.Counter() for _ in KINDS]; nk = np.zeros(K)
    for w in anchors:
        for r in test[w]:
            nk[KI[GK[w]]] += 1
            for f in feats(r): cnt[KI[GK[w]]][f] += 1
    V = {p: len({f for f in bg if f.startswith(p)}) for p in ("slot:", "fam:", "nb:")}
    S = {}
    for w, O in test.items():
        v = np.zeros(K)
        for r in O:
            for f in feats(r):
                pb = (bg[f] + 1) / (nbg + V[f.split(":")[0] + ":"])
                v += np.array([math.log((cnt[k][f] + 1) / (nk[k] + V[f.split(":")[0] + ":"]) / pb) for k in range(K)])
        S[w] = v * eta(len(O)); 
    return S
def score(S, words):
    pred = {w: int(np.argmax(S[w])) for w in words}; rec = []
    for k in range(K):
        ws = [w for w in words if KI[GK[w]] == k]
        if ws: rec.append(np.mean([pred[w] == k for w in ws]))
    ls = np.mean([S[w][KI[GK[w]]] - np.logaddexp.reduce(S[w]) for w in words])
    return round(float(np.mean(rec)), 3), round(float(ls), 3)
if __name__ == "__main__":
    out = {}; rng = random.Random(207); rs = random.Random(2071)
    for test_a, train_a in (("KN", "PY"), ("PY", "KN")):
        test, train = words_in(test_a), words_in(train_a)
        LF = lf_tables(train, GK); SL = lore_score(test, LF)
        byk = collections.defaultdict(list)
        for w in sorted(test): byk[GK[w]].append(w)
        R = collections.defaultdict(list); draws = []
        for _ in range(20):
            anchors = [w for k in KINDS for w in rng.sample(byk[k], min(5, len(byk[k]) - 2))]
            held = [w for w in test if w not in set(anchors)]; SD = data_score(test, anchors); draws.append((anchors, held, SD))
            R["lore"].append(score(SL, held)); R["data"].append(score(SD, held)); R["joint"].append(score({w: SD[w] + SL[w] for w in test}, held))
        res = {a: [round(float(np.mean([x[i] for x in v])), 3) for i in (0, 1)] for a, v in R.items()}
        null = []
        for _ in range(100):
            ws = sorted(train); ks = [GK[w] for w in ws]; rs.shuffle(ks); LFs = lf_tables(train, dict(zip(ws, ks))); SLs = lore_score(test, LFs)
            a, h, SD = draws[len(null) % 20]; null.append(score({w: SD[w] + SLs[w] for w in test}, h)[0])
        res["shuffled_lore_joint_balanced_q95"] = round(float(np.quantile(null, .95)), 3); res["shuffled_lore_joint_balanced_mean"] = round(float(np.mean(null)), 3)
        res["n_test_words"] = len(test); res["lore_fires_on"] = sum(1 for w, O in test.items() if fired(w, O)); res["kinds"] = {k: len(v) for k, v in byk.items()}
        res["rule_tables"] = {r: [round(float(x), 2) for x in LF[r]] for r in RULES}
        out[test_a] = res; print(test_a, {k: v for k, v in res.items() if k != "rule_tables"}, flush=True)
    ok = all(out[a]["joint"][0] > max(out[a]["lore"][0], out[a]["data"][0]) and out[a]["joint"][1] > max(out[a]["lore"][1], out[a]["data"][1])
             and out[a]["joint"][0] > out[a]["shuffled_lore_joint_balanced_q95"] for a in ("KN", "PY"))
    out["kinds_order"] = KINDS; out["verdict"] = "HOLDS" if ok else "FAILS"; print(out["verdict"])
    json.dump(out, open(ROOT + "/data/z207_word_layer.json", "w"), indent=1)
