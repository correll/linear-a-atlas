"""P30 Z17 (pre-registered 13:25Z): how many of the 98 recurring unknown targets can a functional test settle?
For each test, the rate under the label (from Linear A's known words) vs the rate otherwise; a target is testable
when a one-sided binomial test at alpha 0.05 on its usable uses has 80%+ power.
  TOTAL: use is a sum of a run of 2+ earlier entries (Z9 detector); label rate = KU-RO's, other = all other recurring words.
  PERSON: the word is followed by the number 1 (unit entry), among its numbered uses; known persons vs known non-persons.
  MEASURED: a fraction follows, among numbered uses; known non-person, non-place words vs known persons.
Writes data/z17_power.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, collections
from scipy.stats import binom
sys.path.insert(0, ROOT + "/analysis/co")
src = open(ROOT + "/analysis/co/z9_subset_sums.py").read().split("rng = random.Random(9)")[0]; z9 = {}; exec(compile(src, "z9", "exec"), z9)
from crossword_data import load
U9 = [u for u in z9["uses"]("lineara", lambda d: True, z9["clean"]) if u["n_prev"] >= 2]
UC = load()["Linear A"]   # default features: index 2 number_1, 4 subunit; a numbered use has next_number or number_1/10plus/subunit
LEX = {e["word"]: e for e in json.load(open(ROOT + "/data/lexicon.json"))}
TG = json.load(open(ROOT + "/data/recurring_unknown_targets.json"))
known = {w: e["kind"] for w, e in LEX.items() if e["colour"] in ("green", "lightgreen") and e.get("kind")}
def power(n, p1, p0, a=.05):
    if n == 0: return 0.0
    k = next((k for k in range(n + 1) if binom.sf(k - 1, n, p0) <= a), None)
    return 0.0 if k is None else float(binom.sf(k - 1, n, p1))
out = {}
# TOTAL
ku = [u["hit"] for u in U9 if u["word"] in ("KU-RO", "PO-TO-KU-RO")]; ot = [u["hit"] for u in U9 if u["word"] not in ("KU-RO", "PO-TO-KU-RO")]
p1, p0 = sum(ku) / len(ku), sum(ot) / len(ot); n9 = collections.Counter(u["word"] for u in U9)
out["TOTAL"] = dict(p_label=round(p1, 3), p_other=round(p0, 3), testable=[w for w in TG if power(n9[w], p1, p0) >= .8], max_uses=max(n9[w] for w in TG))
# PERSON / MEASURED from numbered uses
numd = collections.defaultdict(list)
for w, d, f in UC:
    if f[0] or f[2] or f[3] or f[4]: numd[w].append(f)
def rate(ws, i): X = [f[i] for w in ws for f in numd[w]]; return sum(X) / max(len(X), 1), len(X)
P = [w for w in known if known[w] == "person"]; NP = [w for w in known if known[w] not in ("person", "place")]
pp, _ = rate(P, 2); pn, _ = rate(NP, 2)
out["PERSON (unit 1)"] = dict(p_label=round(pp, 3), p_other=round(pn, 3), testable=[w for w in TG if power(len(numd[w]), pp, pn) >= .8 or power(len(numd[w]), 1 - pp, 1 - pn) >= .8])
mp, _ = rate(NP, 4); mn, _ = rate(P, 4)
out["MEASURED (fraction)"] = dict(p_label=round(mp, 3), p_other=round(mn, 3), testable=[w for w in TG if power(len(numd[w]), mp, mn) >= .8])
out["numbered uses per target"] = dict(collections.Counter(min(len(numd[w]), 6) for w in TG))
allt = set().union(*[set(v["testable"]) for k, v in out.items() if isinstance(v, dict) and "testable" in v])
out["testable by any"] = sorted(allt); out["n_testable"] = len(allt)
json.dump(out, open(ROOT + "/data/z17_power.json", "w"), indent=1, ensure_ascii=False)
for k, v in out.items(): print(k, v if not isinstance(v, dict) or "testable" not in v else {**{x: v[x] for x in v if x != "testable"}, "n": len(v["testable"]), "words": v["testable"][:12]})
