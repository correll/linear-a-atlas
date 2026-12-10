"""P30 Z18 (pre-registered 10 Dec 2026 13:36Z; from the literature: Schoep 2002, The Administration of Neopalatial
Crete, classifies Haghia Triada tablets into formal types by layout; her type per tablet is carried in our edition
notes, data/annotations.json, 'Schoep 2002 type ...'; credited, not adopted as a finding).
Question: are recurring words bound to tablet types? For each recurring word on 2+ typed tablets, concentration =
share of its typed tablets in its commonest type. Statistic: mean concentration over words; null: Schoep types
shuffled among typed tablets (10,000), keeping each tablet's words. Then the targets: type-bound unknown words
(all typed uses in one type) listed with the type and the known words of that type. Linear B analogue (evidence):
Knossos series prefixes (Da, Ak, ...) in place of types, same statistic. Writes data/z18_schoep_types.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, random
import numpy as np, aegean
A = json.load(open(ROOT + "/data/annotations.json"))
TY = {}
for d, x in A.items():
    m = re.search(r"Schoep 2002 type ([IV]+[ab]?)", json.dumps(x, ensure_ascii=False))
    if m: TY[d] = m.group(1)
clean = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
def words_by_doc(corpus, keep):
    W = {}
    for d in aegean.load(corpus):
        if keep(d): W[d.id] = {t.text for t in d.tokens if t.kind.value == "word" and clean(t.text)}
    return W
def test(W, TYP, rng, rec_docs):
    docs = sorted(TYP); types = [TYP[d] for d in docs]
    words = sorted({w for d in docs for w in W.get(d, ()) if len(rec_docs[w]) >= 2})
    inc = {w: [i for i, d in enumerate(docs) if w in W.get(d, ())] for w in words}; inc = {w: I for w, I in inc.items() if len(I) >= 2}
    def stat(ty):
        return np.mean([collections.Counter(ty[i] for i in I).most_common(1)[0][1] / len(I) for I in inc.values()])
    obs = stat(types); null = []
    for _ in range(10000):
        t = types[:]; rng.shuffle(t); null.append(stat(t))
    return dict(typed_docs=len(docs), words=len(inc), mean_concentration=round(float(obs), 3), null_mean=round(float(np.mean(null)), 3),
                null_95=round(float(np.percentile(null, 95)), 3), p=round((1 + sum(x >= obs for x in null)) / 10001, 4)), inc, docs, types
rng = random.Random(18); out = {}
WA = words_by_doc("lineara", lambda d: True); recA = collections.defaultdict(set)
for d, ws in WA.items():
    for w in ws: recA[w].add(d)
res, inc, docs, types = test(WA, TY, rng, recA); out["Linear A (Schoep types)"] = res; print("LA", res, flush=True)
TG = set(json.load(open(ROOT + "/data/recurring_unknown_targets.json")))
LEX = {e["word"]: e for e in json.load(open(ROOT + "/data/lexicon.json"))}
bound = {}
for w, I in inc.items():
    c = collections.Counter(types[i] for i in I)
    if len(c) == 1: bound[w] = dict(type=next(iter(c)), typed_docs=len(I), target=w in TG, kind=LEX.get(w, {}).get("kind"), colour=LEX.get(w, {}).get("colour"))
out["type-bound words"] = bound
byt = collections.defaultdict(lambda: dict(targets=[], known=[]))
for w, b in bound.items(): byt[b["type"]]["targets" if b["target"] else "known"].append(w)
out["type-bound by type"] = byt
WB = words_by_doc("damos", lambda d: d.meta.site == "Knossos"); recB = collections.defaultdict(set)
for d, ws in WB.items():
    for w in ws: recB[w].add(d)
SER = {}
for d in WB:
    m = re.match(r"KN\s+([A-Z][a-z]?)", d)
    if m: SER[d] = m.group(1)
res, *_ = test(WB, SER, rng, recB); out["Linear B Knossos (series)"] = res; print("LB", res, flush=True)
json.dump(out, open(ROOT + "/data/z18_schoep_types.json", "w"), indent=1, ensure_ascii=False)
print("bound", len(bound), "targets bound", sum(b["target"] for b in bound.values())); print({t: v for t, v in byt.items()})
