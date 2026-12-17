"""Plan P15 G3/G9: the joint document-genre / word-class factor graph run on Linear A, with every table learned on
Linear B (co/factor_graph_words_lb.py: slot evidence, P(genre | class), class prior) and its probabilities calibrated
there. Linear A documents: signature-genre probabilities calibrated on Linear B (co/story_genres_la.py), shared-word ties
(2) and room ties (0.5, Haghia Triada findspots), plus the class -> genre factor (0.5), two rounds of genre <-> class
updates. Calibration: a temperature T fitted on held-out Linear B gold types (5 folds, inferred genres) so that the
stated class probabilities match the hit rate; applied unchanged to Linear A.
Output per Linear A word type: class probabilities, documents, sites, the slot-only class and whether the document
genres changed it. Writes data/factor_graph_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, math, collections, sys, io, contextlib
_os.environ.setdefault("OUTF", "_scratch/fgw_from_la")
sys.path.insert(0, ROOT + "/analysis/co")
with contextlib.redirect_stdout(io.StringIO()): import factor_graph_words_lb as FW   # runs the Linear B model once (tables, folds, predictions)
from corpus_corrections import load_lineara
GOLD, CLS, GEN = FW.GOLD, FW.CLS, FW.GEN
# --- temperature from Linear B held-out predictions (inferred genres G0)
recs = []
for test in FW.folds:
    train = [w for w in FW.gold_types if w not in set(test)]
    LS, LG, LP, PGC = FW.tables(train, FW.G0 if _os.environ.get("LGFROM") == "inferred" else FW.truth_g)
    occs = collections.defaultdict(list)
    for i, x in enumerate(FW.D):
        for w, fs in x["occ"]:
            if w in test: occs[w].append((i, fs))
    for w in test:
        sc = {c: LP[c] + sum(LS[0][c].get(f, 0) for i, fs in occs[w] for f in fs) + sum(LG[c][FW.G0[i]] for i, fs in occs[w]) for c in CLS}
        recs.append((sc, GOLD[w]))
def nll(T):
    s = 0
    for sc, y in recs:
        z = max(sc.values()); e = {c: math.exp((v - z) / T) for c, v in sc.items()}; s -= math.log(e[y] / sum(e.values()) + 1e-12)
    return s
T = min([0.5, 1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128], key=nll)
def probs(sc):
    z = max(sc.values()); e = {c: math.exp((v - z) / T) for c, v in sc.items()}; s = sum(e.values()); return {c: e[c] / s for c in CLS}
rel = collections.defaultdict(lambda: [0, 0])
for sc, y in recs:
    p = probs(sc); c = max(p, key=p.get); b = min(int(p[c] * 10), 9); rel[b][0] += 1; rel[b][1] += c == y
reliability = {f"{b/10:.1f}-{(b+1)/10:.1f}": dict(n=n, hit=round(h / n, 3)) for b, (n, h) in sorted(rel.items())}
# --- tables on all Linear B gold types
LS, LG, LP, PGC = FW.tables(FW.gold_types, FW.G0 if _os.environ.get("LGFROM") == "inferred" else FW.truth_g)
# --- Linear A documents
GLA = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
def place(f):
    if not f: return None
    return "Villa magazines" if f.startswith("Villa") else "Casa" if f.startswith("Casa") else f
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
A = []
for d in load_lineara():
    if d.id not in GLA: continue
    Tk = [x for x in d.tokens if x.kind.value != "separator"]; occ = []; firstw = True
    for i, x in enumerate(Tk):
        if x.kind.value != "word" or not clean(x.text): continue
        nx = FW.kind(Tk[i + 1]) if i + 1 < len(Tk) else "end"; pv = FW.kind(Tk[i - 1]) if i else "start"
        occ.append((x.text, ("n:" + nx, "p:" + pv, "f:" + str(firstw), "l:" + str(min(len(x.text.split("-")), 4))))); firstw = False
    if occ: A.append(dict(id=d.id, site=GLA[d.id]["site"], unary={g: math.log(max(GLA[d.id]["p"].get(g, 1e-6), 1e-6)) for g in GEN},
                          room=place(O.get(d.id, {}).get("findspot")), occ=occ, words={w for w, _ in occ}))
occs = collections.defaultdict(list)
for i, x in enumerate(A):
    for w, fs in x["occ"]: occs[w].append((i, fs))
shared = {w: sorted({i for i, _ in v}) for w, v in occs.items() if len({i for i, _ in v}) >= 2}
inroom = collections.defaultdict(list)
for i, x in enumerate(A):
    if x["room"]: inroom[x["room"]].append(i)
def class_scores(w, g, lam=1.0):
    return {c: LP[c] + sum(sum(LS[0][c].get(f, 0) for f in fs) + lam * LG[c][g[i]] for i, fs in occs[w]) for c in CLS}
def genres(wclass):
    g = [max(GEN, key=lambda k: x["unary"][k]) for x in A]
    maj = lambda idx: collections.Counter(g[i] for i in idx).most_common(1)[0][0]
    for _ in range(8):
        h = {w: maj(v) for w, v in shared.items()}; rr = {f: maj(v) for f, v in inroom.items()}
        if _os.environ.get("NOTIES"): h, rr = {}, {}   # Z380: kinds from the commodity signs alone
        for i, x in enumerate(A):
            sc = {k: x["unary"][k] + 2.0 * sum(h[w] == k for w in x["words"] if w in h) + (0.5 * (rr.get(x["room"]) == k) if x["room"] else 0)
                  + (0.5 * sum(PGC[wclass[w]][k] for w in x["words"] if w in wclass) if wclass else 0) for k in GEN}
            g[i] = max(sc, key=sc.get)
    return g
g = genres(None); wc = {w: max(class_scores(w, g), key=class_scores(w, g).get) for w in occs}
for _ in range(int(_os.environ.get("ROUNDS", 2))):
    g = genres(wc); wc = {w: max((s := class_scores(w, g)), key=s.get) for w in occs}
slot_only = {w: max((s := class_scores(w, g, lam=0)), key=s.get) for w in occs}
rows = {}
for w in occs:
    p = probs(class_scores(w, g)); top = max(p, key=p.get); docs = {i for i, _ in occs[w]}
    rows[w] = dict(cls=top, p=round(p[top], 3), probs={c: round(v, 3) for c, v in sorted(p.items(), key=lambda kv: -kv[1])[:3]}, documents=len(docs),
                   sites=sorted({A[i]["site"] for i in docs}), slot_only=slot_only[w], moved_by_genre=slot_only[w] != top)
hi = {w: r for w, r in rows.items() if r["p"] >= 0.8}
bydocs = collections.Counter("1" if r["documents"] == 1 else "2" if r["documents"] == 2 else "3+" for r in hi.values())
alld = collections.Counter("1" if r["documents"] == 1 else "2" if r["documents"] == 2 else "3+" for r in rows.values())
out = dict(goldset=_os.environ.get("GOLDSET", "hand"), lg_from=_os.environ.get("LGFROM", "true"), rounds=int(_os.environ.get("ROUNDS", 2)), temperature=T, reliability_linear_b=reliability, documents=len(A), word_types=len(rows),
           genre_counts=dict(collections.Counter(g).most_common()), classes_all=dict(collections.Counter(r["cls"] for r in rows.values()).most_common()),
           at_0_8=dict(n=len(hi), by_class=dict(collections.Counter(r["cls"] for r in hi.values()).most_common()), by_documents=dict(bydocs), all_by_documents=dict(alld),
                       moved_by_genre=sum(r["moved_by_genre"] for r in hi.values())),
           words=dict(sorted(rows.items(), key=lambda kv: (-kv[1]["p"], -kv[1]["documents"]))))
print(json.dumps({k: v for k, v in out.items() if k != "words"}, indent=1))
json.dump(out, open(ROOT + "/data/factor_graph_la.json", "w"), indent=1, ensure_ascii=False)
