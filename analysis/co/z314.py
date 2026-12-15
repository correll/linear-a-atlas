"""Z314 (key data/z314_key.json): the hand vote and findspot vote of Z313 on Linear A. (a) leave-one-anchor-out against
shuffled hands / findspots; (b) the rows the ledger would gain, written to data/z314_votes.json for evidence.py (CTXVOTE=1).
Writes data/z314_result.json."""
import os, sys, json, random, collections, re
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from anchors import anchors
import corpus_corrections as CC
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
LAB = {w: k for w, (k, s) in anchors().items()}; O = {o["id"]: o for o in J("objects")}
def strength(c):
    top, v = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0]; tot = sum(c.values())
    return top, ("1 vote" if v == 1 else "2 votes" if v == 2 else "3+ votes") + (", unanimous" if v == tot else ", mixed")
DOCS = []
for d in CC.load_lineara():
    ws = sorted({t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text)})
    if ws: o = O.get(d.id, {}); DOCS.append(dict(id=d.id, words=ws, hand=o.get("scribe") or None, findspot=o.get("findspot") or None))
dw = collections.defaultdict(set)
for i, d in enumerate(DOCS):
    for w in d["words"]: dw[w].add(i)
def vote(w, ctx, known):
    D = dw[w]; C = sorted({ctx[i] for i in D if ctx[i] is not None}); v = collections.Counter()
    for c in C:
        idx = [i for i in range(len(DOCS)) if ctx[i] == c and i not in D]; seen = set()
        for i in idx:
            for k in DOCS[i]["words"]:
                if k in known and k != w and k not in seen: seen.add(k); v[known[k]] += 1
    return v
Z = J("z323_result")["sites"]   # rates with every word class as target (Z323); the registered run read z313_result; res = {}; rows = []
for field in ("hand", "findspot"):
    ctx = [d[field] for d in DOCS]; have = [i for i, c in enumerate(ctx) if c is not None]
    def loo(cx):
        r = n = 0
        for w in sorted(LAB):
            if w not in dw: continue
            v = vote(w, cx, LAB)
            if v: n += 1; r += strength(v)[0] == LAB[w]
        return r, n
    r0, n0 = loo(ctx); rng = random.Random(314); null = []
    for _ in range(2000):
        lab = [ctx[i] for i in have]; rng.shuffle(lab); cx = list(ctx)
        for i, l in zip(have, lab): cx[i] = l
        a, b = loo(cx); null.append(a / b if b else 0)
    obs = r0 / n0 if n0 else 0
    base = collections.Counter(LAB[w] for w in LAB if w in dw and vote(w, ctx, LAB)).most_common(1)
    rate = {b: min(Z[s][field]["bins"][b][2] for s in Z) for b in Z["KN"][field]["bins"] if all(b in Z[s][field]["bins"] and Z[s][field]["bins"][b][1] >= 50 for s in Z)}
    mine = []
    for w in sorted(dw):
        if w in LAB: continue
        v = vote(w, ctx, LAB)
        if not v: continue
        top, st = strength(v)
        if st in rate: mine.append(dict(word=w, context=field, kind=top, strength=st, rate=rate[st], votes=dict(v)))
    rows += mine
    res[field] = dict(documents_with=len(have), anchors_voted=n0, right=r0, share_right=round(obs, 3), null_mean=round(sum(null) / len(null), 3), p=round((sum(x >= obs for x in null) + 1) / 2001, 4),
                      commonest_class_among_voted=[base[0][0], round(base[0][1] / n0, 3)] if base else None, bin_rates_used=rate, words_given_a_row=len(mine), rows_by_kind=dict(collections.Counter(x["kind"] for x in mine)),
                      holds=bool(n0 and obs > sum(null) / len(null) and (sum(x >= obs for x in null) + 1) / 2001 < 0.05))
    print(field, res[field], flush=True)
json.dump(rows, open(ROOT + "/data/z314_votes.json", "w"), indent=0, ensure_ascii=False)
json.dump(dict(test="Z314", linear_a=res), open(ROOT + "/data/z314_result.json", "w"), indent=1, ensure_ascii=False)
