"""Plan P9 R2: in the Knossos sheep tablets (D series), are the shepherds whose names recur in Linear A (finding
'namecribs') tied to particular places? On each D tablet the first word is the shepherd and the place is the keyed
place word on the tablet (lb_gold / series key, kind 'place'). Statistic: how concentrated the matched shepherds' places
are (share in their single most common place) and the share at places whose names are themselves Linear A words
(pa-i-to, su-ki-ri-ta, ...). Null: as many shepherds drawn at random from all D-tablet shepherds (NPERM).
Writes data/minoan_shepherds.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
K = {**SERIES_GOLD, **GOLD}
NPERM = int(_os.environ.get("NPERM", 10000)); rng = random.Random(59)
N = json.load(open(ROOT + "/data/name_cribs.json"))
M = {p[1].lower() for k, v in N.items() if k.startswith("KN |") for p in v["pairs"]}
LAW = {t.text.lower().replace("₂", "2").replace("₃", "3") for d in aegean.load("lineara") for t in d.tokens if t.kind.value == "word"}
ok = lambda w: "-" in w and not re.search(r"[\[\]?⟦⟧•̣]", w)
SP = collections.defaultdict(list)
for d in aegean.load("damos"):
    if not re.match(r"KN D[a-z] ", d.id): continue
    W = [t.text for t in d.tokens if t.kind.value == "word" and ok(t.text)]
    if not W: continue
    pl = [w for w in W[1:] if K.get(w) == "place"]
    if pl and K.get(W[0]) != "place": SP[W[0]].append(pl[0])
shep = sorted(SP); matched = [s for s in shep if s in M]
def stats(S):
    P = [p for s in S for p in SP[s]]
    c = collections.Counter(P); return (c.most_common(1)[0][1] / len(P) if P else 0, sum(p in LAW for p in P) / max(1, len(P)))
obs = stats(matched); null = np.array([stats(rng.sample(shep, len(matched))) for _ in range(NPERM)])
res = dict(shepherds=len(shep), matched=len(matched), matched_places={s: SP[s] for s in matched},
           concentration=dict(observed=round(obs[0], 3), null_mean=round(float(null[:, 0].mean()), 3), p=round(float(((null[:, 0] >= obs[0]).sum() + 1) / (NPERM + 1)), 4)),
           at_places_named_in_linear_a=dict(observed=round(obs[1], 3), null_mean=round(float(null[:, 1].mean()), 3), p=round(float(((null[:, 1] >= obs[1]).sum() + 1) / (NPERM + 1)), 4)))
print(json.dumps(res, ensure_ascii=False, indent=0))
json.dump(res, open(ROOT + "/data/minoan_shepherds.json", "w"), indent=1, ensure_ascii=False)
