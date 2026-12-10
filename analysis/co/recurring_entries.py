"""Plan P23 R34/R35 (pre-registered 06:42Z). R34 Linear B: words that recur with varying numbers on 2+ documents AND
stand as entries right before a commodity sign (logogram then number) at least once - share of persons (wide key) at
Knossos and Pylos; 30%+ at either site = recurring persons are a Linear B pattern; under 10% at both = such words are
mostly terms. R35 Linear A: for the 7 recurring crib persons, the commodity families they stand before (logogram
right after them), and for comparison the same for the Linear B recurring persons. Writes data/recurring_entries.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from corpus_corrections import load_lineara
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = GOLD if _os.environ.get('HANDONLY') else {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}   # P27 W8
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def scan(docs):
    V = collections.defaultdict(set); D = collections.defaultdict(set); LOG = collections.defaultdict(collections.Counter)
    for d in docs:
        T = [x for x in d.tokens if x.kind.value != "separator"]
        for i, x in enumerate(T):
            if x.kind.value != "word" or not clean(x.text): continue
            a = T[i + 1] if i + 1 < len(T) else None; b = T[i + 2] if i + 2 < len(T) else None
            if a is not None and a.kind.value == "numeral": V[x.text].add(a.text); D[x.text].add(d.id)
            elif a is not None and a.kind.value == "logogram" and b is not None and b.kind.value == "numeral":
                V[x.text].add(b.text); D[x.text].add(d.id); LOG[x.text][re.split(r"[+:;\[]", a.text)[0]] += 1
    return V, D, LOG
out = {"R34": {}}
LB = list(aegean.load("damos"))
for s in ("KN", "PY"):
    V, D, LOG = scan([d for d in LB if d.id[:2] == s])
    W = [w for w in V if len(V[w]) > 1 and len(D[w]) >= 2 and LOG[w] and w in GOLD]
    c = collections.Counter("person" if GOLD[w] == "person" else GOLD[w] for w in W)
    out["R34"][s] = dict(words=len(W), classes=dict(c), person_share=round(c["person"] / max(1, len(W)), 3),
                         persons_commodities={w: dict(LOG[w]) for w in W if GOLD[w] == "person"})
    print(s, out["R34"][s]["words"], out["R34"][s]["classes"], out["R34"][s]["person_share"]); print("  persons:", out["R34"][s]["persons_commodities"])
ps = [r["person_share"] for r in out["R34"].values()]
out["R34_reading"] = "recurring persons are a Linear B pattern" if max(ps) >= 0.30 else "mostly terms" if max(ps) < 0.10 else "in between"
V, D, LOG = scan(load_lineara())
SEV = ["TA-NA-TI", "PA-JA-RE", "KI-DA-RO", "DI-DE-RU", "PA-RA-NE", "QA-QA-RU", "DA-I-PI-TA"]
out["R35"] = {w: dict(values=sorted(V[w]), documents=sorted(D[w]), commodities=dict(LOG[w])) for w in SEV}
for w in SEV: print(w, out["R35"][w])
print(out["R34_reading"])
# R36 (pre-registered 06:47Z after R35 showed the 7 words carry only small bare numbers, mostly 1-2, fractions, at most 20):
# Linear B words that recur on 2+ documents with varying numbers ALL <= 20 and never before a logogram - share of persons
def small(v):
    try: return int(v) <= 20
    except ValueError: return True   # fractions
out["R36"] = {}
for s in ("KN", "PY"):
    V, D, LOG = scan([d for d in LB if d.id[:2] == s])
    W = [w for w in V if len(V[w]) > 1 and len(D[w]) >= 2 and not LOG[w] and all(small(v) for v in V[w]) and w in GOLD]
    c = collections.Counter(GOLD[w] for w in W)
    out["R36"][s] = dict(words=len(W), classes=dict(c), person_share=round(c["person"] / max(1, len(W)), 3), example_persons=[w for w in W if GOLD[w] == "person"][:10])
    print("R36", s, out["R36"][s])
json.dump(out, open(ROOT + "/data/recurring_entries" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1, ensure_ascii=False)
