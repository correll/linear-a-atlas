"""Plan P8 Q3 (structure without reading; Proskouriakoff): the SA-RA₂ bundles list goods in two fixed orders
(GRA OLE NI VIN; CYP NI VIN OLE; finding 'sarabundles' / robust/rb_sara.py). Do Mycenaean documents list the same goods
in the same order? Linear B Knossos + Pylos: on every document with 2+ of grain (GRA, HORD), oil (OLE), olives
(OLIV), figs (NI), wine (VIN), cyperus (CYP), the order of first appearance; pairwise precedence counts. Linear A: the
pairwise orders inside SA-RA₂ bundles (one list per tablet, faces merged). Test: share of Linear A ordered pairs that
follow the Linear B majority order, against the same Linear A pairs in random order (NPERM). Also reported for all
Linear A documents with 2+ of these goods, not only SA-RA₂ bundles. Writes data/bundle_order_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, itertools
import aegean
NPERM = int(_os.environ.get("NPERM", 10000)); rng = random.Random(43)
def fam(t):
    t = t.upper()
    return "GRA" if t.startswith(("GRA", "HORD")) else "OLE" if t.startswith("OLE") else "OLIV" if t.startswith("OLIV") else "NI" if t.split("+")[0] == "NI" else "VIN" if t.startswith("VIN") else "CYP" if t.startswith("CYP") else None
def order(tokens):
    L = []
    for t in tokens:
        if t.kind.value == "logogram":
            f = fam(t.text)
            if f and f not in L: L.append(f)
    return L
prec = collections.Counter(); docs = 0
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    L = order(d.tokens)
    if len(L) >= 2:
        docs += 1
        for a, b in itertools.combinations(L, 2): prec[(a, b)] += 1
def majority(a, b): return prec[(a, b)] > prec[(b, a)]
base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
sara, alla = {}, {}
for d in aegean.load("lineara"):
    T = [t for t in d.tokens if t.kind.value != "separator"]
    for i, t in enumerate(T):
        if t.kind.value == "word" and t.text == "SA-RA₂":
            L = []
            for u in T[i + 1:]:
                if u.kind.value == "word": break
                if u.kind.value == "logogram" and fam(u.text) and fam(u.text) not in L: L.append(fam(u.text))
            if len(L) >= 2 and len(L) > len(sara.get(base(d.id), [])): sara[base(d.id)] = L
    L = order(d.tokens)
    if len(L) >= 2 and len(L) > len(alla.get(base(d.id), [])): alla[base(d.id)] = L
def test(lists):
    pairs = [(a, b) for L in lists.values() for a, b in itertools.combinations(L, 2) if prec[(a, b)] + prec[(b, a)] > 0 and prec[(a, b)] != prec[(b, a)]]
    obs = sum(majority(a, b) for a, b in pairs); ge = 0
    for _ in range(NPERM):
        s = 0
        for L in lists.values():
            M = L[:]; rng.shuffle(M)
            s += sum(majority(a, b) for a, b in itertools.combinations(M, 2) if prec[(a, b)] + prec[(b, a)] > 0 and prec[(a, b)] != prec[(b, a)])
        ge += s >= obs
    return dict(tablets=len(lists), pairs=len(pairs), follow_linear_b=obs, share=round(obs / max(1, len(pairs)), 3), p=round((ge + 1) / (NPERM + 1), 4))
res = dict(linear_b_documents=docs, linear_b_precedence={f"{a} before {b}": n for (a, b), n in sorted(prec.items(), key=lambda x: -x[1])},
           sara_bundles=test(sara), all_linear_a_documents=test(alla), sara_lists=sara)
print(json.dumps({k: v for k, v in res.items() if k != "sara_lists"}, indent=0))
json.dump(res, open(ROOT + "/data/bundle_order_lb.json", "w"), indent=1, ensure_ascii=False)
