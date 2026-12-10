"""Plan P23 R8: which Linear B archive does Haghia Triada resemble in how person names sit on a tablet? Occurrence-level
profile of (next token kind: number / logogram / word / end / other) x (first word of the document: yes / no) for
person words: Linear A = the person anchors of data/fg_anchor_la_r7.json (name cribs) on Haghia Triada documents;
Linear B = wide-key persons at Knossos and at Pylos. Also all clean words, class-blind. Jensen-Shannon distance (base 2)
HT-KN and HT-PY, with a bootstrap over word types (2,000 draws): share of draws where HT is closer to Pylos.
Prediction: HT persons look like Pylos persons (inside lists, before logograms/numbers). Writes data/ht_format_profile.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, math, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from corpus_corrections import load_lineara
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def kind(t): return "num" if t.kind.value == "numeral" else "logo" if t.kind.value == "logogram" else "word" if t.kind.value == "word" else "other"
def occs(docs):
    o = collections.defaultdict(list)
    for d in docs:
        T = [x for x in d.tokens if x.kind.value != "separator"]; first = True
        for i, x in enumerate(T):
            if x.kind.value != "word": continue
            if clean(x.text): o[x.text].append(((kind(T[i + 1]) if i + 1 < len(T) else "end"), first))
            first = False
    return o
LB = list(aegean.load("damos")); LA = [d for d in load_lineara() if d.id.startswith("HT")]
O = {"KN": occs([d for d in LB if d.id[:2] == "KN"]), "PY": occs([d for d in LB if d.id[:2] == "PY"]), "HT": occs(LA)}
ANC = json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"]
SEL = {"persons": {"KN": [w for w in O["KN"] if GOLD.get(w) == "person"], "PY": [w for w in O["PY"] if GOLD.get(w) == "person"], "HT": [w for w in O["HT"] if ANC.get(w) == "person"]},
       "all words": {s: list(O[s]) for s in O}}
CELLS = [(n, f) for n in ("num", "logo", "word", "end", "other") for f in (True, False)]
def prof(site, words):
    c = collections.Counter(x for w in words for x in O[site][w]); t = sum(c.values())
    return [(c[k] + 0.5) / (t + 0.5 * len(CELLS)) for k in CELLS]
def js(p, q):
    m = [(a + b) / 2 for a, b in zip(p, q)]
    kl = lambda a, b: sum(x * math.log2(x / y) for x, y in zip(a, b) if x > 0)
    return math.sqrt((kl(p, m) + kl(q, m)) / 2)
out = {}; rng = random.Random(8)
for lab, S in SEL.items():
    P = {s: prof(s, S[s]) for s in S}
    r = dict(word_types={s: len(S[s]) for s in S}, js_HT_KN=round(js(P["HT"], P["KN"]), 3), js_HT_PY=round(js(P["HT"], P["PY"]), 3), js_KN_PY=round(js(P["KN"], P["PY"]), 3),
             profile={s: {f"{n}|{'head' if f else 'inside'}": round(v, 3) for (n, f), v in zip(CELLS, P[s])} for s in P})
    closer = 0
    for _ in range(2000):
        B = {s: [rng.choice(S[s]) for _ in S[s]] for s in S}; Q = {s: prof(s, B[s]) for s in S}
        closer += js(Q["HT"], Q["PY"]) < js(Q["HT"], Q["KN"])
    r["share_draws_HT_closer_to_PY"] = round(closer / 2000, 3); out[lab] = r
    print(lab, r["word_types"], "HT-KN", r["js_HT_KN"], "HT-PY", r["js_HT_PY"], "KN-PY", r["js_KN_PY"], "closer to PY", r["share_draws_HT_closer_to_PY"], flush=True)
# U26 (added 08:44Z): class-blind profiles of the other Linear A archives against HT, KN and PY
if _os.environ.get("ARCHIVES"):
    ALLLA = list(load_lineara()); res = {}
    for pre in ("KH", "ZA", "PH"):
        O[pre] = occs([d for d in ALLLA if d.id.startswith(pre)])
    P = {s: prof(s, list(O[s])) for s in ("HT", "KN", "PY", "KH", "ZA", "PH")}
    for s2 in ("KH", "ZA", "PH"):
        res[s2] = dict(word_types=len(O[s2]), uses=sum(len(v) for v in O[s2].values()), **{"js_" + t: round(js(P[s2], P[t]), 3) for t in ("HT", "KN", "PY")},
                       profile={f"{n}|{'head' if f else 'inside'}": round(v, 3) for (n, f), v in zip(CELLS, P[s2])})
        print(s2, {k: v for k, v in res[s2].items() if k != "profile"})
    out["U26_other_archives"] = res
json.dump(out, open(ROOT + "/data/ht_format_profile.json", "w"), indent=1)
