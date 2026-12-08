"""Owner's to-do B: from kinds to a network. Each account is read as heading -> entries -> total:
  heading words  - words before the first entry that carries a quantity (and carry none themselves)
  entries        - words followed by a quantity (a number, or a goods sign and a number)
  totals         - KU-RO / PO-TO-KU-RO (Linear A), to-so / to-sa (Linear B)
Relations: heads (heading word -> entry), sibling (two entries on one document), totals (total word -> entry).
Calibration on Linear B (Knossos + Pylos, gold kinds from lb_gold.py): can a heading word's kind be told from the
kinds of the entries it heads? Each heading word with gold kind and 2+ kinded entries is described by the shares of
person/place/goods/other among its entries; leave-one-out nearest centroid against kinds shuffled (10,000).
Then Linear A, with entry kinds from outside labels and list spreading (not from the ending-based models).
Writes data/word_network.json (edges with documents, per-heading entry-kind mix, calibration)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, random, sys, itertools
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
TOT = {"lineara": {"KU-RO", "PO-TO-KU-RO"}, "damos": {"to-so", "to-sa"}}
def structure(corpus, keep):
    E = collections.defaultdict(lambda: collections.defaultdict(set))   # rel -> (a, b) -> docs
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]
        def qty(i):
            k = T[i + 1].kind.value if i + 1 < len(T) else "end"
            return k == "numeral" or (k == "logogram" and i + 2 < len(T) and T[i + 2].kind.value == "numeral")
        W = [i for i, t in enumerate(T) if t.kind.value == "word" and "-" in t.text and not any(c in t.text for c in "[]?")]
        num = [i for i in W if qty(i) and T[i].text not in TOT[corpus]]
        if not num: continue
        head = [i for i in W if i < num[0] and not qty(i)]
        tots = [i for i in W if T[i].text in TOT[corpus]]
        for h in head:
            for e in num: E["heads"][(T[h].text, T[e].text)].add(d.id)
        for a, b in itertools.combinations(sorted({T[e].text for e in num}), 2): E["sibling"][(a, b)].add(d.id)
        for t in tots:
            for e in num:
                if e < t: E["totals"][(T[t].text, T[e].text)].add(d.id)
    return E
def mix(E, kind, K):
    """per heading word: counts of entry kinds (each entry word counted once)"""
    M = collections.defaultdict(collections.Counter)
    for (h, e), docs in E["heads"].items():
        k = kind.get(e)
        if k: M[h][k if k in K else "other"] += 1
    return M
def loo(X, Y, rng, n=10000):
    """leave-one-out nearest centroid (vectorised), against labels shuffled n times"""
    X = np.array(X, float); ks = sorted(set(Y)); y = np.array([ks.index(k) for k in Y]); m = len(y); c = len(ks)
    def acc(y):
        S = np.zeros((c, X.shape[1])); np.add.at(S, y, X); N = np.bincount(y, minlength=c).astype(float)
        C = np.repeat(S[None], m, 0); Nn = np.repeat(N[None], m, 0)
        C[np.arange(m), y] -= X; Nn[np.arange(m), y] -= 1
        ok = Nn > 0; C = C / np.where(ok, Nn, 1)[:, :, None]
        D = np.linalg.norm(C - X[:, None, :], axis=2); D[~ok] = np.inf
        return float((D.argmin(1) == y).mean())
    a = acc(y); nl = np.array([acc(rng.permutation(y)) for _ in range(n)])
    return dict(words=len(Y), kinds=dict(collections.Counter(Y)), accuracy=round(a, 3), shuffled=round(float(nl.mean()), 3), p=float(((nl >= a).sum() + 1) / (n + 1)),
                majority=round(max(collections.Counter(Y).values()) / len(Y), 3))
if __name__ == "__main__":
    NP = int(sys.argv[1]) if len(sys.argv) > 1 else 10000; rng = np.random.default_rng(8); out = {}
    K = ["person", "place", "goods", "transaction"]
    EB = structure("damos", lambda i: i[:2] in ("KN", "PY"))
    GB = {w: ("transaction" if k == "function" else k) for w, k in GOLD.items()}
    MB = mix(EB, GB, K)
    H = [h for h in MB if h in GB and sum(MB[h].values()) >= 2]
    X = [[MB[h][k] / sum(MB[h].values()) for k in K + ["other"]] for h in H]; Y = [GB[h] for h in H]
    out["Linear B calibration: heading kind from the kinds of its entries"] = loo(X, Y, rng, NP)
    print(out["Linear B calibration: heading kind from the kinds of its entries"])
    EA = structure("lineara", lambda i: True)
    J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
    lab = J("roles3")["labelled"]; lc = J("list_calibration")["Linear A words given a kind by their list"]["words"]
    KA = {w: x["kind"] for w, x in lc.items()}; KA.update(lab)
    MA = mix(EA, KA, K)
    out["Linear A headings with 2+ kinded entries"] = {h: dict(c) for h, c in sorted(MA.items(), key=lambda x: -sum(x[1].values())) if sum(c.values()) >= 2}
    HA = [h for h in MA if h in lab and sum(MA[h].values()) >= 2]
    if len(set(lab[h] for h in HA)) > 1:
        XA = [[MA[h][k] / sum(MA[h].values()) for k in K + ["other"]] for h in HA]; YA = [lab[h] for h in HA]
        out["Linear A check on outside-labelled headings"] = loo(XA, YA, rng, NP); print(out["Linear A check on outside-labelled headings"])
    edges = []
    for rel, D in EA.items():
        for (a, b), docs in D.items(): edges.append(dict(rel=rel, a=a, b=b, documents=sorted(docs)))
    out["Linear A edges"] = dict(count=len(edges), by_relation=dict(collections.Counter(e["rel"] for e in edges)), words=len({x for e in edges for x in (e["a"], e["b"])}))
    out["edges"] = edges
    print({k: v for k, v in out.items() if k not in ("edges", "Linear A headings with 2+ kinded entries")})
    print(list(out["Linear A headings with 2+ kinded entries"].items())[:25])
    json.dump(out, open(ROOT + "/data/word_network.json", "w"), indent=1, ensure_ascii=False)
