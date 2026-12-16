"""Calibration check asked for by the lexicon review (9 Dec): the class 'name (person or place)' from list votes is
calibrated on Linear B over all words (second_evidence.py, 'A coarse label'). Are rare words (seen 1-2 times) right as
often as frequent ones? Same procedure as second_evidence.py round 1 (55 random Linear B anchors, NDRAW draws), the
rate split by how often the word occurs in the Knossos + Pylos corpus. Writes data/coarse_by_uses.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, random, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from second_evidence import two_rounds, NAME, LR, GOLD, SERIES_GOLD
from lb_gold_series import RARE_OTHER
NDRAW = int(_os.environ.get("NDRAW", 200))
K = {w: LR.k5(k) for w, k in ({**GOLD} if _os.environ.get("HANDKEY") else {**SERIES_GOLD, **RARE_OTHER, **GOLD}).items()}
D = LR.lists("damos", lambda i: i[:2] in ("KN", "PY")); present = sorted({w for E in D for w in E if w in K})
H = {k: v["accuracy"] for k, v in json.load(open(ROOT + "/data/list_calibration_certain.json"))["Linear B, 42 known neighbours (30 draws)"].items()}
U = collections.Counter(t.text for d in aegean.load("damos") if d.id[:2] in ("KN", "PY") for t in d.tokens if t.kind.value == "word")
def ub(n): return "1-2 uses" if n <= 2 else "3-5 uses" if n <= 5 else "6+ uses"
A = collections.defaultdict(lambda: [0, 0]); F = collections.Counter()
for s in range(NDRAW):
    anc = {w: K[w] for w in random.Random(s).sample(present, 55)}; r1, _ = two_rounds(D, anc, H)
    for w, (top, st, h) in r1.items():
        if w not in K or K[w] == "transaction": continue
        if top in NAME: key = st + " | " + ub(U[w]); A[key][0] += K[w] in NAME; A[key][1] += 1
        if K[w] == "other" and U[w] <= 2: F[top in NAME] += 1   # rare non-names: how often do list votes call them a name?
out = {k: dict(cases=n, name_class_right=round(a / n, 3)) for k, (a, n) in sorted(A.items())}
out["rare non-names (1-2 uses) voted into 'name'"] = dict(cases=F[True] + F[False], voted_name=F[True], share=round(F[True] / max(1, F[True] + F[False]), 3))
out["rare non-name words in the key"] = len([w for w in RARE_OTHER if U[w] <= 2])
print(json.dumps(out, indent=0)); json.dump(out, open(ROOT + ("/data/coarse_by_uses_handkey.json" if _os.environ.get("HANDKEY") else "/data/coarse_by_uses.json"), "w"), indent=1)
# The rates read here are those measured with certain known words (data/*_certain.json), because this test draws certain known words (Z352).
