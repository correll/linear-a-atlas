"""Plan P15 G14/G15: the word-class layer learned INSIDE Linear A from its own anchors (the G12 gate: with anchors of
this shape - 30 persons, 3 places, 3 transaction words - the layer reaches balanced accuracy 0.59 at Pylos and 0.74 at
Knossos, chance 0.33; data/fg_anchor_lb_lashape.json). Anchors: name-crib words (data/name_cribs.json; class of the
Linear B partner, unlabelled partners = personal names, majority vote per word), accepted place names
(data/anchors_map.json), and KU-RO, PO-TO-KU-RO, KI-RO (transaction). Documents: Linear A administrative documents with
their calibrated signature-genre probabilities (co/story_genres_la.py), shared-word ties (2) and Haghia Triada room
ties (0.5), inferred once. Slot tables and P(genre | class) learned from the anchors; every other word type classed
(anchors only, no EM, as the gate chose). Probabilities are the model's own (uncalibrated). Checks: G15 leave-one-anchor-
out hit rate per class; crosssite: among predicted words on 2+ documents, share found at 2+ sites by predicted class
(places should exceed persons; the model never sees sites). Writes data/fg_anchor_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, math, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
C3 = ["person", "place", "transaction"]
GLA = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; GEN = sorted(next(iter(GLA.values()))["p"])
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
def place_of(f):
    if not f: return None
    return "Villa magazines" if f.startswith("Villa") else "Casa" if f.startswith("Casa") else f
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def kind(t): return "num" if t.kind.value == "numeral" else "logo" if t.kind.value == "logogram" else "word" if t.kind.value == "word" else "other"
A = []
for d in load_lineara():
    if d.id not in GLA: continue
    T = [x for x in d.tokens if x.kind.value != "separator"]; occ = []; firstw = True
    _ne = sum(1 for _i, _x in enumerate(T) if _x.kind.value == "word" and any(_u.kind.value == "numeral" for _u in T[_i + 1:_i + 3]))
    _lst = ("e:" + ("1" if _ne <= 1 else "2-3" if _ne <= 3 else "4-6" if _ne <= 6 else "7+"),) if _os.environ.get("LISTF") else ()  # G26: entries on the document
    for i, x in enumerate(T):
        if x.kind.value != "word" or not clean(x.text): continue
        nx = kind(T[i + 1]) if i + 1 < len(T) else "end"; pv = kind(T[i - 1]) if i else "start"
        occ.append((x.text, ("n:" + nx, "p:" + pv, "f:" + str(firstw)) + ((("l:" + str(min(len(x.text.split("-")), 4))),) if not _os.environ.get("NOLEN") else ()) + _lst)); firstw = False
    if occ: A.append(dict(id=d.id, site=GLA[d.id]["site"], unary={g: math.log(max(GLA[d.id]["p"].get(g, 1e-6), 1e-6)) for g in GEN},
                          room=place_of(O.get(d.id, {}).get("findspot")), occ=occ, words={w for w, _ in occ}))
occs = collections.defaultdict(list)
for i, x in enumerate(A):
    for w, fs in x["occ"]: occs[w].append((i, fs))
# genres (G1-style, no class factor)
shared = {w: sorted({i for i, _ in v}) for w, v in occs.items() if len({i for i, _ in v}) >= 2}
inroom = collections.defaultdict(list)
for i, x in enumerate(A):
    if x["room"]: inroom[x["room"]].append(i)
g = [max(GEN, key=lambda k: x["unary"][k]) for x in A]
maj = lambda idx: collections.Counter(g[i] for i in idx).most_common(1)[0][0]
for _ in range(8):
    h = {w: maj(v) for w, v in shared.items()}; rr = {f: maj(v) for f, v in inroom.items()}
    for i, x in enumerate(A):
        sc = {k: x["unary"][k] + 2.0 * sum(h[w] == k for w in x["words"] if w in h) + (0.5 * (rr.get(x["room"]) == k) if x["room"] else 0) for k in GEN}
        g[i] = max(sc, key=sc.get)
if _os.environ.get("GENRE_SHUFFLE"):   # G21: documents get the genres of other documents (counts kept)
    import random as _rr; _rr.Random(int(_os.environ["GENRE_SHUFFLE"])).shuffle(g)
if _os.environ.get("NO_GENRE"):        # G21: genre factor removed from the class layer
    g = ["other"] * len(g)
# anchors
votes = collections.defaultdict(collections.Counter)
for k, v in json.load(open(ROOT + "/data/name_cribs.json")).items():
    if isinstance(v, dict):
        for p in v.get("pairs", []): votes[p[0]][p[2] or "person"] += 1
for l in json.load(open(ROOT + "/data/anchors_map.json"))["links"]:
    if l["status"] in (("accepted", "candidate") if _os.environ.get("CANDPLACES") else ("accepted",)): votes[l["word"]]["place"] += 5   # P23 R7: CANDPLACES adds candidate places
for w in ("KU-RO", "PO-TO-KU-RO", "KI-RO"): votes[w]["transaction"] += 5
ANC = {w: c.most_common(1)[0][0] for w, c in votes.items() if w in occs and c.most_common(1)[0][0] in C3}
if _os.environ.get("ANCHOR_DROP"):                                                       # G19: one anchor left out; P24 S12: comma-separated list
    for _w in _os.environ["ANCHOR_DROP"].split(","): ANC.pop(_w, None)
if _os.environ.get("RELABEL"):                                                          # G19: 10% of anchors given a wrong class
    import random as _q; _rq = _q.Random(int(_os.environ["RELABEL"])); _ks = sorted(ANC)
    for _w in _rq.sample(_ks, max(1, len(_ks) // 10)): ANC[_w] = _rq.choice([c for c in C3 if c != ANC[_w]])
def tables(anc):
    slot = collections.defaultdict(collections.Counter); gen = collections.defaultdict(collections.Counter); pri = collections.Counter()
    for w, c in anc.items():
        pri[c] += 1
        for i, fs in occs[w]:
            gen[c][g[i]] += 1
            for f in fs: slot[c][f] += 1
    V = {f for c in slot for f in slot[c]}
    LS = {c: {f: math.log((slot[c][f] + 1) / (sum(slot[c].values()) + len(V))) for f in V} for c in C3}
    LG = {c: {k: math.log((gen[c][k] + 1) / (sum(gen[c].values()) + len(GEN))) for k in GEN} for c in C3}
    LP = {c: math.log((pri[c] + 1) / (sum(pri.values()) + len(C3))) for c in C3}
    return LS, LG, LP
def post(w, LS, LG, LP):
    k = (float(_os.environ['MEANEV']) / len(occs[w])) if _os.environ.get('MEANEV') else 1.0   # G28: mean evidence per use
    sc = {c: LP[c] + k * sum(sum(LS[c].get(f, 0) for f in fs) + LG[c][g[i]] for i, fs in occs[w]) for c in C3}
    z = max(sc.values()); e = {c: math.exp(v - z) for c, v in sc.items()}; s = sum(e.values()); return {c: v / s for c, v in e.items()}
# G15 leave-one-anchor-out
loo = collections.defaultdict(lambda: [0, 0])
for w, c in ({} if _os.environ.get("FAST") else ANC).items():
    rest = {k: v for k, v in ANC.items() if k != w}; p = post(w, *tables(rest)); loo[c][0] += 1; loo[c][1] += max(p, key=p.get) == c
TAB = tables(ANC); rows = {}
for w in occs:
    if w in ANC: continue
    p = post(w, *TAB); c = max(p, key=p.get); docs = {i for i, _ in occs[w]}
    rows[w] = dict(cls=c, p=round(p[c], 3), p_person=round(p.get("person", 0), 4), documents=len(docs), sites=sorted({A[i]["site"] for i in docs}))
if _os.environ.get("TOPNP"):   # P24 S20: power matching - the TOPNP words least likely person are non-person ('transaction'), the rest person
    _k = int(_os.environ["TOPNP"]); _ord = sorted(rows, key=lambda w: rows[w]["p_person"])
    for _i, _w in enumerate(_ord): rows[_w]["cls"] = "transaction" if _i < _k else "person"
multi = [r for r in rows.values() if r["documents"] >= 2]
xs = {c: dict(words=n, share_2plus_sites=round(sum(len(r["sites"]) >= 2 for r in multi if r["cls"] == c) / n, 3)) for c in C3 if (n := sum(r["cls"] == c for r in multi))}
# crosssite test, stratified by number of documents (1-word strata 2, 3, 4, 5+), 10,000 label shuffles within strata
import random as _r
M = [(r["cls"], (min(r["documents"], 5), min(len(w.split("-")), 4)) if _os.environ.get("STRATLEN") else min(r["documents"], 5), len(r["sites"]) >= 2) for w, r in rows.items() if r["documents"] >= 2 and r["cls"] in (("person", "transaction", "place") if _os.environ.get("POOLNP") else ("person", "transaction"))]
if _os.environ.get("POOLNP"): M = [("transaction" if c == "place" else c, n, x) for c, n, x in M]   # P24 S16: places pooled with transaction words as non-person
def _diff(lab):
    a = [x for (_, _, x), c in zip(M, lab) if c == "transaction"]; b = [x for (_, _, x), c in zip(M, lab) if c == "person"]
    return sum(a) / len(a) - sum(b) / len(b)
_obs = _diff([c for c, _, _ in M]); _st = collections.defaultdict(list)
for i, (c, n, x) in enumerate(M): _st[n].append(i)
_rng = _r.Random(3); _ge = 0
for _ in range(0 if _os.environ.get("FAST") else 10000):
    lab = [c for c, _, _ in M]
    for idx in _st.values():
        L = [lab[i] for i in idx]; _rng.shuffle(L)
        for i, l in zip(idx, L): lab[i] = l
    _ge += _diff(lab) >= _obs - 1e-12
xs["stratified_test"] = dict(difference=round(_obs, 3), p=round((_ge + 1) / 10001, 4), note="non-name minus name share at 2+ sites, within document-count strata")
out = dict(anchors=dict(collections.Counter(ANC.values())), anchor_words=ANC, genre_counts=dict(collections.Counter(g).most_common()),
           loo={c: dict(n=n, hit=round(h / n, 3)) for c, (n, h) in loo.items()}, loo_balanced=round(sum(h / n for n, h in loo.values()) / len(loo), 3) if loo else None,
           classes=dict(collections.Counter(r["cls"] for r in rows.values()).most_common()), crosssite_check=xs,
           words=dict(sorted(rows.items(), key=lambda kv: (-kv[1]["documents"], -kv[1]["p"]))))
print(json.dumps({k: v for k, v in out.items() if k not in ("words", "anchor_words")}, indent=1))
json.dump(out, open(ROOT + "/data/" + _os.environ.get("OUTF", "fg_anchor_la") + ".json", "w"), indent=1, ensure_ascii=False)
