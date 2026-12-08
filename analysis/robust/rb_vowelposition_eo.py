"""vowelposition: is the late excess e, o or both? Share of word-final vs word-initial signs with vowel E, and with O,
in words of 3+ signs; null = signs shuffled within each word (10,000 draws). Linear A (both transcriptions),
Knossos Linear B, and the Cypriot syllabary (Greek, which writes final consonants with a dead -e)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import aegean, re, random, json, sys
import numpy as np
sys.path.insert(0, ROOT + "/analysis/robust"); from record import record
SY = re.compile(r"^([A-Z]*?)([AEIOU])[₂₃]?$"); rng = random.Random(6); N = 10000
def vocab(corpus, keep=lambda i: True):
    V = set()
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        for w in d.words:
            s = [x.upper() for x in (w.signs or w.text.split("-"))]
            if len(s) >= 3 and all(SY.match(x) for x in s): V.add(tuple(s))
    return [[SY.match(x).group(2) for x in w] for w in V]
O = json.load(open(ROOT + "/data/objects.json"))
VS = set()
for o in O:
    for w in (o.get("sigla_reading") or "").split():
        s = [x.upper() for x in w.split("-")]
        if len(s) >= 3 and all(SY.match(x) for x in s): VS.add(tuple(s))
def stat(W, v): return np.mean([w[-1] == v for w in W]) - np.mean([w[0] == v for w in W])
res = {}
for name, W in (("Linear A", vocab("lineara")), ("Linear A (SigLA)", [[SY.match(x).group(2) for x in w] for w in VS]), ("Knossos Linear B", vocab("damos", lambda i: i[:2] == "KN")), ("Cypriot syllabary", vocab("cypriot"))):
    r = {}
    for v in "EO":
        o = stat(W, v); nl = np.empty(N)
        for k in range(N):
            S = []
            for w in W:
                x = w[:]; rng.shuffle(x); S.append(x)
            nl[k] = stat(S, v)
        r[v] = dict(last_minus_first=round(float(o), 3), p_late=float(((nl >= o).sum() + 1) / (N + 1)), p_early=float(((nl <= o).sum() + 1) / (N + 1)))
    res[name] = dict(words=len(W), **r); print(name, res[name])
json.dump(res, open(ROOT + "/data/vowel_position_eo.json", "w"), indent=1)
a, s = res["Linear A"], res["Linear A (SigLA)"]
record("vowelposition", "e and o separately", "holds",
       f"the late excess is e, not o: Linear A e last minus first {a['E']['last_minus_first']:+.2f} (p {a['E']['p_late']:.4f}), o {a['O']['last_minus_first']:+.2f} (p {a['O']['p_late']:.2f}); SigLA e {s['E']['last_minus_first']:+.2f}, o {s['O']['last_minus_first']:+.2f}. "
       f"Cypriot Greek, which writes final consonants with a dead -e, shows e {res['Cypriot syllabary']['E']['last_minus_first']:+.2f}; Knossos e {res['Knossos Linear B']['E']['last_minus_first']:+.2f}, o {res['Knossos Linear B']['O']['last_minus_first']:+.2f}. "
       "So the result is 'e is a word-final vowel', which fits a late, secondary e but also an ending or a spelling convention. The finding was restated on 8 Dec to say e (not e and o), which this check supports.", "analysis/robust/rb_vowelposition_eo.py")
