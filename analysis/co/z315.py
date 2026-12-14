"""Z315 (key data/z315_key.json): power of the Z314 negative. The Z314(a) test (leave-one-known-word-out hand vote and
findspot vote against shuffled hands / findspots) run on Linear B samples of Linear A's size. Writes data/z315_result.json."""
import os, sys, json, random, collections, re, statistics
import aegean
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
src = open(ROOT + "/analysis/list_calibration.py").read(); g = {"__name__": "x", "ROOT": ROOT, "__file__": ROOT + "/analysis/list_calibration.py"}
exec(src[:src.index("out = {")], g); GM = g["GM"]
LA = json.load(open(ROOT + "/data/z314_result.json"))["linear_a"]; NDOC = {f: LA[f]["documents_with"] for f in ("hand", "findspot")}; NKNOWN = 55
DRAWS = int(os.environ.get("Z315_DRAWS", 60)); SHUF = int(os.environ.get("Z315_SHUF", 100))
def top(c): return sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
DOCS = []
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    ws = sorted({t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text)})
    if ws: DOCS.append(dict(id=d.id, site=d.id[:2], words=ws, hand=str(getattr(d.meta, "scribe", None) or "") or None, findspot=str(getattr(d.meta, "findspot", None) or "") or None))
def loo(docs, ctx, known, dw):
    kc = collections.defaultdict(lambda: collections.defaultdict(set))  # context -> known word -> documents
    for i, d in enumerate(docs):
        for w in d["kw"]: kc[ctx[i]][w].add(i)
    r = n = 0
    for w in sorted(known):
        D = dw[w]; v = collections.Counter(); seen = set()
        for c in sorted({ctx[i] for i in D}):
            for k in sorted(kc[c]):
                if k != w and k not in seen and kc[c][k] - D: seen.add(k); v[known[k]] += 1
        if v: n += 1; r += top(v) == known[w]
    return r, n
res = {}
for site in ("KN", "PY"):
    res[site] = {}
    for field in ("hand", "findspot"):
        pool = [d for d in DOCS if d["site"] == site and d[field] is not None]; rows = []
        for j in range(DRAWS):
            rng = random.Random(315 + j); docs = rng.sample(pool, min(NDOC[field], len(pool)))
            keys = sorted({w for d in docs for w in d["words"] if w in GM}); ks = rng.sample(keys, min(NKNOWN, len(keys))); known = {w: GM[w] for w in ks}
            dw = collections.defaultdict(set)
            for i, d in enumerate(docs):
                d = docs[i] = dict(d, kw=[w for w in d["words"] if w in known])
                for w in d["kw"]: dw[w].add(i)
            ctx = [d[field] for d in docs]; r0, n0 = loo(docs, ctx, known, dw)
            if not n0: rows.append(dict(voted=0, share=None, null=None, p=1.0)); continue
            obs = r0 / n0; null = []
            for _ in range(SHUF):
                cx = list(ctx); rng.shuffle(cx); a, b = loo(docs, cx, known, dw); null.append(a / b if b else 0)
            rows.append(dict(voted=n0, share=round(obs, 3), null=round(sum(null) / len(null), 3), p=round((sum(x >= obs for x in null) + 1) / (SHUF + 1), 4)))
        ok = [r for r in rows if r["voted"]]
        res[site][field] = dict(documents_in_pool=len(pool), documents_sampled=min(NDOC[field], len(pool)), draws=DRAWS, power=round(sum(r["p"] < 0.05 for r in rows) / DRAWS, 3),
                                median_voted=statistics.median(r["voted"] for r in rows), median_share_right=round(statistics.median(r["share"] for r in ok), 3) if ok else None,
                                median_shuffled=round(statistics.median(r["null"] for r in ok), 3) if ok else None, rows=rows)
        print(site, field, {k: v for k, v in res[site][field].items() if k != "rows"}, flush=True)
verdict = {}
for field in ("hand", "findspot"):
    pw = [res[s][field]["power"] for s in res]; verdict[field] = "INFORMATIVE" if min(pw) >= 0.8 else "UNDERPOWERED" if max(pw) < 0.5 else "MIXED"
out = dict(test="Z315", linear_a_size=dict(documents=NDOC, known_words=NKNOWN, voted={f: LA[f]["anchors_voted"] for f in NDOC}), sites=res, verdict=verdict); print(verdict)
json.dump(out, open(os.environ.get("Z315_OUT", ROOT + "/data/z315_result.json"), "w"), indent=1)
