"""Abandoned as a test (see data/robustness.json): batch-robust check of the seal/mark findings ('sealmarks', 'nodulemarks'): Haghia Triada nodules were sealed in
batches, so runs of nodules with consecutive catalogue numbers, the same seal and the same mark are collapsed into one
batch before testing. Statistic: mutual information seal x mark over seals with 3+ batches; null: marks shuffled
among batches."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, json, re, collections, math, random
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
rng = random.Random(3)
O = json.load(open(ROOT + "/data/objects.json"))
SYL = re.compile(r"^(\*?\d+|[A-Z]{1,2}[₂₃]?)$")
rows = []
for o in O:
    if o["site"] != "Haghia Triada" or o.get("object") != "Nodule" or not o.get("seal"): continue
    r = (o.get("reading") or "").strip()
    if not SYL.match(r): continue
    m = re.match(r"HTWa(\d+)", o["id"])
    if m: rows.append((o["seal"], int(m.group(1)), r))
rows.sort()
batches = []
for s, n, r in rows:
    if batches and batches[-1][0] == s and batches[-1][2] == r and n - batches[-1][3] <= 2:
        batches[-1][3] = n; batches[-1][4] += 1
    else:
        batches.append([s, n, r, n, 1])
print(len(rows), "nodules ->", len(batches), "batches")
def mi(pairs):
    n = len(pairs); a = collections.Counter(x for x, _ in pairs); b = collections.Counter(y for _, y in pairs); j = collections.Counter(pairs)
    return sum(c / n * math.log(c * n / (a[x] * b[y])) for (x, y), c in j.items())
for label, P in (("nodules", [(s, r) for s, n, r in rows]), ("batches", [(b[0], b[2]) for b in batches])):
    cnt = collections.Counter(s for s, _ in P); P = [(s, r) for s, r in P if cnt[s] >= 3]
    obs = mi(P); ys = [r for _, r in P]; null = []
    for _ in range(2000):
        rng.shuffle(ys); null.append(mi([(s, y) for (s, _), y in zip(P, ys)]))
    p = (sum(x >= obs for x in null) + 1) / 2001
    print(label, len(P), round(obs, 3), round(max(null), 3), p)
    if label == "batches":
        v = "holds" if p < 0.01 else "weakens"
        for fid in ("sealmarks", "nodulemarks"):
            record(fid, "batches collapsed", v, f"{len(rows)} one-sign nodules collapse to {len(batches)} batches (consecutive numbers, same seal, same mark); seal-mark MI {obs:.2f} over {len(P)} batches against {max(null):.2f} at most in 2,000 shuffles (p {p:.4f})", "analysis/robust/rb_seals.py")
