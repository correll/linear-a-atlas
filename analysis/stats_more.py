"""More statistics, each with a control.
1 Association matrix between object attributes (bias-corrected Cramer's V, permutation p, BH).
2 Which goods are recorded together on tablets (hypergeometric, BH).
3 Words that occur together on the same documents (hypergeometric, BH) -> network.
4 Sign position profiles: Linear A vs Linear B Knossos, per shared sign (Spearman, permutation).
5 Quantities recorded per commodity.
Run from the repository root: python3 analysis/stats_more.py"""
import json, math, random, re, collections, itertools
import numpy as np
from scipy import stats
import aegean
random.seed(42); np.random.seed(42)
O = json.load(open("data/objects.json"))
def bh(ps):
    ps = np.asarray(ps, float); n = len(ps); o = np.argsort(ps); q = np.empty(n); prev = 1
    for r, i in enumerate(o[::-1]):
        rank = n - r; prev = min(prev, ps[i] * n / rank); q[i] = prev
    return q
# ---------- 1 association matrix
pb = lambda p: (None if not p else "MM" if p.startswith("MM") else "LM IA" if p == "LMIA" else "LM IB" if p == "LMIB" else "LM I" if p == "LMI" else "later")
top_sites = [s for s, _ in collections.Counter(o["site"] for o in O).most_common(8)]
VARS = {
    "site": lambda o: o["site"] if o["site"] in top_sites else "other site",
    "object type": lambda o: o.get("group"),
    "period": lambda o: pb(o.get("period")),
    "commodity": lambda o: (o.get("commodities") or [None])[0],
    "nodule mark": lambda o: o.get("mark"),
    "meaning cluster": lambda o: o.get("cluster"),
    "has seal": lambda o: bool(o.get("seal")),
    "has KU-RO total": lambda o: bool(o.get("kuro")),
    "scribe known": lambda o: bool(o.get("scribe")),
    "text length": lambda o: (None if not o.get("n_signs") else "1-2 signs" if o["n_signs"] <= 2 else "3-10" if o["n_signs"] <= 10 else "11-30" if o["n_signs"] <= 30 else "31+"),
    "size": lambda o: (None if not o.get("h_cm") else "small" if o["h_cm"] * o["w_cm"] < 25 else "medium" if o["h_cm"] * o["w_cm"] < 60 else "large"),
    "in Linear B": lambda o: bool(o.get("in_linear_b")),
    "SigLA differs": lambda o: bool(o.get("reading_differs")) if o.get("sigla_reading") else None,
}
def cramer(x, y):
    xs, ys = sorted(set(x), key=str), sorted(set(y), key=str)
    if len(xs) < 2 or len(ys) < 2: return 0.0, None
    xi = {v: i for i, v in enumerate(xs)}; yi = {v: i for i, v in enumerate(ys)}
    t = np.zeros((len(xs), len(ys)))
    for a, b in zip(x, y): t[xi[a], yi[b]] += 1
    n = t.sum(); e = t.sum(1, keepdims=True) * t.sum(0, keepdims=True) / n
    chi2 = ((t - e) ** 2 / np.where(e == 0, 1, e)).sum()
    r, k = t.shape; phi2 = chi2 / n
    phi2c = max(0, phi2 - (k - 1) * (r - 1) / (n - 1)); rc = r - (r - 1) ** 2 / (n - 1); kc = k - (k - 1) ** 2 / (n - 1)
    return (math.sqrt(phi2c / max(1e-9, min(kc - 1, rc - 1))) if min(kc, rc) > 1 else 0.0), chi2
names = list(VARS)
cells = []
for a, b in itertools.combinations(names, 2):
    pairs = [(VARS[a](o), VARS[b](o)) for o in O]
    pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
    if len(pairs) < 30: continue
    x = [p[0] for p in pairs]; y = [p[1] for p in pairs]
    v, chi = cramer(x, y)
    if chi is None: continue
    null = []
    yy = y[:]
    for _ in range(10000):
        random.shuffle(yy); null.append(cramer(x, yy)[0])
    p = (1 + sum(nv >= v for nv in null)) / 10001
    cells.append({"a": a, "b": b, "n": len(pairs), "v": round(v, 3), "null_max": round(max(null), 3), "p": p})
