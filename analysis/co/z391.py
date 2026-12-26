"""Z391 (data/z391_key.json), scenario 'the snowball': can a few known words unlock others, until the whole vocabulary is
read? On Linear B, with k known words, every other word gets the class of its most similar known words (commodity signs,
neighbours, number, place in the document) and is accepted when the vote is clear; accepted words join the known ones and
the step repeats. Counts the net correct words gained per known word (R; above 1 the snowball grows).
Also counts how few meanings would have to be known to read Linear A's accounts. Writes data/z391_result.json."""
import os, sys, json, re, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path[:0] = [ROOT + "/analysis", ROOT + "/analysis/co"]
import aegean, lb_gold, lb_gold_series
from concept_prior import FIELD
from corpus_corrections import load_lineara
NS = int(os.environ.get("NS", 20))
KEY = {w: k for w, k in {**lb_gold_series.SERIES_GOLD, **lb_gold.GOLD}.items() if k in ("person", "place")}
KEY.update({w: f for f, s in FIELD.items() for w in s.split()})
cl = lambda w: "-" in w and not re.search(r"[\[\]?⟦⟧•̣]", w)
def rows(D):
    F = collections.defaultdict(collections.Counter)
    for d in D:
        T = [t for t in d.tokens if t.kind.value != "separator"]; L = {"L:" + re.split(r"[+:;]", t.text)[0] for t in T if t.kind.value == "logogram"}; W = {t.text for t in T if t.kind.value == "word" and cl(t.text)}
        for i, t in enumerate(T):
            if t.kind.value != "word" or not cl(t.text): continue
            c = F[t.text]; c.update(L); c.update("W:" + w for w in W if w != t.text); n = T[i + 1] if i + 1 < len(T) else None
            c["N:" + (n.kind.value if n else "end")] += 1; c["P:" + ("first" if i == 0 else "mid" if n else "last")] += 1
            if n is not None and n.kind.value == "numeral": c["Q:" + ("1" if n.text == "1" else "more")] += 1
            if n is not None and n.kind.value == "logogram": c["B:" + n.text] += 1
    return F
def mat(F, ws):
    df = collections.Counter(k for w in F for k in F[w]); n = len(F); ix = {k: i for i, k in enumerate(k for k in sorted(df) if df[k] >= 2)}
    X = np.zeros((len(ws), len(ix)), np.float32)
    for a, w in enumerate(ws):
        for k, c in F[w].items():
            if k in ix: X[a, ix[k]] = (1 + np.log(c)) * np.log(n / df[k])
    return X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-9)
def snowball(X, y, k, rng, thr, K=5, rounds=20):
    n = len(y); known = np.zeros(n, bool); lab = np.empty(n, object); s = rng.choice(n, min(k, n - 1), replace=False); known[s] = True; lab[s] = y[s]; S = X @ X.T; first = None
    for r in range(rounds):
        kn = np.flatnonzero(known); un = np.flatnonzero(~known); add = []
        if not len(un): break
        for u in un:
            o = kn[np.argsort(-S[u, kn])[:K]]; v = collections.Counter()
            for j in o:
                if S[u, j] > 0: v[lab[j]] += S[u, j]
            if v and len(o) == K:
                b, w = v.most_common(1)[0]
                if w / sum(v.values()) >= thr and w >= 0.3: add.append((u, b))
        if not add: break
        for u, b in add: known[u] = True; lab[u] = b
        g = sum(y[u] == b for u, b in add); first = first or (len(add), g)
    new = known.copy(); new[s] = False; nn = int(new.sum()); c = int((lab[new] == y[new]).sum())
    base = collections.Counter(y[s]).most_common(1)[0][0]; bc = int((y[new] == base).sum())
    return nn, c, bc, first or (0, 0)
if __name__ == "__main__":
    D = [d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")]; O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
    A = [d for d in load_lineara() if any(x in str(O.get(d.id, {}).get("object", "")).lower() for x in ("tablet", "roundel", "nodule", "page", "lame", "bar", "label"))]
    ntok = sum(cl(t.text) for d in A for t in d.tokens if t.kind.value == "word"); rng = np.random.default_rng(391); res = {"test": "Z391", "linear_a_account_word_uses": ntok, "snowball": {}}
    for size in ("Linear A's size", "all of Linear B (Knossos and Pylos)"):
        for k in (10, 20, 40, 80, 160):
            out = []
            for s in range(NS if size[0] == "L" else 4):
                if size[0] == "L":
                    p = rng.permutation(len(D)); S, c = [], 0
                    for i in p:
                        S.append(D[i]); c += sum(cl(t.text) for t in D[i].tokens if t.kind.value == "word")
                        if c >= ntok: break
                else: S = D
                if size[0] == "L" or s == 0: F = rows(S); ws = sorted(w for w in F if w in KEY); X = mat(F, ws); y = np.array([KEY[w] for w in ws], object)
                if len(ws) > k + 10: out.append((len(ws),) + snowball(X, y, k, rng, .7))
            if not out: continue
            a = np.array([o[:4] for o in out], float); f = np.array([o[4] for o in out], float)
            r = dict(key_words=round(a[:, 0].mean(), 1), accepted=round(a[:, 1].mean(), 1), correct=round(a[:, 2].mean(), 1), precision=round(float(a[:, 2].sum() / max(a[:, 1].sum(), 1)), 3), always_commonest=round(float(a[:, 3].sum() / max(a[:, 1].sum(), 1)), 3),
                     net_gain_per_known=round(float(((2 * a[:, 2] - a[:, 1]) / k).mean()), 3), net_gain_first_round=round(float(((2 * f[:, 1] - f[:, 0]) / k).mean()), 3), draws=len(out))
            res["snowball"][f"{size}, k={k}"] = r; print(size, k, r, flush=True)
    # ---- how few meanings are needed
    LED = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
    def status(w):
        v = LED.get(w, {})
        if v.get("label") in ("person", "place", "name") and max(v.get("name_class") or 0, v.get("label_p") or 0) >= .5 or (v.get("name_class") or 0) >= .5: return "name"
        if w in ("KU-RO", "PO-TO-KU-RO", "KI-RO"): return "known"
        return "unknown"
    docs = [[t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text] for d in A]; docs = [x for x in docs if x]; c = collections.Counter(w for x in docs for w in x)
    st = collections.Counter(status(w) for x in docs for w in x); un = [w for w, _ in c.most_common() if status(w) == "unknown"]; know = {w for w in c if status(w) != "unknown"}; cur = {}
    for k in (0, 5, 10, 20, 50, 100, 200, len(un)):
        K = know | set(un[:k]); cur[k] = round(sum(all(w in K for w in x) for x in docs) / len(docs), 3)
    res["coverage"] = dict(documents=len(docs), word_uses=sum(c.values()), uses_by_status=dict(st), unknown_types=len(un), unknown_used_once=sum(c[w] == 1 for w in un), unknown_3plus=[(w, c[w]) for w in un if c[w] >= 3], share_of_documents_fully_read_after_k_more_words=cur)
    print(res["coverage"]); json.dump(res, open(ROOT + "/data/z391_result.json", "w"), indent=1, ensure_ascii=False)
