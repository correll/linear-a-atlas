"""Follow-up to finding 'namecribs' (P8 Q1): where at Knossos do the Linear B forms of Linear A names stand? For the
Linear B words matched in data/name_cribs.json (KN, all rules): the tablets carrying them, their series (first letters of
the tablet id after KN) and findspot; early deposit share (Room of the Chariot Tablets, findspot C, and the North
Entrance Passage, as in knossos_time.py) against the share of all Knossos tablets with a findspot (and against 10,000
random draws of as many word types from Knossos personal and place words, i.e. the key's person/place words).
Writes data/namecribs_contexts.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, random, sys
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
K = {**SERIES_GOLD, **GOLD}
NPERM = int(_os.environ.get("NPERM", 10000)); rng = random.Random(47)
N = json.load(open(ROOT + "/data/name_cribs.json"))
M = sorted({p[1].lower() for k, v in N.items() if k.startswith("KN |") for p in v["pairs"]})
D = [d for d in aegean.load("damos") if d.id.startswith("KN")]
early = lambda d: bool(d.meta.findspot) and (d.meta.findspot.startswith("KN, C") or "NEP" in d.meta.findspot)
ser = lambda d: re.match(r"KN ([A-Z][a-z]?)", d.id).group(1) if re.match(r"KN ([A-Z][a-z]?)", d.id) else "?"
where = collections.defaultdict(set)
for d in D:
    for t in d.tokens:
        if t.kind.value == "word" and t.text in M: where[t.text].add(d.id)
docs = {d.id: d for d in D}
tabs = sorted({i for v in where.values() for i in v}); withspot = [i for i in tabs if docs[i].meta.findspot]
obs = sum(early(docs[i]) for i in withspot) / max(1, len(withspot))
base = sum(early(d) for d in D if d.meta.findspot) / sum(1 for d in D if d.meta.findspot)
# null: Knossos person/place words of the key, same number of word types
pool = [w for w, k in K.items() if k in ("person", "place")]
wpool = collections.defaultdict(set)
for d in D:
    for t in d.tokens:
        if t.kind.value == "word" and t.text in set(pool): wpool[t.text].add(d.id)
pool = [w for w in pool if wpool[w]]
null = []
for _ in range(NPERM):
    S = rng.sample(pool, min(len(M), len(pool))); T = {i for w in S for i in wpool[w] if docs[i].meta.findspot}
    null.append(sum(early(docs[i]) for i in T) / max(1, len(T)))
null = np.array(null)
res = dict(matched_linear_b_words=M, tablets=len(tabs), with_findspot=len(withspot), early_share=round(obs, 3), all_knossos_early_share=round(base, 3),
           keyed_names_early_share_mean=round(float(null.mean()), 3), p=round(float(((null >= obs).sum() + 1) / (NPERM + 1)), 4),
           series=dict(collections.Counter(ser(docs[i]) for i in tabs).most_common()), per_word={w: sorted(v)[:6] for w, v in where.items()})
print(json.dumps({k: v for k, v in res.items() if k != "per_word"}, ensure_ascii=False))
json.dump(res, open(ROOT + "/data/namecribs_contexts.json", "w"), indent=1, ensure_ascii=False)
