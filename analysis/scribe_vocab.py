"""Do Haghia Triada scribes write about different people/places? Shared words between tablets of the same
hand vs different hands, against scribe labels shuffled among the same tablets."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, itertools, collections
import numpy as np
rng = random.Random(2)
O = [o for o in json.load(open(ROOT + "/data/objects.json")) if o.get("site") == "Haghia Triada" and o.get("scribe") and o.get("group") == "Administrative clay"]
R = {r["word"]: r["role"] for r in json.load(open(ROOT + "/data/word_roles2.json"))["roles"]}
def ws(o, names_only=False):
    w = {x for x in (o.get("words") or "").split() if "-" in x and "*" not in x}
    return {x for x in w if R.get(x, "").startswith("local entry word")} if names_only else w
for names_only in (False, True):
    T = [(o["scribe"], ws(o, names_only)) for o in O]
    T = [t for t in T if t[1]]
    labels = [s for s, _ in T]; sets = [w for _, w in T]
    pairs = list(itertools.combinations(range(len(T)), 2))
    share = np.array([len(sets[i] & sets[j]) > 0 for i, j in pairs])
    def stat(lab):
        same = np.array([lab[i] == lab[j] for i, j in pairs])
        return share[same].mean() - share[~same].mean()
    obs = stat(labels); null = []
    for _ in range(10000):
        l = labels[:]; rng.shuffle(l); null.append(stat(l))
    null = np.array(null)
    print("names only" if names_only else "all words", len(T), "tablets", len(set(labels)), "scribes",
          "same-hand pairs sharing a word minus different-hand:", round(float(obs), 4), "null", round(float(null.mean()), 4),
          "p", round(float(((null >= obs).sum() + 1) / 10001), 4))
