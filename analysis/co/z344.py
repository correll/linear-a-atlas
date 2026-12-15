"""Z344 (key data/z344_key.json): Haghia Triada against Mycenaean scribes who wrote two or more kinds of document. Run in a
scratch copy with NORELIG=1. Writes data/z344_result.json. 'dry' prints only the sizes."""
import os, sys, re, json, random, collections, io, contextlib
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co"); sys.path.insert(0, ROOT + "/analysis/net")
with contextlib.redirect_stdout(io.StringIO()): import goods_by_hand as G, story_genres_lb as SLB
import aegean
NUM = re.compile(r"\d+[a-z]?"); N = 10000; g = G.g; T = sorted((t for t in g["LA"]["HT"] if t[2]), key=G.key); prof = g["profile"](T); whole = G.agree(T); r3 = lambda x: round(float(x), 4)
out = dict(test="Z344", samples=N, haghia_triada=dict(tablets=len(T), hands=len(prof), agreement=r3(whole)), archives={}, verdict={})
for site in ("PY", "KN"):
    kinds = collections.defaultdict(collections.Counter)
    for d in aegean.load("damos"):   # the same tablets as in Z343
        h = str(d.meta.scribe) if d.id[:2] == site and d.meta.scribe else ""; t = SLB.truth(d.id) if h else None
        if t and NUM.fullmatch(h) and any(x.kind.value in ("logogram", "word") for x in d.tokens): kinds[h][t] += 1
    mix = {h for h, c in kinds.items() if sum(v >= 2 for v in c.values()) >= 2}
    M = [t for t in g["tablets"]("damos", lambda d: d.id.startswith(site), lambda d: d.meta.scribe if d.meta.scribe in mix else None) if t[2]]
    c = collections.Counter(t[0] for t in M); hs = sorted((h for h in c if c[h] >= 2), key=lambda h: (-c[h], h)); n = len(hs); by = {h: sorted((t for t in M if t[0] == h), key=G.key) for h in hs}
    big = sorted(collections.Counter(t[0] for t in T).items(), key=lambda x: (-x[1], x[0]))[:n]; top = G.agree([t for t in T if t[0] in dict(big)])
    if "dry" in sys.argv: print(site, "mixed scribes", len(mix), "with goods", n, "tablets", sum(c[h] for h in hs), "places", prof[:n]); continue
    rng = random.Random("Z344 " + site); v = np.array([G.agree([t for k, h in zip(prof, hs) for t in rng.sample(by[h], min(k, len(by[h])))]) for _ in range(N)])
    out["archives"][site] = dict(scribes=n, tablets=sum(c[h] for h in hs), places=prof[:n], all_their_tablets=r3(G.agree([t for h in hs for t in by[h]])), mean=r3(v.mean()), p5=r3(np.percentile(v, 5)), p95=r3(np.percentile(v, 95)), haghia_triada_largest=r3(top), at_or_below_whole=int((v <= whole).sum()), at_or_below_largest=int((v <= top).sum()))
    out["verdict"][site] = "CONTRAST REMAINS" if max(whole, top) < np.percentile(v, 5) else "NOT SHOWN"; print(site, out["archives"][site], out["verdict"][site])
if "dry" not in sys.argv: json.dump(out, open(ROOT + "/data/z344_result.json", "w"), indent=1)