q = bh([c["p"] for c in cells])
for c, qq in zip(cells, q): c["q"] = round(float(qq), 4)
TRIVIAL = {frozenset(p) for p in [("object type", "nodule mark"), ("object type", "has seal"), ("object type", "text length"), ("object type", "meaning cluster"), ("nodule mark", "has seal"), ("nodule mark", "text length"), ("meaning cluster", "nodule mark"), ("meaning cluster", "text length"), ("object type", "commodity"), ("commodity", "has KU-RO total"), ("object type", "has KU-RO total"), ("meaning cluster", "commodity"), ("object type", "size"), ("text length", "has KU-RO total"), ("meaning cluster", "has seal")]}
for c in cells: c["by_construction"] = frozenset((c["a"], c["b"])) in TRIVIAL
json.dump({"vars": names, "cells": cells}, open("data/assoc_matrix.json", "w"), indent=0)
print("1 matrix:", len(cells), "pairs;", sum(c["q"] < 0.05 for c in cells), "significant")
# ---------- 2 commodity co-occurrence on tablets
T = [o for o in O if o.get("object") == "Tablet"]
N = len(T); fam = collections.Counter(c for o in T for c in set(o.get("commodities") or []))
rows = []
for a, b in itertools.combinations(sorted(fam), 2):
    k = sum(1 for o in T if a in (o.get("commodities") or []) and b in (o.get("commodities") or []))
    na, nb = fam[a], fam[b]; exp = na * nb / N
    p_over = stats.hypergeom.sf(k - 1, N, na, nb); p_under = stats.hypergeom.cdf(k, N, na, nb)
    rows.append({"a": a, "b": b, "together": k, "expected": round(exp, 2), "ratio": round(k / exp, 2) if exp else None, "p_more": float(p_over), "p_fewer": float(p_under)})
qo = bh([r["p_more"] for r in rows]); qu = bh([r["p_fewer"] for r in rows])
for r, a, b in zip(rows, qo, qu): r["q_more"] = round(float(a), 4); r["q_fewer"] = round(float(b), 4); r["p_more"] = round(r["p_more"], 5); r["p_fewer"] = round(r["p_fewer"], 5)
json.dump({"tablets": N, "counts": fam, "pairs": rows}, open("data/commodity_pairs.json", "w"), indent=0)
print("2 commodity pairs:", [(r["a"], r["b"], r["together"], r["expected"]) for r in rows if r["q_more"] < 0.05 or r["q_fewer"] < 0.05])
# ---------- 3 word co-occurrence network (documents with words)
docs = [o for o in O if o.get("words")]
W = [set(w for w in o["words"].split() if "-" in w) for o in docs]
cnt = collections.Counter(w for s in W for w in s); D = len(W)
freq = {w for w, c in cnt.items() if c >= 3}
pc = collections.Counter()
for s in W:
    for a, b in itertools.combinations(sorted(s & freq), 2): pc[(a, b)] += 1
edges = []
for (a, b), k in pc.items():
    if k < 2: continue
    p = stats.hypergeom.sf(k - 1, D, cnt[a], cnt[b])
    edges.append({"a": a, "b": b, "together": k, "a_n": cnt[a], "b_n": cnt[b], "expected": round(cnt[a] * cnt[b] / D, 3), "p": float(p)})
qq = bh([e["p"] for e in edges]) if edges else []
for e, x in zip(edges, qq): e["q"] = round(float(x), 5); e["p"] = float(f"{e['p']:.3g}")
edges = [e for e in edges if e["q"] < 0.05]
site_of = collections.defaultdict(collections.Counter)
for o, s in zip(docs, W):
    for w in s: site_of[w][o["site"]] += 1
