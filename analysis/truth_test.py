"""Acceptance test for any 'does it make sense' score (8 Dec): on Linear B, does the true reading (gold kinds) beat
what a search finds? Score here = how well word kinds predict held-out usage: for every occurrence, its slot,
the next token (number / goods sign / word / end), the goods sign beside it and the size of its number, under a
model learned on training documents (categorical, smoothed). Assignments compared on held-out documents:
gold kinds; kinds found by search (each word moved to the kind that best predicts its training occurrences,
started from gold); gold kinds shuffled among words. 10 random half-splits of Knossos + Pylos documents.
If search kinds beat gold on held-out documents too, usage alone cannot single out the true reading."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections, math, sys
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
KINDS = sorted(set(GOLD.values()))
GOODS = {"GRA": "grain", "HORD": "grain", "VIN": "wine", "OLE": "oil", "NI": "figs", "OLIV": "olives", "CYP": "cyperus",
         "VIR": "people", "MUL": "people", "OVIS": "animals", "CAP": "animals", "SUS": "animals", "BOS": "animals",
         "TELA": "cloth", "LANA": "wool", "AES": "bronze", "AUR": "gold"}
def occurrences(corpus, keep):
    out = []
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]
        W = [i for i, t in enumerate(T) if t.kind.value == "word"]
        def q(i): return i + 1 < len(T) and (T[i + 1].kind.value == "numeral" or (T[i + 1].kind.value == "logogram" and i + 2 < len(T) and T[i + 2].kind.value == "numeral"))
        E = [i for i in W if q(i)]
        for i in W:
            w = T[i].text
            if w not in GOLD: continue
            slot = "close" if (E and i == E[-1] and len(E) >= 3) else "entry" if i in E else "head" if i == W[0] else "phrase" if (i + 1 < len(T) and T[i + 1].kind.value == "word") else "inside"
            nx = T[i + 1] if i + 1 < len(T) else None
            nk = "end" if nx is None else nx.kind.value
            g = GOODS.get(nx.text.split("+")[0].split(":")[0].split("[")[0], "other") if (nx is not None and nx.kind.value == "logogram") else "none"
            num = None
            for j in (i + 1, i + 2):
                if j < len(T) and T[j].kind.value == "numeral" and T[j].text.isdigit(): num = int(T[j].text); break
            nb = "none" if num is None else "1" if num == 1 else "2-5" if num <= 5 else "6-20" if num <= 20 else ">20"
            out.append((d.id, w, (slot, nk, g, nb)))
    return out
def fit(occ, kind):
    C = [collections.defaultdict(collections.Counter) for _ in range(4)]; prior = collections.Counter()
    for _, w, f in occ:
        k = kind[w]; prior[k] += 1
        for a in range(4): C[a][k][f[a]] += 1
    V = [set(f[a] for _, _, f in occ) | {"?"} for a in range(4)]
    return C, prior, V
def logp(f, k, model):
    C, prior, V = model
    return sum(math.log((C[a][k][f[a]] + 0.5) / (sum(C[a][k].values()) + 0.5 * len(V[a]))) for a in range(4))
def heldout(occ, kind, model): return float(np.mean([logp(f, kind[w], model) for _, w, f in occ if w in kind]))
def search(train, kind, sweeps=10):
    kind = dict(kind); byw = collections.defaultdict(list)
    for _, w, f in train: byw[w].append(f)
    for _ in range(sweeps):
        model = fit(train, kind); ch = 0
        for w, F in byw.items():
            best = max(KINDS, key=lambda k: sum(logp(f, k, model) for f in F))
            if best != kind[w]: kind[w] = best; ch += 1
        if not ch: break
    return kind
occ = occurrences("damos", lambda i: i[:2] in ("KN", "PY"))
docs = sorted({o[0] for o in occ}); res = []
for s in range(10):
    rng = random.Random(s); rng.shuffle(docs); A = set(docs[: len(docs) // 2])
    tr = [o for o in occ if o[0] in A]; te = [o for o in occ if o[0] not in A]
    gold = {w: GOLD[w] for w in GOLD}
    sk = search(tr, gold)
    ws = list(gold); ks = [gold[w] for w in ws]; rng.shuffle(ks); shuf = dict(zip(ws, ks))
    r = {}
    for name, kd in (("gold", gold), ("search", sk), ("shuffled", shuf)):
        r[name] = round(heldout(te, kd, fit(tr, kd)), 3)
    r["search_moved"] = round(float(np.mean([sk[w] != gold[w] for w in gold if any(o[1] == w for o in tr)])), 3)
    res.append(r); print(s, r)
summ = {k: round(float(np.mean([r[k] for r in res])), 3) for k in res[0]}
summ["search beats gold on held-out documents"] = f"{sum(r['search'] > r['gold'] for r in res)} of {len(res)}"
print(summ)
json.dump(dict(splits=res, summary=summ), open(ROOT + "/data/truth_test.json", "w"), indent=1)
# ---- how many fixed anchors does the search need? Fix a share of words at their true kind, start the rest from the
# commonest kind, search on all documents, measure recovery of the free words (10 draws per share)
def search_free(occ, kind, free, sweeps=10):
    kind = dict(kind); byw = collections.defaultdict(list)
    for _, w, f in occ: byw[w].append(f)
    for _ in range(sweeps):
        model = fit(occ, kind); ch = 0
        for w in free:
            if w not in byw: continue
            best = max(KINDS, key=lambda k: sum(logp(f, k, model) for f in byw[w]))
            if best != kind[w]: kind[w] = best; ch += 1
        if not ch: break
    return kind
curve = {}
present = sorted({w for _, w, _ in occ})
common = collections.Counter(GOLD[w] for w in present).most_common(1)[0][0]
for share in (0.1, 0.25, 0.5, 0.75, 0.9):
    accs, base = [], []
    for s in range(10):
        rng = random.Random(100 + s); ws = present[:]; rng.shuffle(ws); na = int(share * len(ws))
        anchors, free = set(ws[:na]), ws[na:]
        kind = {w: (GOLD[w] if w in anchors else common) for w in present}
        kd = search_free(occ, kind, free)
        accs.append(np.mean([kd[w] == GOLD[w] for w in free])); base.append(np.mean([common == GOLD[w] for w in free]))
    curve[share] = dict(free_words=len(free), recovery=round(float(np.mean(accs)), 3), commonest_kind=round(float(np.mean(base)), 3))
    print("anchors", share, curve[share])
summ["anchor curve"] = curve
json.dump(dict(splits=res, summary=summ), open(ROOT + "/data/truth_test.json", "w"), indent=1)
