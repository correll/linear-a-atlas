"""Power for recent findings ('where to dig'): how many new list entries outside Haghia Triada would show the
-RE/-RU name ending there, if it holds at the Haghia Triada rate (17% of persons vs 6% of other words)?
Persons are entered one per line in lists of about 5.4 names per tablet (76 names on 14 tablets). One-sided Fisher
test against the 689 other words; 2,000 simulations per size. Adds 'new_findings' to data/power.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random
from scipy.stats import fisher_exact
rng = random.Random(11)
P = json.load(open(ROOT + "/data/power.json"))
def power(n, p1=0.171, oth=689, oth_hit=41, sims=2000):
    hit = 0
    for _ in range(sims):
        k = sum(rng.random() < p1 for _ in range(n))
        if fisher_exact([[k, n - k], [oth_hit, oth - oth_hit]], alternative="greater")[1] < 0.05: hit += 1
    return hit / sims
curve = []
for n in (10, 20, 30, 40, 60, 80, 100, 150):
    curve.append(dict(persons=n, tablets=round(n / 5.4), power=power(n))); print(curve[-1])
need = next((c for c in curve if c["power"] >= 0.8), None)
P["new_findings"] = dict(nameendings_outside_HT=dict(note="Persons needed outside Haghia Triada to detect -RE/-RU at the Haghia Triada rate with 80% power (one-sided, p < 0.05). Today: 19 persons, 1 with -RE/-RU.",
                         curve=curve, needed=need))
json.dump(P, open(ROOT + "/data/power.json", "w"), indent=1, ensure_ascii=False)
