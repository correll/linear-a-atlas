"""Z389 (data/z389_key.json), scenario 'the prayer was read because prayers are alike': learn from dedications in known
languages (Sumerian votive objects, Urartian royal objects, Latin altars) how a deity's name, a dedicant's name and the
verb behave in a small set of short inscriptions, using only features that do not depend on word order; check on a
language left out of the training; then apply to the Minoan libation formula. Writes data/z389_result.json."""
import os, sys, json, re, csv, random, collections, zipfile
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
from corpus_corrections import load_lineara
H = os.path.expanduser("~/Downloads/"); ND = int(os.environ.get("ND", 60)); NP = int(os.environ.get("NP", 2000)); ROLES = ["DEITY", "PERSON", "VERB", "OTHER"]
def lem(Z, p):
    try: d = json.load(Z.open(p))
    except Exception: return []
    out = []
    def w(n):
        if n.get("node") == "l":
            f = n["f"]; out.append((f.get("form"), f.get("cf"), f.get("pos") or ""))
        for x in n.get("cdl", []): w(x)
    w(d); return out
def orole(p): return "DEITY" if p == "DN" else "PERSON" if p in ("PN", "RN") else "VERB" if p.startswith("V") and p != "V/i" else "OTHER"
def oracc(z, proj, keep):
    Z = zipfile.ZipFile(z); c = json.load(Z.open(proj + "/catalogue.json"))["members"]; T = []
    for k in sorted(c):
        if not keep(c[k]): continue
        t = [(cf, form, orole(p)) for form, cf, p in lem(Z, f"{proj}/corpusjson/{k}.json") if cf]
        if len(t) >= 3: T.append((c[k].get("provenience") or "?", t))
    return T
VOT = {"vessel", "bowl", "vase", "cup", "mace head", "statue", "statuette", "anthropomorphic statue", "plaque", "bead", "stele"}
def latin():
    P = collections.defaultdict(set)
    csv.field_size_limit(10**9)
    for r in csv.DictReader(open(H + "linear-a-corpora/edh/edh_data_pers.csv", encoding="utf-8")):
        for c in ("nomen", "cognomen", "praenomen"):
            for x in re.findall(r"[a-z]+", (r.get(c) or "").lower()): P[r["hd_nr"]].add(x[:4])
    D = re.compile(r"^(iov|iupp|iup|mart|merc|herc|minerv|silvan|apoll|dian|vener|venus|iunon|iuno|fortun|geni|nymph|mithr|mitr|victoria|matron|matrib|deae|deo|deab|laribu|larib|liber[oi]|asclep|aescul|isid|serap|sarap|volcan|vulc|neptun|epon|nemes|hygi|sol[ie]$|terra|bon[ae]d|dis$|diis|campestr)")
    V = re.compile(r"^(solv|posu|posi|pone|dedi|dede|feci|fece|redd|dica|consac|consec|donav|donum|restit)")
    T = []
    for r in json.load(open(H + "linear-a-corpora/edh/titsac.json")):
        a = re.sub(r"\[\[|\]\]", "", r["a"]); a = re.sub(r"/(?=\S)(?<=\S/)", "", a); a = re.sub(r"[/|]", " ", a); toks = []
        for w in a.split():
            if "---" in w or "?" in w: continue
            w = re.sub(r"[^a-z]", "", w.lower())
            if len(w) < 3: continue
            st = w[:4]; role = "DEITY" if D.match(w) else "VERB" if V.match(w) else "PERSON" if st in P[r["id"]] else "OTHER"
            toks.append((w[:5], w, role))
        if len(toks) >= 3: T.append((r["site"], toks))
    return T
def minoan():
    F = json.load(open(ROOT + "/data/formula.json")); can = {(x["id"], x["form"]): x["canon"] for x in F}; ids = {x["id"]: x["site"] for x in F}; T = []
    for d in load_lineara():
        if d.id not in ids: continue
        t = []
        for w in d.tokens:
            if w.kind.value != "word" or "-" not in w.text: continue
            x = w.text; l = can.get((d.id, x)) or ("DIKTE" if "DI-KI-T" in x else x); t.append((l, x, None))
        if t: T.append((ids[d.id], t))
    return T
FE = ["share of texts", "forms per use", "sites per use", "neighbours per use", "length of its texts", "shared pair"]
def feats(T, nmin=3):
    df = collections.defaultdict(list)
    for i, (s, t) in enumerate(T):
        for j, (l, f, r) in enumerate(t): df[l].append((i, j, f, r, s))
    n = len(T); ml = np.mean([len(t) for _, t in T]); X, Y, W = [], [], []
    for l, U in sorted(df.items()):
        tx = {u[0] for u in U}
        if len(tx) < nmin: continue
        k = len(U); nb = set(); pr = collections.Counter()
        for i, j, *_ in U:
            t = T[i][1]
            for q in (j - 1, j + 1):
                if 0 <= q < len(t): nb.add((q > j, t[q][0])); pr[t[q][0]] += 1
        X.append([len(tx) / n, len({u[2] for u in U}) / k, len({u[4] for u in U}) / k, len(nb) / k, np.mean([len(T[i][1]) for i in tx]) / ml, (pr.most_common(1)[0][1] / k) if pr else 0])
        Y.append(collections.Counter(u[3] for u in U).most_common(1)[0][0]); W.append(l)
    return np.array(X, float).reshape(-1, len(FE)), Y, W
