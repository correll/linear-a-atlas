"""Follow-up to finding 'nameendings' (persons in Linear A lists end in -RE/-RU more often, maybe only a Haghia Triada
habit). Persons here are words given 'person' only by their list neighbours (meaningsearch steps 5 and 15), so neither
the word's own ending nor a Linear B match (which favours -U endings adapted to -o) chose them; outside-labelled words
are left out. Share ending in RE or RU among these persons against all other words, for words found only at Haghia
Triada, only elsewhere, and all; Fisher one-sided, and a permutation of the person label among the words of each
site group (10,000). Writes data/nameendings_lists.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, random
import numpy as np, aegean
from scipy.stats import fisher_exact
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
lab = J("roles3")["labelled"]; lc = J("list_calibration")["Linear A words given a kind by their list"]["words"]
person = {w for w, x in lc.items() if x["kind"] == "person" and w not in lab}
sites = collections.defaultdict(set)
for d in aegean.load("lineara"):
    for t in d.tokens:
        if t.kind.value == "word" and "-" in t.text: sites[t.text].add(d.meta.site)
end = lambda w: w.split("-")[-1] in ("RE", "RU")
out = {}; rng = random.Random(5)
for name, sel in [("only at Haghia Triada", lambda s: s == {"Haghia Triada"}), ("not at Haghia Triada", lambda s: "Haghia Triada" not in s), ("all", lambda s: True)]:
    W = [w for w in sites if sel(sites[w]) and w not in lab]
    P = [w for w in W if w in person]; O = [w for w in W if w not in person]
    a = sum(map(end, P)); b = sum(map(end, O)); E = np.array([end(w) for w in W]); k = len(P); obs = a / max(k, 1)
    nl = np.array([E[rng.sample(range(len(W)), k)].mean() for _ in range(10000)])
    out[name] = dict(persons=k, persons_RE_RU=a, others=len(O), others_RE_RU=b, share_persons=round(obs, 3), share_others=round(b / len(O), 3),
                     p_fisher=round(float(fisher_exact([[a, k - a], [b, len(O) - b]], alternative="greater")[1]), 4),
                     p_perm=float(((nl >= obs).sum() + 1) / 10001), words=[w for w in P if end(w)])
    print(name, {x: y for x, y in out[name].items() if x != "words"}, out[name]["words"])
json.dump(out, open(ROOT + "/data/nameendings_lists.json", "w"), indent=1, ensure_ascii=False)
