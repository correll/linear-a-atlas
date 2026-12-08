"""Blind test of shared goods vocabulary (owner's H-a: Linear A and B unrelated beyond sign shapes).
Linear B words whose documents mostly carry one kind of goods sign (grain, oil, wine, figs, olives, cyperus, people)
make predictions for their Linear A look-alikes: the Linear A word should stand on documents with the same goods
sign. Look-alikes: the same signs (exact), or the same consonants with any vowels (skeleton). No meaning is
chosen by hand. Null: each Linear A look-alike replaced by a random Linear A word on the same number of
documents (10,000 draws). A control with the categories shuffled among the Linear B words checks that the
goods themselves matter, not just the look-alikes being list words. Writes data/loan_goods.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, collections, random, sys
import numpy as np, aegean
rng = random.Random(77); N = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
CAT = {"grain": {"GRA", "HORD", "FAR"}, "oil": {"OLE"}, "wine": {"VIN"}, "figs": {"NI"}, "olives": {"OLIV"},
       "cyperus": {"CYP"}, "people": {"VIR", "MUL"}}
def cats(d):
    L = {re.split(r"[+\s:;\[]", t.text)[0] for t in d.tokens if t.kind.value == "logogram"}
    return {c for c, s in CAT.items() if L & s}
def norm(w): return tuple(x.upper().replace("2", "₂").replace("3", "₃") for x in w.split("-"))
SY = re.compile(r"^([A-Z]*?)([AEIOU])([₂₃]?)$")
def skel(s):
    out = []
    for x in s:
        m = SY.match(x)
        if not m: return None
        out.append(m.group(1) + m.group(3))
    return tuple(out)
def docs_by_word(corpus, keep):
    D = collections.defaultdict(set); C = {}
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        C[d.id] = cats(d)
        for t in d.tokens:
            if t.kind.value == "word" and "-" in t.text and not any(ch in t.text for ch in "[]?"):
                D[norm(t.text)].add(d.id)
    return D, C
LB, LBC = docs_by_word("damos", lambda i: i[:2] in ("KN", "PY"))
LA, LAC = docs_by_word("lineara", lambda i: True)
# Linear B words with a dominant goods category (3+ documents, 60%+ of them)
pred = {}
for w, ds in LB.items():
    if len(ds) < 3: continue
    c = collections.Counter(x for i in ds for x in LBC[i]); top = c.most_common(1)
    if top and top[0][1] / len(ds) >= 0.6: pred[w] = top[0][0]
print(len(pred), "Linear B words with a dominant goods category", collections.Counter(pred.values()))
# Linear A look-alikes
la_sk = collections.defaultdict(list)
for w in LA:
    s = skel(w)
    if s: la_sk[s].append(w)
pairs = []
for w, c in pred.items():
    if w in LA: pairs.append((w, w, c, "exact"))
    s = skel(w)
    if s and len(s) >= 2:
        for v in la_sk.get(s, []):
            if v != w: pairs.append((w, v, c, "skeleton"))
print(len(pairs), "look-alike pairs", collections.Counter(p[3] for p in pairs))
def share(w, c): return sum(c in LAC[i] for i in LA[w]) / len(LA[w])
byn = collections.defaultdict(list)
for w, ds in LA.items(): byn[min(len(ds), 6)].append(w)
res = {}
for kind in ("exact", "skeleton", "all"):
    P = [p for p in pairs if kind == "all" or p[3] == kind]
    if not P: continue
    obs = float(np.mean([share(v, c) for _, v, c, _ in P])); null = np.empty(N); null2 = np.empty(N)
    pools = [byn[min(len(LA[v]), 6)] for _, v, _, _ in P]
    cs = [c for _, _, c, _ in P]
    for k in range(N):
        null[k] = np.mean([share(rng.choice(pl), c) for pl, c in zip(pools, cs)])
        c2 = cs[:]; rng.shuffle(c2); null2[k] = np.mean([share(v, c) for (_, v, _, _), c in zip(P, c2)])
    hits = [("-".join(a), "-".join(v), c, round(share(v, c), 2), len(LA[v])) for a, v, c, _ in P if share(v, c) > 0]
    res[kind] = dict(pairs=len(P), mean_share=round(obs, 3), random_word_mean=round(float(null.mean()), 3),
                     p_random_word=round(float(((null >= obs).sum() + 1) / (N + 1)), 5),
                     category_shuffled_mean=round(float(null2.mean()), 3), p_category_shuffled=round(float(((null2 >= obs).sum() + 1) / (N + 1)), 5),
                     hits=sorted(hits, key=lambda h: -h[3]))
    print(kind, {k: v for k, v in res[kind].items() if k != "hits"}); print("   ", res[kind]["hits"][:20])
# positive control inside Greek: Knossos goods words predict the goods of the same and of skeleton-matched words at Pylos
KN, KNC = docs_by_word("damos", lambda i: i[:2] == "KN"); PY, PYC = docs_by_word("damos", lambda i: i[:2] == "PY")
predk = {}
for w, ds in KN.items():
    if len(ds) < 3: continue
    c = collections.Counter(x for i in ds for x in KNC[i]); top = c.most_common(1)
    if top and top[0][1] / len(ds) >= 0.6: predk[w] = top[0][0]
py_sk = collections.defaultdict(list)
for w in PY:
    s = skel(w)
    if s: py_sk[s].append(w)
pyn = collections.defaultdict(list)
for w, ds in PY.items(): pyn[min(len(ds), 6)].append(w)
sharep = lambda w, c: sum(c in PYC[i] for i in PY[w]) / len(PY[w])
ctrl = {}
for kind in ("exact", "skeleton"):
    P = [(w, w, c) for w, c in predk.items() if w in PY] if kind == "exact" else \
        [(w, v, c) for w, c in predk.items() for v in py_sk.get(skel(w) or (), []) if v != w and skel(w) and len(skel(w)) >= 2]
    if not P: continue
    obs = float(np.mean([sharep(v, c) for _, v, c in P])); nl = np.empty(N)
    pools = [pyn[min(len(PY[v]), 6)] for _, v, _ in P]
    for k in range(N): nl[k] = np.mean([sharep(rng.choice(pl), c) for pl, (_, _, c) in zip(pools, P)])
    ctrl[kind] = dict(pairs=len(P), mean_share=round(obs, 3), random_word_mean=round(float(nl.mean()), 3), p=round(float(((nl >= obs).sum() + 1) / (N + 1)), 5))
    print("KN->PY", kind, ctrl[kind])
json.dump(dict(control_knossos_to_pylos=ctrl, linear_b_words=len(pred), categories=dict(collections.Counter(pred.values())), results=res),
          open(ROOT + "/data/loan_goods.json", "w"), indent=1, ensure_ascii=False)
