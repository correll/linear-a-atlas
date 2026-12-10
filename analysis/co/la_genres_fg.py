"""Plan P15 G31: document genres for Linear A from the factor graph that passed on Linear B (G1: signature calibrated on
Linear B, shared-word tie 2, room tie 0.5 at Haghia Triada). Per document: signature genre, model genre, shared-word
degree, and whether the model's genre rests on the regime where Linear B showed a gain (degree 21+: Pylos +19.6 points;
below degree 6: no gain, the signature genre stands). Writes data/la_genres_fg.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, math, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
GLA = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; GEN = sorted(next(iter(GLA.values()))["p"])
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
place = lambda f: None if not f else "Villa magazines" if f.startswith("Villa") else "Casa" if f.startswith("Casa") else f
A = []
OFFER = bool(_os.environ.get("OFFER"))   # P26 V9: non-administrative objects get a hard 'offerings' unary; offering objects outside GLA are added
ADMOBJ = ("Tablet", "Nodule", "Roundel", "Sealing", "Lames", "3-sided bar", "4-sided bar", "Label")
def _offer_unary(): return {g: (0.0 if g == "offerings" else -20.0) for g in GEN}
for d in load_lineara():
    _nonadm = not str(O.get(d.id, {}).get("object", "")).startswith(ADMOBJ)
    if OFFER and _nonadm:
        W = {t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]]", t.text)}
        A.append(dict(id=d.id, site=(GLA.get(d.id) or {}).get("site") or re.match(r"[A-Z]+", d.id).group(0), sig="offerings", unary=_offer_unary(), room=None, words=W, offer=True)); continue
    if d.id not in GLA: continue
    W = {t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]]", t.text)}
    A.append(dict(id=d.id, site=GLA[d.id]["site"], sig=GLA[d.id]["guessed"], unary={g: math.log(max(GLA[d.id]["p"].get(g, 1e-6), 1e-6)) for g in GEN},
                  room=(("hand " + str(O.get(d.id, {}).get("scribe"))) if O.get(d.id, {}).get("scribe") else None) if _os.environ.get("TIEKEY") == "scribe" else place(O.get(d.id, {}).get("findspot")), words=W))  # K5: tie by hand
occ = collections.defaultdict(set)
for i, x in enumerate(A):
    for w in x["words"]: occ[w].add(i)
HUB = int(_os.environ.get("HUB", 0))  # G33: drop hub words (on more than HUB documents) from the tie
CONC = float(_os.environ.get("CONC", 0))  # G34: only words whose documents concentrate in one signature genre
conc = lambda v: max(collections.Counter(A[i]["sig"] for i in v).values()) / len(v)
shared = {w: v for w, v in occ.items() if len(v) >= 2 and (not HUB or len(v) <= HUB) and (not CONC or conc(v) >= CONC)}
inroom = collections.defaultdict(list)
for i, x in enumerate(A):
    if x["room"]: inroom[x["room"]].append(i)
g = [max(GEN, key=lambda k: x["unary"][k]) for x in A]; g_sig = list(g)
maj = lambda idx: collections.Counter(g[i] for i in idx).most_common(1)[0][0]
for _ in range(8):
    h = {w: maj(v) for w, v in shared.items()}; rr = {f: maj(v) for f, v in inroom.items()}
    for i, x in enumerate(A):
        sc = {k: x["unary"][k] + 2.0 * sum(h[w] == k for w in x["words"] if w in h) + (0.5 * (rr.get(x["room"]) == k) if x["room"] else 0) for k in GEN}
        g[i] = max(sc, key=sc.get)
deg = [len(set().union(*[occ[w] for w in x["words"]]) - {i}) if x["words"] else 0 for i, x in enumerate(A)]
rows = {x["id"]: dict(offering_object=bool(x.get("offer")), site=x["site"], room=x["room"], signature_genre=g_sig[i], model_genre=g[i], changed=g[i] != g_sig[i], shared_word_degree=deg[i],
                      regime="gain shown on Linear B (degree 21+)" if deg[i] >= 21 else "small gain (6-20)" if deg[i] >= 6 else "signature only (no gain on Linear B)") for i, x in enumerate(A)}
hi = [r for r in rows.values() if r["shared_word_degree"] >= 21]
if OFFER:   # V9 count: administrative documents whose model genre differs from the run without offering objects
    _base = json.load(open(ROOT + "/data/la_genres_fg.json"))["documents_detail"]
    V9 = [k for k, r in rows.items() if not r["offering_object"] and k in _base and r["model_genre"] != _base[k]["model_genre"]]
out = dict(conc=CONC, hub=HUB, tie_words=len(shared), documents=len(rows), changed=sum(r["changed"] for r in rows.values()), degree_21_plus=len(hi), changed_in_21_plus=sum(r["changed"] for r in hi),
           model_genres_21_plus=dict(collections.Counter(r["model_genre"] for r in hi).most_common()),
           v9_admin_changed_vs_base=(V9 if OFFER else None), v9_offering_objects=(sum(r["offering_object"] for r in rows.values()) if OFFER else None),
           changes=[dict(id=k, **{kk: v[kk] for kk in ("site", "signature_genre", "model_genre", "shared_word_degree")}) for k, v in rows.items() if v["changed"]], documents_detail=rows)
print(json.dumps({k: v for k, v in out.items() if k != "documents_detail"}, indent=1)[:2500])
json.dump(out, open(ROOT + "/data/" + _os.environ.get("OUTF", "la_genres_fg") + ".json", "w"), indent=1, ensure_ascii=False)
