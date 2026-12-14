"""Plan P2/P3: does the goods sign a word is recorded with tell what the word means? The language prior needs Linear A
terms with a semantic field; a word that stands almost only with one goods sign (wine, oil, cloth ...) might name or
describe that good. Calibrated on Linear B first (Knossos + Pylos, key = concept_prior.FIELD plus names from lb_gold):
a word is 'tied' to a sign class when at least 60% of its documents (3+) carry it and that is 3x the class's share of
all documents. Question: are tied words goods words (commodity, equipment, quality) more often than words in general?
Null: the goods signs of the documents shuffled among documents (10,000). Also at Linear A's size (1,500 documents
drawn 200 times). Then the same rule on Linear A, with the evidence store's kinds, to see what the tied words are.
Writes data/goods_fields.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, sys, collections, random
import aegean
sys.path.insert(0, ROOT + "/analysis/co"); sys.path.insert(0, ROOT + "/analysis")
GOODS = {"commodity, material", "equipment, vessel, furniture", "quality, size, age (adjective)"}
def cls(x):
    m = re.match(r"\*?[A-Z]+|\*\d+", x); return m.group(0) if m else None
def load(corpus, keep):
    D = []   # per document: (set of sign classes, set of words)
    for d in aegean.load(corpus):
        if not keep(d): continue
        L = {cls(t.text) for t in d.tokens if t.kind.value == "logogram"} - {None}
        W = {t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text)}
        if W: D.append((L, W))
    return D
def tied(D, signs=None, share=.6, lift=3, mind=3):
    signs = signs or [d[0] for d in D]; n = len(D); base = collections.Counter(c for L in signs for c in L)
    docs = collections.defaultdict(list)
    for i, (_, W) in enumerate(D):
        for w in W: docs[w].append(i)
    out = {}
    for w, I in docs.items():
        if len(I) < mind: continue
        c = collections.Counter(x for i in I for x in signs[i])
        if not c: continue
        k, m = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0]   # audit 14 Dec: ties broken by name, not by hash order
        if m / len(I) >= share and (m / len(I)) / (base[k] / n) >= lift: out[w] = (k, round(m / len(I), 2), len(I))
    return out
if __name__ == "__main__":
    from concept_prior import F
    LB = load("damos", lambda d: d.id[:2] in ("KN", "PY")); freq = collections.Counter(w for _, W in LB for w in W)
    keyed = {w for w in F if freq[w] >= 3}; base = sum(F[w] in GOODS for w in keyed) / len(keyed)
    def prec(T):
        K = [w for w in T if w in F]; return (sum(F[w] in GOODS for w in K), len(K))
    T = tied(LB); g, n = prec(T); rng = random.Random(1); signs = [d[0] for d in LB]; ge = 0; mu = 0; P = 10000
    byf = collections.Counter(F[w] for w in T if w in F)
    for _ in range(P):
        rng.shuffle(signs); a, b = prec(tied(LB, signs)); ge += a >= g; mu += a
    sm = []
    for _ in range(200):
        S = rng.sample(LB, 1500); a, b = prec(tied(S)); sm.append((a, b))
    LA = load("lineara", lambda d: True); TA = tied(LA); led = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
    la = [dict(word=w, sign=k, share=s, documents=n, kind=led.get(w, {}).get("kind"), posterior=led.get(w, {}).get("posterior")) for w, (k, s, n) in sorted(TA.items(), key=lambda x: -x[1][2])]
    # looser rule for Linear A's small numbers: 2+ documents
    TA2 = tied(LA, mind=2); kinds = collections.Counter((led.get(w, {}).get("kind") if led.get(w, {}).get("posterior", 0) >= .8 else "open") for w in TA2)
    out = dict(linear_b=dict(documents=len(LB), keyed_words_3plus=len(keyed), base_rate_goods_word=round(base, 3), tied_words=len(T), tied_in_key=n, tied_goods_words=g,
                             precision=round(g / n, 3) if n else None, fields_of_tied=dict(byf), null_mean_goods=round(mu / P, 2), p=(ge + 1) / (P + 1), permutations=P,
                             at_linear_a_size=dict(mean_tied_in_key=round(sum(b for a, b in sm) / 200, 1), mean_goods=round(sum(a for a, b in sm) / 200, 1)),
                             examples=[dict(word=w, sign=T[w][0], field=F[w]) for w in sorted(T, key=lambda w: (-T[w][2], w)) if w in F][:25]),
               linear_a=dict(documents=len(LA), tied_words_3plus=la, tied_words_2plus=len(TA2), kinds_2plus=dict(kinds)))
    json.dump(out, open(ROOT + "/data/goods_fields.json", "w"), indent=1, ensure_ascii=False)
    x = out["linear_b"]; print({k: v for k, v in x.items() if k != "examples"}); print([(e["word"], e["sign"], e["field"][:12]) for e in x["examples"]])
    print(len(la), la[:30]); print(out["linear_a"]["kinds_2plus"])
