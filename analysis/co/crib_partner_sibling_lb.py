"""Plan P23 R30 (pre-registered 06:30Z): do the Linear B partners of the Linear A name cribs (data/name_cribs.json,
partners with no class or class person) have final-sign siblings more often than other Linear B persons of the same
length at the same site? Siblings: another clean word of that site identical except the last sign. Persons: wide key.
One-sided (more), 10,000 draws of persons matched by site and length stratum. Also reported (R30b, descriptive): among
Linear A words, the sibling rate of words whose stem (all but the last sign) is also a Linear B word stem vs the rest,
by length; a crib search that allows the last sign to change can only find words with such stems.
Writes data/crib_partner_sibling_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from corpus_corrections import load_lineara
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def stem(w): return tuple(w.upper().split("-")[:-1])
def L(w): return min(len(w.split("-")), 4)
WS = {"KN": set(), "PY": set()}
for d in aegean.load("damos"):
    if d.id[:2] in WS:
        for t in d.tokens:
            if t.kind.value == "word" and clean(t.text): WS[d.id[:2]].add(t.text)
SIB = {s: (lambda c: {w: c[stem(w)] > 1 for w in WS[s]})(collections.Counter(stem(w) for w in WS[s])) for s in WS}
part = set()
for k, v in json.load(open(ROOT + "/data/name_cribs.json")).items():
    if isinstance(v, dict):
        s = k.split(" |")[0]
        for p in v.get("pairs", []):
            if (p[2] or "person") == "person":
                lb = next((w for w in WS.get(s, ()) if w.upper() == p[1].upper()), None)
                if lb: part.add((s, lb))
obs = sum(SIB[s][w] for s, w in part)
pool = collections.defaultdict(list)
for s in WS:
    for w in WS[s]:
        if GOLD.get(w) == "person" and (s, w) not in part: pool[(s, L(w))].append(w)
need = collections.Counter((s, L(w)) for s, w in part); rng = random.Random(30); ge = 0
for _ in range(10000):
    ge += sum(SIB[k[0]][x] for k, n in need.items() for x in rng.sample(pool[k], min(n, len(pool[k])))) >= obs
exp = sum(n * sum(SIB[k[0]][x] for x in pool[k]) / len(pool[k]) for k, n in need.items() if pool[k])
out = dict(partners=len(part), with_sibling=obs, expected_matched_persons=round(exp, 1), p_more=round((ge + 1) / 10001, 4))
LA = set()
for d in load_lineara():
    for t in d.tokens:
        if t.kind.value == "word" and clean(t.text): LA.add(t.text)
cLA = collections.Counter(stem(w) for w in LA); lbst = {stem(w) for s in WS for w in WS[s]}
r30b = {}
for l in (2, 3, 4):
    a = [w for w in LA if L(w) == l and stem(w) in lbst]; b = [w for w in LA if L(w) == l and stem(w) not in lbst]
    r30b[str(l)] = dict(stem_in_linear_b=len(a), sibling_rate=round(sum(cLA[stem(w)] > 1 for w in a) / max(1, len(a)), 3),
                        other=len(b), other_sibling_rate=round(sum(cLA[stem(w)] > 1 for w in b) / max(1, len(b)), 3))
out["R30b_linear_a_by_stem_in_linear_b"] = r30b
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/crib_partner_sibling_lb.json", "w"), indent=1)
