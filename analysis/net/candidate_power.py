"""Value of information for the language screen (P5, language side): how many word types must a small surviving
corpus have (Eteocretan, a short bilingual, a new find) for the word-shape screen of candidate_language.py to point
to its own language? Known answer: draw m word types of Linear B Pylos as the 'small corpus' and ask whether its
signature (the nine word-shape measures of candidate_language.sig, no affix balance) is nearest to Linear B Knossos
among all corpora of candidate_corpora.C at the same size m (reference = mean of NREF draws; measures scaled by the
spread of the Knossos draws at that size). NTEST test draws per size. Also reported: nearest is Knossos or respelled
Homeric Greek (same language, other spelling). Writes 'language_screen_size' into data/power.json."""
import os, sys, json, random, math, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
sys.path.insert(0, ROOT + "/analysis/net")
from candidate_corpora import C, KIND
src = open(ROOT + "/analysis/net/candidate_language.py").read(); exec(src[src.index("def H(c)"):src.index("STRUCT = ")])
NREF = int(os.environ.get("NREF", 200)); NTEST = int(os.environ.get("NTEST", 500)); rng = random.Random(83)
TEST = "Linear B PY"; SAME = "Linear B KN"; GREEK = [k for k in C if "Iliad" in k or "Homer" in k]
rows = []
for m in (20, 30, 40, 60, 80, 100, 150, 200):
    refs = {k: V for k, V in C.items() if k != TEST and k != "Linear A" and len(V) >= m}
    R = {}; KN = None
    for k, V in refs.items():
        D = np.array([sig(rng.sample(V, m)) for _ in range(NREF if len(V) > m else 1)])
        R[k] = np.nanmean(D, 0)
        if k == SAME: KN = D
    sd = np.maximum(np.nanstd(KN, 0), 1e-3)
    hit = hit2 = 0; n = 0
    for _ in range(NTEST):
        s = np.array(sig(rng.sample(C[TEST], m)))
        d = {k: float(np.sqrt(np.nansum(((s - mu) / sd) ** 2))) for k, mu in R.items()}
        best = min(d, key=d.get); n += 1; hit += best == SAME; hit2 += best == SAME or best in GREEK
    rows.append(dict(word_types=m, candidates=len(R), nearest_is_knossos=round(hit / n, 3), nearest_is_greek_any=round(hit2 / n, 3)))
    print(rows[-1], flush=True)
P = json.load(open(ROOT + "/data/power.json"))
P["language_screen_size"] = dict(note="Share of small Linear B Pylos samples whose word-shape signature is nearest to Linear B Knossos (or to respelled Homeric Greek) among all screened corpora at the same size: how big a surviving Minoan-language corpus must be for the screen to recognise it.", rows=rows)
json.dump(P, open(ROOT + "/data/power.json", "w"), indent=1, ensure_ascii=False)
