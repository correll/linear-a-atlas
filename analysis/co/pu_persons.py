"""Plan P24 S4/S5: ranking words by 'person-ness' from person anchors alone (positive-unlabelled), as Linear A must.
Features per occurrence: next token kind, previous token kind, first word of the document (no length). Score of a word
type = sum over its occurrences of log P(feature | anchors) - log P(feature | all words), add-one, divided by the
number of occurrences (mean evidence per use, so frequent words are not favoured). S4 Linear B: 27 random person
anchors per draw, AUC of held-out persons vs non-persons (wide key), 20 draws per site; passes if mean AUC >= 0.70 at
both. S5 Linear A (only if S4 passes): crib persons as anchors; ranks of the 5 known non-persons among words with 2+
uses; leave-one-crib-out rank above the median. S6: SIZE=1 adds the size of the number after the word (1 / 2-9 /
10+ / fraction / none), output data/pu_persons_size.json. S7: WHERE=1 adds first / last / between among the
document's words, output data/pu_persons_where.json. S8: CONTAM=0.3 replaces that share of the anchors with
random non-persons and reports Linear B mean ranks of transaction words and places (CONTAM=0 for the clean baseline). Writes data/pu_persons.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, math, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from corpus_corrections import load_lineara
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = GOLD if _os.environ.get("HANDONLY") else {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}   # P27 W2: HANDONLY=1 uses the hand key alone
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def kind(t): return "num" if t.kind.value == "numeral" else "logo" if t.kind.value == "logogram" else "word" if t.kind.value == "word" else "other"
def qsize(T, i):   # S6: size of the number after the word (directly or after one logogram)
    a = T[i + 1] if i + 1 < len(T) else None; b = T[i + 2] if i + 2 < len(T) else None
    v = a.text if a is not None and a.kind.value == "numeral" else b.text if (a is not None and a.kind.value == "logogram" and b is not None and b.kind.value == "numeral") else None
    if v is None: return "q:none"
    try: n = int(v)
    except ValueError: return "q:frac"
    return "q:1" if n == 1 else "q:2-9" if n < 10 else "q:10+"
SIZE = bool(_os.environ.get("SIZE")); WHERE = bool(_os.environ.get("WHERE"))   # S7: first / last / between among the document's words
def occs(docs):
    O = collections.defaultdict(list)
    for d in docs:
        T = [x for x in d.tokens if x.kind.value != "separator"]; first = True
        wi = [i for i, x in enumerate(T) if x.kind.value == "word"]
        for i, x in enumerate(T):
            if x.kind.value != "word": continue
            if clean(x.text): O[x.text].append(("n:" + (kind(T[i + 1]) if i + 1 < len(T) else "end"), "p:" + (kind(T[i - 1]) if i else "start"), "f:" + str(first)) + ((qsize(T, i),) if SIZE else ()) + ((("w:first" if i == wi[0] else "w:last" if i == wi[-1] else "w:mid"),) if WHERE else ()))
            first = False
    return O
def scorer(O, anchors):
    ca = collections.Counter(f for w in anchors for fs in O[w] for f in fs); call = collections.Counter(f for w in O for fs in O[w] for f in fs)
    V = len(call); na = sum(ca.values()); nall = sum(call.values())
    lr = {f: math.log((ca[f] + 1) / (na + V)) - math.log((call[f] + 1) / (nall + V)) for f in call}
    return lambda w: sum(lr[f] for fs in O[w] for f in fs) / len(O[w])
def auc(pos, neg):
    s = 0.0
    for a in pos:
        for b in neg: s += 1 if a > b else 0.5 if a == b else 0
    return s / (len(pos) * len(neg))
out = {"S4": {}}
LB = list(aegean.load("damos"))
for site in ("KN", "PY"):
    O = occs([d for d in LB if d.id[:2] == site]); P = [w for w in O if GOLD.get(w) == "person"]; N = [w for w in O if w in GOLD and GOLD[w] != "person"]
    rng = random.Random(4); A = []
    for _ in range(20):
        anc = rng.sample(P, min(27, len(P) // 2)); sc = scorer(O, anc); A.append(auc([sc(w) for w in P if w not in anc], [sc(w) for w in N]))   # W2: hand key has fewer persons
    out["S4"][site] = dict(persons=len(P), non_persons=len(N), mean_auc=round(sum(A) / len(A), 3), min_auc=round(min(A), 3), max_auc=round(max(A), 3))
    print(site, out["S4"][site], flush=True)
out["S4_passes"] = all(r["mean_auc"] >= 0.70 for r in out["S4"].values()); print("S4 passes:", out["S4_passes"])
if _os.environ.get("CURVE"):   # S9: leave-one-anchor-out 'above the median' rate on Linear B vs contamination
    out["S9"] = {}
    for site in ("KN", "PY"):
        O = occs([d for d in LB if d.id[:2] == site]); P = [w for w in O if GOLD.get(w) == "person"]; N = [w for w in O if w in GOLD and GOLD[w] != "person"]
        W2 = [w for w in O if len(O[w]) >= 2]; out["S9"][site] = {}
        for q in (0, 0.1, 0.2, 0.3, 0.4):
            rng = random.Random(9); vals = []
            for _ in range(20):
                k = round(27 * q); anc = rng.sample(P, 27 - k) + rng.sample(N, k); hits = []
                for w in anc:
                    s2 = scorer(O, [x for x in anc if x != w]); pool = W2 if len(O[w]) >= 2 else list(O); v = s2(w)
                    hits.append(sum(s2(x) < v for x in pool) / len(pool) > 0.5)
                vals.append(sum(hits) / len(hits))
            out["S9"][site][str(q)] = round(sum(vals) / len(vals), 3); print("S9", site, q, out["S9"][site][str(q)], flush=True)
if _os.environ.get("CONTAM"):   # S8: a share of the 27 anchors replaced by random non-persons; ranks of totals and places
    q = float(_os.environ["CONTAM"]); out["S8"] = {"contamination": q}
    for site in ("KN", "PY"):
        O = occs([d for d in LB if d.id[:2] == site]); P = [w for w in O if GOLD.get(w) == "person"]; N = [w for w in O if w in GOLD and GOLD[w] != "person"]
        TOT = [w for w in O if GOLD.get(w) == "transaction" and len(O[w]) >= 2]; PL = [w for w in O if GOLD.get(w) == "place" and len(O[w]) >= 2]
        rng = random.Random(8); A = []; rt = []; rp = []
        for _ in range(20):
            k = round(27 * q); anc = rng.sample(P, 27 - k) + rng.sample(N, k); sc = scorer(O, anc)
            A.append(auc([sc(w) for w in P if w not in anc], [sc(w) for w in N if w not in anc]))
            W2 = sorted([w for w in O if len(O[w]) >= 2], key=sc, reverse=True); rk = {w: i / (len(W2) - 1) for i, w in enumerate(W2)}
            rt += [rk[w] for w in TOT if w not in anc]; rp += [rk[w] for w in PL if w not in anc]
        out["S8"][site] = dict(mean_auc=round(sum(A) / len(A), 3), totals_mean_rank_from_top=round(sum(rt) / max(1, len(rt)), 3), totals_top_half=round(sum(r < 0.5 for r in rt) / max(1, len(rt)), 3),
                               places_mean_rank_from_top=round(sum(rp) / max(1, len(rp)), 3), places_top_half=round(sum(r < 0.5 for r in rp) / max(1, len(rp)), 3), totals=len(TOT), places=len(PL))
        print("S8", site, out["S8"][site], flush=True)
if out["S4_passes"]:
    O = occs(list(load_lineara())); anc = [w for w, c in json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"].items() if c == "person" and w in O]
    sc = scorer(O, anc); W2 = sorted([w for w in O if len(O[w]) >= 2], key=sc, reverse=True); rank = {w: i / (len(W2) - 1) for i, w in enumerate(W2)}
    known = {w: (round(rank[w], 3) if w in rank else None) for w in ("KU-RO", "KI-RO", "PO-TO-KU-RO", "PA-I-TO", "RI-KA-TA")}
    loo = []
    for w in anc:
        s2 = scorer(O, [x for x in anc if x != w]); vals = sorted(s2(x) for x in W2) if len(O[w]) >= 2 else sorted(s2(x) for x in O)
        pool = W2 if len(O[w]) >= 2 else list(O); v = s2(w); loo.append(sum(s2(x) < v for x in pool) / len(pool))
    LOO = dict(zip(anc, [round(q, 3) for q in loo]))   # S10: each crib's held-out percentile (share of words it outranks)
    out["S5"] = dict(words_2plus=len(W2), known_non_person_rank_from_top=known, all_known_bottom_half=all(v is not None and v > 0.5 for v in known.values()),
                     loo_crib_above_median=round(sum(q > 0.5 for q in loo) / len(loo), 3), top30=W2[:30],
                     loo_by_crib=dict(sorted(LOO.items(), key=lambda kv: kv[1])))
    print(out["S5"])
json.dump(out, open(ROOT + "/data/" + _os.environ.get("OUTF", "pu_persons") + ".json", "w"), indent=1, ensure_ascii=False)
