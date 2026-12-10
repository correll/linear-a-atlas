"""Gate check for combining factors: quantity (median 1 -> person) and list neighbours are not independent (lists of
names with 1 each feed both). On Linear B (hand + format key; neighbours = a random 42 known words, 30 draws, as in
list_calibration): for words with both factors pointing to 'person', how often are they persons, against the naive
product of the two hit rates? And for words where the two disagree. Writes data/combine_check.json."""
# P27 W7: HANDONLY=1 drops lb_gold_series (format-defined persons) and writes *_handkey.json
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, random, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
src = open(ROOT + "/analysis/list_homogeneity.py").read(); g = {"__name__": "x", "ROOT": ROOT}
exec("import json, collections, random, itertools, sys\nimport numpy as np, aegean\n" + src[src.index("def propagate"):src.index("# blind Linear B")], g)
import quantity as Qm
K = dict({} if _os.environ.get('HANDONLY') else SERIES_GOLD); K.update(GOLD); keep = lambda i: i[:2] in ("KN", "PY")
QB = Qm.quantities("damos", keep); qc = {w: Qm.cls(v) for w, v in QB.items()}
cells = collections.defaultdict(lambda: [0, 0])
for s in range(30):
    known = dict(random.Random(s).sample(sorted(K.items()), 42)); near = g["propagate"]("damos", keep, known)
    for w in K:
        if w in known: continue
        lv = near[w].most_common(1)[0][0] if near.get(w) else None; q = qc.get(w)
        key = ("quantity one" if q == "one" else "quantity other" if q else "no quantity", "list says person" if lv == "person" else "list says other" if lv else "no list vote")
        cells[key][0] += K[w] == "person"; cells[key][1] += 1
out = {" / ".join(k): dict(words=n, person_share=round(a / n, 3)) for k, (a, n) in sorted(cells.items())}
for k, v in out.items(): print(k, v)
json.dump(out, open(ROOT + "/data/combine_check" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1)
