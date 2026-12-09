"""Which spelling convention for word ends does Linear A look like? A dead-vowel convention (Cypriot syllabary: a
word-final consonant written as consonant + e) piles word-final syllables onto a few C+e signs; Linear B leaves final
consonants unwritten. Measures, per corpus, on m word types drawn without replacement (NRES draws):
  ending entropy     entropy of the last sign minus mean entropy of middle signs (words of 3+ signs), bits
  final C+e share    share of last syllables that are consonant + e
  C+e final/other    final C+e share divided by the C+e share of all other positions (controls for how common e is)
Corpora: Cypriot Greek as written and with final dead -e syllables (-se, -ne, -re, -ke) dropped, Eteocypriot, Linear B
Knossos and Pylos, Linear A. Writes data/spelling_convention.json."""
import os, sys, json, math, random, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
gsrc = open(ROOT + "/analysis/net/grammar_matched.py").read(); exec(gsrc[:gsrc.index("LA = set()")])
sys.path.insert(0, ROOT + "/analysis/co"); import cypriot_bed as CB
rng = random.Random(83); NRES = int(os.environ.get("NRES", 10000)); M = int(os.environ.get("M", 100))
def tup(w): return tuple(x.upper().replace("₂", "2").replace("₃", "3") for x in w.split("-"))
def dropfinal(t): return t[:-1] if len(t) >= 3 and t[-1] in ("SE", "NE", "RE", "KE") else t
GR = [tup(w) for w in CB.types("cypriot", lambda d: d.meta.site in ("Marion", "Kurion"))]
C = {"Cypriot Greek, as written": GR, "Cypriot Greek, dead -e dropped": sorted({dropfinal(w) for w in GR}),
     "Eteocypriot": [tup(w) for w in CB.types("cypriot", lambda d: d.meta.site == "Amathus")]}
for a in ("KN", "PY"): C[f"Linear B {a}"] = sorted(set().union(*[wt(d) for d in aegean.load("damos") if d.id.startswith(a)]))
C["Linear A"] = sorted(set().union(*[wt(d) for d in aegean.load("lineara")]))
def ce(x): return len(x) == 2 and x.endswith("E") and x[0] not in "AEIOU"
def measures(V):
    W = [w for w in V if len(w) >= 3]
    fin = np.mean([ce(w[-1]) for w in V]); oth = [ce(x) for w in V for x in w[:-1]]; o = np.mean(oth) if oth else float("nan")
    return ending_entropy(V), fin, (fin / o if o else float("nan"))
res = {"m_word_types": M, "draws": NRES, "corpora": {}}
for k, V in C.items():
    full = measures(V); vals = np.array([measures(rng.sample(V, M)) for _ in range(NRES)]) if len(V) > M else np.array([full])
    res["corpora"][k] = dict(word_types=len(V), full=dict(ending_entropy=round(float(full[0]), 3), final_ce_share=round(float(full[1]), 3), ce_final_over_other=round(float(full[2]), 2)),
                             at_m={n: dict(mean=round(float(np.nanmean(vals[:, i])), 3), p5=round(float(np.nanpercentile(vals[:, i], 5)), 3), p95=round(float(np.nanpercentile(vals[:, i], 95)), 3))
                                   for i, n in enumerate(("ending_entropy", "final_ce_share", "ce_final_over_other"))})
    print(k, res["corpora"][k], flush=True)
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/spelling_convention.json", "w"), indent=1)
