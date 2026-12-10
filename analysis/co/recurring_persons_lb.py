"""Plan P23 R17: how do real persons recur with numbers in Linear B? Words with 2+ numbered uses (followed by a number,
directly or after one logogram) at Knossos and Pylos; over pairs of their documents with a recorded scribe, the share
written by the same hand. Persons (wide key) vs all other recurring words: mean same-hand share of the persons against
the same number of words drawn at random from the others (10,000). Passes if p < 0.05 at both sites (persons more
same-hand). Writes data/recurring_persons_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, itertools, collections, sys
sys.path.insert(0, ROOT + "/analysis"); import aegean
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = GOLD if _os.environ.get('HANDONLY') else {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}   # P27 W8
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
out = {}
for site in ("KN", "PY"):
    U = collections.defaultdict(set); SC = {}
    for d in aegean.load("damos"):
        if d.id[:2] != site: continue
        if getattr(d.meta, "scribe", None): SC[d.id] = str(d.meta.scribe)
        T = [x for x in d.tokens if x.kind.value != "separator"]
        for i, x in enumerate(T[:-1]):
            if x.kind.value != "word" or not clean(x.text): continue
            a = T[i + 1]; b = T[i + 2] if i + 2 < len(T) else None
            if a.kind.value == "numeral" or (a.kind.value == "logogram" and b is not None and b.kind.value == "numeral"): U[x.text].add(d.id)
    S = {}
    for w, ds in U.items():
        ds = [x for x in ds if x in SC]
        if len(ds) < 2: continue
        pr = list(itertools.combinations(sorted(ds), 2)); S[w] = sum(SC[a] == SC[b] for a, b in pr) / len(pr)
    P = [w for w in S if GOLD.get(w) == "person"]; R = [w for w in S if GOLD.get(w) != "person"]
    obs = sum(S[w] for w in P) / len(P) if P else None; rng = random.Random(17); ge = 0
    for _ in range(10000):
        s = rng.sample(R, len(P)); ge += sum(S[w] for w in s) / len(s) >= obs
    out[site] = dict(persons=len(P), others=len(R), persons_same_hand=round(obs, 3), others_same_hand=round(sum(S[w] for w in R) / len(R), 3), p=round((ge + 1) / 10001, 4))
    print(site, out[site])
json.dump(out, open(ROOT + "/data/recurring_persons_lb" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1)
