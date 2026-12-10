"""Plan P18 L1: hand spread as a length-free name/term cue. For word types on 3+ documents with a recorded scribe at one
site, spread = distinct hands / documents. Linear B gate (wide key, places left out): persons vs terms, AUC (persons
lower expected), labels shuffled within document-count strata (3, 4-5, 6-10, 11+), 10,000 shuffles. Linear A: Haghia
Triada documents with a scribe; name anchors vs KU-RO / KI-RO / PO-TO-KU-RO, and all words on 3+ documents.
Writes data/hand_spread.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD as G0
import lb_gold_series as S
import aegean
from corpus_corrections import load_lineara
GOLD = {**S.SERIES_GOLD, **S.RARE_OTHER, **G0}; N = 10000; rng = random.Random(53)
sb = lambda n: 0 if n == 3 else 1 if n <= 5 else 2 if n <= 10 else 3
def auc(pos, neg): return sum(1 if a > b else 0.5 if a == b else 0 for a in pos for b in neg) / (len(pos) * len(neg))
out = {}
for site in ("PY", "KN"):
    wh = collections.defaultdict(dict)
    for d in aegean.load("damos"):
        if not d.id.startswith(site + " ") or not getattr(d.meta, "scribe", None): continue
        for t in d.tokens:
            if t.kind.value == "word": wh[t.text][d.id] = str(d.meta.scribe)
    rows = [(w, len(set(v.values())) / len(v), len(v), GOLD[w] == "person") for w, v in wh.items() if len(v) >= 3 and w in GOLD and GOLD[w] != "place"]
    obs = auc([r[1] for r in rows if r[3]], [r[1] for r in rows if not r[3]]); st = collections.defaultdict(list)
    for i, r in enumerate(rows): st[sb(r[2])].append(i)
    ge = 0
    for _ in range(N):
        lab = [r[3] for r in rows]
        for idx in st.values():
            L = [lab[i] for i in idx]; rng.shuffle(L)
            for i, l in zip(idx, L): lab[i] = l
        ge += auc([r[1] for r, l in zip(rows, lab) if l], [r[1] for r, l in zip(rows, lab) if not l]) <= obs
    out[site] = dict(persons=sum(r[3] for r in rows), terms=sum(not r[3] for r in rows), auc_persons_more_spread=round(obs, 3), p_persons_less_spread=round((ge + 1) / (N + 1), 4),
                     mean=dict(persons=round(sum(r[1] for r in rows if r[3]) / max(1, sum(r[3] for r in rows)), 3), terms=round(sum(r[1] for r in rows if not r[3]) / max(1, sum(not r[3] for r in rows)), 3)))
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}; wh = collections.defaultdict(dict)
for d in load_lineara():
    o = O.get(d.id, {})
    if o.get("site") != "Haghia Triada" or not o.get("scribe"): continue
    for t in d.tokens:
        if t.kind.value == "word": wh[t.text][d.id] = str(o["scribe"])
A = json.load(open(ROOT + "/data/fg_anchor_la.json"))["anchor_words"]
LA = {w: dict(documents=len(v), hands=len(set(v.values())), spread=round(len(set(v.values())) / len(v), 3)) for w, v in wh.items() if len(v) >= 3}
out["HT"] = dict(name_anchors={w: LA[w] for w in A if A[w] == "person" and w in LA}, term_anchors={w: LA[w] for w in ("KU-RO", "KI-RO", "PO-TO-KU-RO") if w in LA},
                 words_3plus=dict(sorted(LA.items(), key=lambda kv: -kv[1]["documents"])))
print(json.dumps({k: v for k, v in out.items() if k != "HT"}, indent=1)); print(json.dumps({k: v for k, v in out["HT"].items() if k != "words_3plus"}, indent=1))
json.dump(out, open(ROOT + "/data/hand_spread.json", "w"), indent=1, ensure_ascii=False)
