"""Count the people who release work on Aegean scripts on Zenodo, per month and by sign of AI use (data/aegean_releases.json).

Each person counts once per month, with the clearest sign of AI use in the works of that month.
Run: python analysis/aegean_releases.py"""
import collections, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = ("stated", "repository", "unclear")
R = json.load(open(ROOT + "/data/aegean_releases.json", encoding="utf-8"))["records"]
best = {}
for r in R:
    for p in r["people"]:
        k = (r["first"][:7], p)
        best[k] = min(best.get(k, 9), KINDS.index(r["ai"]))
C = collections.Counter((m, k) for (m, p), k in best.items())
print(len(R), "works;", ", ".join(f"{sum(r['ai'] == k for r in R)} {k}" for k in KINDS))
for y in ("2025", "2026"):
    print(y, len({p for r in R if r["first"][:4] == y for p in r["people"]}), "people")
print("month    people  " + "  ".join(KINDS))
for m in sorted({m for m, _ in C if m >= "2025"}):
    v = [C[m, k] for k in range(3)]
    print(f"{m}  {sum(v):6}  " + "  ".join(f"{x:{len(k)}}" for x, k in zip(v, KINDS)))