def draw(T, L, rng, n):
    out = []
    for s, t in rng.sample(T, n):
        m = min(len(t), max(1, rng.choice(L))); a = rng.randrange(len(t) - m + 1); out.append((s, t[a:a + m]))
    return out
def fit(X, Y, w, it=400, lam=1e-2):
    X1 = np.c_[X, np.ones(len(X))]; O = np.array([[y == r for r in ROLES] for y in Y], float); B = np.zeros((X1.shape[1], len(ROLES)))
    for _ in range(it):
        P = X1 @ B; P = np.exp(P - P.max(1, keepdims=True)); P /= P.sum(1, keepdims=True); B -= 1.0 * (X1.T @ ((P - O) * w[:, None]) / w.sum() + lam * B)
    return B
def pred(B, X):
    P = np.c_[X, np.ones(len(X))] @ B; P = np.exp(P - P.max(1, keepdims=True)); return P / P.sum(1, keepdims=True)
def auc(s, y):
    y = np.asarray(y, bool); a, b = y.sum(), (~y).sum()
    if not a or not b: return np.nan
    u, inv, c = np.unique(s, return_inverse=True, return_counts=True); rk = (np.cumsum(c) - (c - 1) / 2)[inv]; return (rk[y].sum() - a * (a + 1) / 2) / (a * b)
def weights(Y):
    c = collections.Counter(Y); return np.array([1 / c[y] for y in Y])
if __name__ == "__main__":
    M = minoan(); L = [len(t) for _, t in M]; n = len(M); rng = random.Random(389)
    S = {"Sumerian": oracc(H + "linear-a-corpora/oracc_royal/etcsri.zip", "etcsri", lambda c: c.get("object_type") in VOT),
         "Urartian": oracc(H + "linear-a-lexicons/ecut/ecut.zip", "ecut", lambda c: "metal" in str(c.get("genre")) or c.get("object_type") in ("stele", "slab", "cup")), "Latin": latin()}
    res = {"test": "Z389", "texts": {k: len(v) for k, v in S.items()}, "minoan_texts": n, "minoan_lengths": sorted(L), "features": FE, "held_out": {}}
    DR = {k: [feats(draw(T, L, rng, min(n, len(T)))) for _ in range(ND)] for k, T in S.items()}
    def pool(ks):
        X, Y, w = [], [], []
        for k in ks:
            x = np.vstack([a for a, _, _ in DR[k]]); mu, sd = x.mean(0), x.std(0) + 1e-9; y = [q for _, b, _ in DR[k] for q in b]; X.append((x - mu) / sd); Y += y; w.append(weights(y))
        return np.vstack(X), Y, np.concatenate(w)
    for k in S:
        B = fit(*pool([j for j in S if j != k])); x = np.vstack([a for a, _, _ in DR[k]]); mu, sd = x.mean(0), x.std(0) + 1e-9
        P = pred(B, (x - mu) / sd); lem_ = [q for _, _, c in DR[k] for q in c]; y = [q for _, b, _ in DR[k] for q in b]
        ls = sorted(set(lem_)); av = np.array([P[[i for i, q in enumerate(lem_) if q == l]].mean(0) for l in ls]); yl = [collections.Counter(y[i] for i, q in enumerate(lem_) if q == l).most_common(1)[0][0] for l in ls]
        r = {"recurring_words": len(ls), "words_per_draw": round(len(lem_) / ND, 1), "roles": dict(collections.Counter(yl))}; g = np.random.default_rng(1)
        for i, R in enumerate(ROLES):
            t = np.array([q == R for q in yl]); a = auc(av[:, i], t); z = np.array([auc(av[:, i], g.permutation(t)) for _ in range(NP)]) if 0 < t.sum() < len(t) else np.array([np.nan])
            r[R] = dict(auc=round(float(a), 3), p=round(float((1 + (z >= a).sum()) / (NP + 1)), 4))
        res["held_out"][k] = r; print(k, r, flush=True)
    ok = {R: sum(res["held_out"][k][R]["auc"] >= .65 and res["held_out"][k][R]["p"] < .05 for k in S) for R in ROLES}
    res["gate"] = {R: ("PASS" if ok[R] == 3 else "FAIL") for R in ROLES}; print(res["gate"])
    B = fit(*pool(list(S))); X, _, W = feats(M); Xs = (X - X.mean(0)) / (X.std(0) + 1e-9); P = pred(B, Xs)
    res["minoan"] = {w: dict(zip(FE, np.round(x, 2).tolist())) | {"probs": dict(zip(ROLES, np.round(p, 3).tolist()))} for w, x, p in zip(W, X, P)}
    for w, v in res["minoan"].items(): print(w, v)
    json.dump(res, open(ROOT + "/data/z389_result.json", "w"), indent=1, ensure_ascii=False)
