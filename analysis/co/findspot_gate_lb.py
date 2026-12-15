"""Plan P14 I5: Linear B gate for findspot priors. Pylos and Knossos tablets carry findspots (room or deposit) in DAMOS.
Question: does knowing a document's findspot improve recovery of its TRUE series genre beyond its signature genre
(co/story_genres_lb.py)? Leave-one-out: predict the true genre as the commonest true genre among OTHER documents with
the same signature genre (baseline) or with the same signature genre AND findspot (findspot prior; back off to the
baseline when the findspot has fewer than MINF other documents with that signature). Reported: accuracy of both, the
gain, and its spread over 1,000 bootstrap resamples of findspots. Writes data/findspot_gate_lb.json.
The interval written here is too high: findspots drawn twice give each tablet a copy of itself to be predicted from. Use data/z342_result.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys, io, contextlib
sys.path.insert(0, ROOT + "/analysis/co")
with contextlib.redirect_stdout(io.StringIO()): import story_genres_lb as SLB
import aegean
MINF = int(_os.environ.get("MINF", 3)); rng = random.Random(7)
def room(f):
    if not f: return None
    m = re.match(r"(PY|KN),?\s*([^—\-]+)", f); return (m.group(1) + " " + m.group(2).strip().rstrip(",")) if m else None
rows = []
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    t = SLB.truth(d.id); r = room(getattr(d.meta, "findspot", None))
    if not t or not r or not any(x.kind.value in ("logogram", "word") for x in d.tokens): continue
    rows.append((d.id[:2], r, SLB.guess(d), t))
def evaluate(rows):
    bs = collections.defaultdict(collections.Counter); br = collections.defaultdict(collections.Counter)
    for _, r, g, t in rows: bs[g][t] += 1; br[(r, g)][t] += 1
    a0 = a1 = 0
    for _, r, g, t in rows:
        c0 = bs[g].copy(); c0[t] -= 1; c1 = br[(r, g)].copy(); c1[t] -= 1
        p0 = max(c0, key=c0.get); a0 += p0 == t
        p1 = max(c1, key=c1.get) if sum(c1.values()) >= MINF else p0; a1 += p1 == t
    return a0 / len(rows), a1 / len(rows)
out = {}
for site in ("PY", "KN"):
    R = [x for x in rows if x[0] == site]; b, f = evaluate(R); rooms = sorted({x[1] for x in R}); gains = []
    for _ in range(1000):
        pick = [rng.choice(rooms) for _ in rooms]; S = [x for rm in pick for x in R if x[1] == rm]
        if S: bb, ff = evaluate(S); gains.append(ff - bb)
    gains.sort()
    out[site] = dict(documents=len(R), findspots=len(rooms), baseline_accuracy=round(b, 3), findspot_accuracy=round(f, 3), gain=round(f - b, 3),
                     gain_ci95=[round(gains[25], 3), round(gains[974], 3)])
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/findspot_gate_lb.json", "w"), indent=1)
