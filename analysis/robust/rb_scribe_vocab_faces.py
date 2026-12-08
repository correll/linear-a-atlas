"""Same-hand word sharing at Haghia Triada with the two faces of one tablet NOT counted as a pair (faces would
trivially share hand and words). 10,000 shufflings of hands among the same documents."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, itertools, re, sys
import numpy as np
rng = random.Random(3)
O = [o for o in json.load(open(ROOT + "/data/objects.json")) if o.get("site") == "Haghia Triada" and o.get("scribe") and o.get("group") == "Administrative clay"]
tab = lambda i: re.sub(r"[a-e]$", "", i.split("+")[0])
T = [(o["scribe"], {x for x in (o.get("words") or "").split() if "-" in x and "*" not in x}, tab(o["id"])) for o in O]
T = [t for t in T if t[1]]
labels = [s for s, _, _ in T]; sets = [w for _, w, _ in T]
pairs = [(i, j) for i, j in itertools.combinations(range(len(T)), 2) if T[i][2] != T[j][2]]
share = np.array([len(sets[i] & sets[j]) > 0 for i, j in pairs]); I = np.array([i for i, _ in pairs]); J = np.array([j for _, j in pairs])
def stat(lab):
    lab = np.array(lab); same = lab[I] == lab[J]
    return share[same].mean() - share[~same].mean()
obs = stat(labels); null = np.empty(10000)
for k in range(10000):
    l = labels[:]; rng.shuffle(l); null[k] = stat(l)
p = ((null >= obs).sum() + 1) / 10001
print(len(T), "documents", len(pairs), "pairs; same minus different", round(obs * 100, 1), "points; null", round(null.mean() * 100, 2), "p", round(p, 4))
sys.path.insert(0, ROOT + "/analysis/robust"); from setp import setp
setp("scribegoods", "Haghia Triada tablet pairs by the same hand", "0 with hands shuffled (p 0.034); +8.5 (p 0.013) if faces of one tablet are counted as pairs",
     f"0 with hands shuffled (p {p:.3f}, 10,000 shuffles); +8.5 (p 0.010) if faces of one tablet are counted as pairs", 0.034, round(p, 4), 10000, "analysis/robust/rb_scribe_vocab_faces.py")
