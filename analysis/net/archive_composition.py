"""P7 archaeological output with a known answer: what did each archive administer? The integrated word-kind model
(channel_ablation.py: text statistics + network + geography + context) gives every word a posterior over person /
place / transaction / religious / other; an archive's composition is the token-weighted sum of posteriors over its
words. Known answer: Linear B, leave-one-archive-out (tables learned on the gold words of the other archives only),
predicted composition vs the gold composition of the held-out archive's gold words. Linear A: composition per site
with bootstrap intervals over documents; tables = Linear B + Linear A literature-free anchors (shrinkage m=10).
Writes data/archive_composition.json."""
import os, sys, json, math, random, collections
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
sys.path.insert(0, ROOT + "/analysis/net")
os.environ["CA_IMPORT"] = "1"
import importlib.util
spec = importlib.util.spec_from_file_location("ca", ROOT + "/analysis/net/channel_ablation.py")
src = open(ROOT + "/analysis/net/channel_ablation.py").read().split("COMBOS =")[0]   # definitions only
ns = {"__name__": "ca_defs"}; exec(compile(src, "ca_defs", "exec"), ns)
KINDS, CH, extract, add_listnb, tables, probs, post = ns["KINDS"], ns["CH"], ns["extract"], ns["add_listnb"], ns["tables"], ns["probs"], ns["post"]
import aegean, re
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
MAP_LB = ns["MAP_LB"]; LBXY = ns["LBXY"]; SITES = ns["SITES"]; ctype = ns["ctype"]
FE = [f for c in "SNGC" for f in CH[c]]; T_ = 1.5
lb_docs = [d for d in aegean.load("damos") if d.id[:2] in LBXY]
FB, NBB = extract(lb_docs, lambda d: d.id[:2], lambda s: LBXY.get(s), lambda d: " Z" in d.id, lambda d: "palace")
gold = {w: MAP_LB[k] for w, k in {**SERIES_GOLD, **GOLD}.items() if k in MAP_LB and w in FB}
tok_arch = collections.defaultdict(collections.Counter)
for d in lb_docs:
    for t in d.tokens:
        if t.kind.value == "word" and t.text in FB: tok_arch[d.id[:2]][t.text] += 1
def em_prior(rows, prior, iters=200):
    """Saerens et al. 2002 label-shift EM: rows = [(count, posterior under training prior)]; returns adapted prior."""
    pi = dict(prior)
    for _ in range(iters):
        acc = collections.Counter(); tot = 0
        for c, p in rows:
            q = {k: p[k] * pi[k] / prior[k] for k in KINDS}; z = sum(q.values())
            for k in KINDS: acc[k] += c * q[k] / z
            tot += c
        pi = {k: max(acc[k] / tot, 1e-6) for k in KINDS}
    return pi
def temper(p): q = {k: v ** (1 / T_) for k, v in p.items()}; z = sum(q.values()); return {k: v / z for k, v in q.items()}
res_lb = {}
for A in ("KN", "PY", "TH", "MY"):
    train = {w: k for w, k in gold.items() if not tok_arch[A][w] or any(tok_arch[B][w] for B in tok_arch if B != A)}
    train = {w: k for w, k in train.items() if tok_arch[A][w] == 0}
    add_listnb(FB, NBB, train); vals = {f: sorted({FB[w][f] for w in FB}) for f in FE}
    T, n = tables(FB, train, FE); P = probs(T, n, None, None, 0, vals, FE); prior = {k: (n[k] + 1) / (sum(n.values()) + 5) for k in KINDS}
    test = [w for w in tok_arch[A] if w in gold]
    pred = collections.Counter(); true = collections.Counter(); tot = 0
    allw = [w for w in tok_arch[A]]   # EM uses all of the archive's words, labels unseen
    pi = em_prior([(tok_arch[A][w], post(FB[w], P, prior, FE)) for w in allw], prior) if os.environ.get("EM") else dict(prior)
    for w in test:
        c = tok_arch[A][w]; p0 = post(FB[w], P, prior, FE); q = {k: p0[k] * pi[k] / prior[k] for k in KINDS}; z = sum(q.values()); p = {k: v / z for k, v in q.items()}; tot += c
        for k in KINDS: pred[k] += c * p[k]
        true[gold[w]] += c
    res_lb[A] = dict(tokens=tot, gold={k: round(true[k] / tot, 3) for k in KINDS}, predicted={k: round(pred[k] / tot, 3) for k in KINDS},
                     abs_error=round(sum(abs(true[k] - pred[k]) for k in KINDS) / tot / 2, 3))
    print(A, res_lb[A])
# Linear A
la_docs = list(aegean.load("lineara"))
FA, NBA = extract(la_docs, lambda d: d.meta.site, lambda s: (SITES[s]["lat"], SITES[s]["lon"]) if s in SITES and SITES[s].get("lat") is not None else None,
                  lambda d: re.search(r"[A-Z]Z[a-g]", d.id) is not None, lambda d: ctype(SITES.get(d.meta.site, {}).get("site_type")))
for w in FB: FB[w]["context"] = "palace"
ANC = {w: k for w, k in json.load(open(ROOT + "/data/litfree.json"))["literature_free_anchors"]["words"].items() if w in FA}
add_listnb(FB, NBB, gold); add_listnb(FA, NBA, ANC)
vals = {f: sorted({F[x][f] for F in (FA, FB) for x in F}) for f in FE}
Tb, nb_ = tables(FB, gold, FE); Ta, na = tables(FA, ANC, FE); P = probs(Tb, nb_, Ta, na, 10, vals, FE)
nn = collections.Counter(ANC.values()); prior = {k: (nn[k] + 1) / (len(ANC) + 5) for k in KINDS}
PW = {w: temper(post(FA[w], P, prior, FE)) for w in FA}
for w, k in ANC.items(): PW[w] = {kk: float(kk == k) for kk in KINDS}
docs_site = collections.defaultdict(list)
for d in la_docs:
    ws = [t.text for t in d.tokens if t.kind.value == "word" and t.text in PW]
    if ws: docs_site[d.meta.site].append(ws)
rng = random.Random(2); res_la = {}
def comp(D):
    c = collections.Counter(); n = 0
    for ws in D:
        for w in ws:
            n += 1
            for k in KINDS: c[k] += PW[w][k]
    return {k: c[k] / n for k in KINDS}, n
for s, D in sorted(docs_site.items(), key=lambda x: -len(x[1])):
    if len(D) < 8: continue
    m, n = comp(D); bs = [comp([D[rng.randrange(len(D))] for _ in D])[0] for _ in range(1000)]
    res_la[s] = dict(documents=len(D), tokens=n, site_type=SITES.get(s, {}).get("site_type"), composition={k: round(m[k], 3) for k in KINDS},
                     ci90={k: [round(sorted(b[k] for b in bs)[50], 3), round(sorted(b[k] for b in bs)[949], 3)] for k in KINDS})
    print(s, len(D), {k: round(m[k], 2) for k in KINDS})
json.dump(dict(linear_b_leave_one_archive_out=res_lb, linear_a=res_la, temperature=T_), open(ROOT + "/data/archive_composition.json", "w"), indent=1)
