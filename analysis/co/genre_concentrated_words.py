"""Plan P16 H2: are frequent words that concentrate in one kind of document terms rather than names? Linear B (Knossos and
Pylos, wide key, places left out): word types on MIND+ documents; concentration = share of its documents in its
commonest SIGNATURE genre (co/story_genres_lb.py guess, no truth). Compared: share of persons among concentrated (>= 0.5)
vs spread words, with 10,000 shuffles of the concentration labels within document-count strata. Linear A: the same
words (signature genres from co/story_genres_la.py), with the evidence store's label for each. Writes
data/genre_concentrated_words.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys, io, contextlib
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD as G0
import lb_gold_series as S
with contextlib.redirect_stdout(io.StringIO()): import story_genres_lb as SLB
import aegean
from corpus_corrections import load_lineara
GOLD = {**S.SERIES_GOLD, **S.RARE_OTHER, **G0}; MIND = int(_os.environ.get("MIND", 5)); N = 10000; rng = random.Random(37); CUT = 0.5
def profile(pairs):
    W = collections.defaultdict(list)
    for did, g, words in pairs:
        for w in words: W[w].append(g)
    return {w: dict(documents=len(v), concentration=collections.Counter(v).most_common(1)[0][1] / len(v), top=collections.Counter(v).most_common(1)[0][0]) for w, v in W.items() if len(v) >= MIND}
clean = lambda w: "-" in w and not re.search(r"[\[\]̣?]", w)
LBp = profile([(d.id, SLB.guess(d), {t.text for t in d.tokens if t.kind.value == "word" and clean(t.text)}) for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")])
rows = [(w, r["concentration"] >= CUT and r["top"] != "other", r["documents"], GOLD[w] == "person") for w, r in LBp.items() if w in GOLD and GOLD[w] != "place"]
def stat(lab): 
    c = [p for (_, _, _, p), l in zip(rows, lab) if l]; s = [p for (_, _, _, p), l in zip(rows, lab) if not l]
    return (sum(c) / len(c) if c else 0) - (sum(s) / len(s) if s else 0)
obs = stat([r[1] for r in rows]); st = collections.defaultdict(list)
for i, r in enumerate(rows): st[min(r[2] // 5, 4)].append(i)
ge = 0
for _ in range(N):
    lab = [r[1] for r in rows]
    for idx in st.values():
        L = [lab[i] for i in idx]; rng.shuffle(L)
        for i, l in zip(idx, L): lab[i] = l
    ge += stat(lab) <= obs
conc = [r for r in rows if r[1]]; spr = [r for r in rows if not r[1]]
out = dict(linear_b=dict(words=len(rows), concentrated=len(conc), person_share_concentrated=round(sum(r[3] for r in conc) / max(1, len(conc)), 3),
                         person_share_spread=round(sum(r[3] for r in spr) / max(1, len(spr)), 3), p_concentrated_fewer_persons=round((ge + 1) / (N + 1), 4),
                         concentrated_examples=[[w, GOLD[w], LBp[w]["top"], round(LBp[w]["concentration"], 2)] for w, _, _, _ in sorted(conc, key=lambda r: -r[2])[:15]]))
G = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
LAp = profile([(d.id, G[d.id]["guessed"], {t.text for t in d.tokens if t.kind.value == "word" and clean(t.text)}) for d in load_lineara() if d.id in G])
out["linear_a"] = {w: dict(documents=r["documents"], top_genre=r["top"], concentration=round(r["concentration"], 2), evidence_label=L.get(w, {}).get("label"), label_p=L.get(w, {}).get("label_p"))
                   for w, r in sorted(LAp.items(), key=lambda kv: -kv[1]["documents"]) if r["concentration"] >= CUT and r["top"] != "other"}
print(json.dumps(out["linear_b"], indent=1)); print(json.dumps(out["linear_a"], indent=1, ensure_ascii=False)[:1800])
json.dump(out, open(ROOT + "/data/genre_concentrated_words.json", "w"), indent=1, ensure_ascii=False)
