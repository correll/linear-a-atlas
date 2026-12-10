"""Plan P16 H1: room spread as a length-free name/term cue. For word types on 3+ documents with findspots at one site,
spread = 1 - share of its documents in its commonest findspot. Linear B gate (wide key, places left out): persons vs
terms (goods, qualifier, transaction, title, function, religious), AUC (persons lower spread expected), null by shuffling
class labels within document-count strata (3, 4-5, 6-10, 11+), 10,000 shuffles. Linear A: Haghia Triada tablets with
room findspots; spread of the name anchors (name cribs) vs KU-RO / KI-RO / PO-TO-KU-RO, and every word on 3+ tablets.
Writes data/room_spread.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD as G0
import lb_gold_series as S
import aegean
from corpus_corrections import load_lineara
GOLD = {**S.SERIES_GOLD, **S.RARE_OTHER, **G0}; N = 10000; rng = random.Random(31)
def room(f):
    if not f: return None
    m = re.match(r"(PY|KN),?\s*([^—\-]+)", f); return m.group(2).strip().rstrip(",") if m else None
def spread(docs_rooms):
    c = collections.Counter(docs_rooms); return 1 - c.most_common(1)[0][1] / len(docs_rooms)
sb = lambda n: 0 if n == 3 else 1 if n <= 5 else 2 if n <= 10 else 3
def auc(pos, neg):
    s = sum(1 if a > b else 0.5 if a == b else 0 for a in pos for b in neg); return s / (len(pos) * len(neg))
out = {}
for site in ("PY", "KN"):
    wr = collections.defaultdict(dict)
    for d in aegean.load("damos"):
        if not d.id.startswith(site + " "): continue
        r = room(getattr(d.meta, "findspot", None))
        if not r: continue
        for t in d.tokens:
            if t.kind.value == "word": wr[t.text][d.id] = r
    rows = [(w, spread(list(v.values())), len(v), GOLD[w] == "person") for w, v in wr.items() if len(v) >= 3 and w in GOLD and GOLD[w] != "place"]
    obs = auc([s for _, s, _, p in rows if p], [s for _, s, _, p in rows if not p])
    st = collections.defaultdict(list)
    for i, r in enumerate(rows): st[sb(r[2])].append(i)
    ge = 0
    for _ in range(N):
        lab = [r[3] for r in rows]
        for idx in st.values():
            L = [lab[i] for i in idx]; rng.shuffle(L)
            for i, l in zip(idx, L): lab[i] = l
        a = auc([r[1] for r, l in zip(rows, lab) if l], [r[1] for r, l in zip(rows, lab) if not l]); ge += a <= obs
    out[site] = dict(persons=sum(r[3] for r in rows), terms=sum(not r[3] for r in rows), auc_persons_more_spread=round(obs, 3), p_persons_less_spread=round((ge + 1) / (N + 1), 4),
                     mean_spread=dict(persons=round(sum(r[1] for r in rows if r[3]) / max(1, sum(r[3] for r in rows)), 3), terms=round(sum(r[1] for r in rows if not r[3]) / max(1, sum(not r[3] for r in rows)), 3)))
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
place = lambda f: "Villa magazines" if f.startswith("Villa") else f
wr = collections.defaultdict(dict)
for d in load_lineara():
    o = O.get(d.id, {})
    if o.get("site") != "Haghia Triada" or o.get("object") != "Tablet" or not o.get("findspot"): continue
    for t in d.tokens:
        if t.kind.value == "word": wr[t.text][d.id] = place(o["findspot"])
A = json.load(open(ROOT + "/data/fg_anchor_la.json"))["anchor_words"]
LA = {w: dict(documents=len(v), spread=round(spread(list(v.values())), 3), rooms=dict(collections.Counter(v.values()))) for w, v in wr.items() if len(v) >= 3}
out["HT"] = dict(name_anchors={w: LA[w] for w in A if A[w] == "person" and w in LA}, term_anchors={w: LA[w] for w in ("KU-RO", "KI-RO", "PO-TO-KU-RO") if w in LA},
                 all_words_3plus=dict(sorted(LA.items(), key=lambda kv: -kv[1]["documents"])))
print(json.dumps({k: v for k, v in out.items() if k != "HT"}, indent=1)); print(json.dumps({k: v for k, v in out["HT"].items() if k != "all_words_3plus"}, indent=1))
json.dump(out, open(ROOT + "/data/room_spread.json", "w"), indent=1, ensure_ascii=False)
