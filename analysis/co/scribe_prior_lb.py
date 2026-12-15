"""Plan P17 K1: the scribe as a genre prior on Linear B. Leave-one-out: the true series genre is predicted as the
commonest true genre among OTHER documents sharing (a) the signature genre; (b) signature + scribe; (c) signature +
findspot; (d) signature + scribe + findspot, each backing off to the coarser key when fewer than MINF other documents
share it. Bootstrap (1,000) over scribes for the gain of (b) over (a). Writes data/scribe_prior_lb.json.
The interval written here is too high: hands drawn twice give each tablet a copy of itself to be predicted from. Use data/z342_result.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys, io, contextlib
sys.path.insert(0, ROOT + "/analysis/co")
with contextlib.redirect_stdout(io.StringIO()): import story_genres_lb as SLB
import aegean
MINF = 3; rng = random.Random(41)
def room(f):
    if not f: return None
    m = re.match(r"(PY|KN),?\s*([^—\-]+)", f); return m.group(2).strip().rstrip(",") if m else None
rows = []
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    t = SLB.truth(d.id); sc = getattr(d.meta, "scribe", None)
    if not t or not sc or not any(x.kind.value in ("logogram", "word") for x in d.tokens): continue
    rows.append(dict(site=d.id[:2], truth=t, sig=SLB.guess(d), scribe=str(sc), room=room(getattr(d.meta, "findspot", None)) or "?"))
def loo(R, keys):
    tabs = [collections.defaultdict(collections.Counter) for _ in keys]
    for r in R:
        for tab, k in zip(tabs, keys): tab[tuple(r[x] for x in k)][r["truth"]] += 1
    hit = 0
    for r in R:
        pred = None
        for tab, k in zip(reversed(tabs), reversed(keys)):   # most specific key first
            c = tab[tuple(r[x] for x in k)].copy(); c[r["truth"]] -= 1
            if sum(c.values()) >= MINF: pred = max(c, key=c.get); break
        hit += pred == r["truth"]
    return hit / len(R)
MODELS = {"signature": [("sig",)], "+ scribe": [("sig",), ("sig", "scribe")], "+ findspot": [("sig",), ("sig", "room")], "+ scribe + findspot": [("sig",), ("sig", "room"), ("sig", "room", "scribe")]}
out = {}
for site in ("PY", "KN"):
    R = [r for r in rows if r["site"] == site]; res = {m: round(loo(R, k), 3) for m, k in MODELS.items()}
    hands = sorted({r["scribe"] for r in R}); gains = []
    for _ in range(1000):
        pick = [rng.choice(hands) for _ in hands]; Rb = [r for h in pick for r in R if r["scribe"] == h]
        gains.append(loo(Rb, MODELS["+ scribe"]) - loo(Rb, MODELS["signature"]))
    gains.sort()
    out[site] = dict(documents=len(R), scribes=len(hands), accuracy=res, scribe_gain=round(res["+ scribe"] - res["signature"], 3), scribe_gain_ci95=[round(gains[25], 3), round(gains[974], 3)])
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/scribe_prior_lb.json", "w"), indent=1)