nodes = sorted({w for e in edges for w in (e["a"], e["b"])})
json.dump({"docs": D, "nodes": [{"word": w, "n": cnt[w], "site": site_of[w].most_common(1)[0][0]} for w in nodes], "edges": edges}, open("data/word_network.json", "w"), ensure_ascii=False, indent=0)
print("3 word network:", len(nodes), "words,", len(edges), "significant pairs")
# ---------- 4 sign position profiles A vs B (Knossos)
SUB = str.maketrans("₂₃", "23")
aw = {w.translate(SUB).lower() for o in O for w in (o.get("words") or "").split() if "-" in w and "*" not in w and "+" not in w}
bw = set()
for d in aegean.load("damos"):
    if d.meta.site != "Knossos": continue
    for t in d.tokens:
        if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?<>{}*]", t.text): bw.add(t.text.lower())
def profile(words):
    c = collections.defaultdict(lambda: [0, 0, 0])
    for w in words:
        s = w.split("-")
        for i, x in enumerate(s): c[x][0 if i == 0 else 2 if i == len(s) - 1 else 1] += 1
    return c
PA, PB = profile(aw), profile(bw)
shared = sorted(s for s in PA if s in PB and sum(PA[s]) >= 8 and sum(PB[s]) >= 8)   # sorted: permutation nulls must not depend on hash order
ini = lambda P, s: P[s][0] / sum(P[s]); fin = lambda P, s: P[s][2] / sum(P[s])
res4 = {}
for lab, f in [("initial", ini), ("final", fin)]:
    a = [f(PA, s) for s in shared]; b = [f(PB, s) for s in shared]
    rho = stats.spearmanr(a, b).correlation
    null = []
    for _ in range(10000):
        bb = b[:]; random.shuffle(bb); null.append(stats.spearmanr(a, bb).correlation)
    res4[lab] = {"rho": round(float(rho), 3), "null_max": round(float(max(null)), 3), "p": (1 + sum(x >= rho for x in null)) / 10001}
sp_rows = [{"sign": s.upper(), "a_n": sum(PA[s]), "a_initial": round(ini(PA, s), 3), "a_final": round(fin(PA, s), 3), "b_n": sum(PB[s]), "b_initial": round(ini(PB, s), 3), "b_final": round(fin(PB, s), 3)} for s in shared]
json.dump({"signs": len(shared), "tests": res4, "rows": sp_rows}, open("data/sign_position.json", "w"), indent=0)
print("4 sign position:", len(shared), "signs", res4)
# ---------- 5 quantities by commodity
C = {d.id: d for d in aegean.load("lineara")}
def famof(t):
    return ("grain" if t.startswith("GRA") else "wine" if t.startswith("VIN") else "oil" if t.startswith("OLE") else "olives" if t.startswith("OLIV") else "figs" if t == "NI" else "cyperus" if t.startswith("CYP") else "people" if t.startswith("VIR") else "livestock" if re.match(r"(\*21|\*22|\*85|OVI|CAP|SUS|BOS)", t) else "cloth" if t.startswith("*164") or t.startswith("TELA") else None)
Q = collections.defaultdict(list); FR = collections.Counter(); TOT = collections.Counter()
for o in T:
    d = C.get(o["id"])
    if not d: continue
    cur = None; prev_word = None
    for t in d.tokens:
        k = t.kind.value
        if k == "logogram":
            f = famof(t.text)
            if f: cur = f
        elif k == "word": prev_word = t.text
        elif k == "numeral" and cur:
            if prev_word in ("KU-RO", "PO-TO-KU-RO"): continue
            if re.fullmatch(r"\d+", t.text): Q[cur].append(int(t.text)); TOT[cur] += 1
            else: FR[cur] += 1
qrows = []
for f, v in sorted(Q.items(), key=lambda kv: -len(kv[1])):
    v = np.array(v)
    qrows.append({"commodity": f, "entries": int(len(v)), "median": float(np.median(v)), "mean": round(float(v.mean()), 1), "max": int(v.max()), "share_with_fractions_pct": round(100 * FR[f] / max(1, TOT[f] + FR[f])), "share_round_10_pct": round(100 * float(np.mean(v % 10 == 0)))})
kw = stats.kruskal(*[Q[r["commodity"]] for r in qrows if r["entries"] >= 10])
json.dump({"rows": qrows, "kruskal_p": float(kw.pvalue)}, open("data/quantities.json", "w"), indent=0)
print("5 quantities:", qrows, "Kruskal p", kw.pvalue)
