"""Z313 (key data/z313_key.json): word-level clue from the scribal hand and from the findspot, gated on Linear B.
A word gets the class that known words have on the other documents of the same hand (findspot). Writes data/z313_result.json."""
import os, sys, json, random, collections, re
import aegean
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
src = open(ROOT + "/analysis/list_calibration.py").read(); g = {"__name__": "x", "ROOT": ROOT, "__file__": ROOT + "/analysis/list_calibration.py"}
exec(src[:src.index("out = {")], g)
propagate, strength, GM = g["propagate"], g["strength"], g["GM"]
import unit_lists as U
keep = lambda i: i[:2] in ("KN", "PY"); il, _ = U.scan("damos", keep)
DOCS = []
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    ws = sorted({t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text)})
    DOCS.append(dict(id=d.id, site=d.id[:2], words=ws, hand=str(getattr(d.meta, "scribe", None) or "") or None, findspot=str(getattr(d.meta, "findspot", None) or "") or None))
def votes(docs, ctx, known, targets):
    byc = collections.defaultdict(list); dw = collections.defaultdict(set)
    for i, d in enumerate(docs):
        if ctx[i] is not None: byc[ctx[i]].append(i)
        for w in d["words"]: dw[w].add(i)
    kc = {}   # context -> {known word: set of docs}
    for c, idx in byc.items():
        m = collections.defaultdict(set)
        for i in idx:
            for w in docs[i]["words"]:
                if w in known: m[w].add(i)
        kc[c] = m
    out = {}
    for w in targets:
        D = dw.get(w, set()); C = sorted({ctx[i] for i in D if ctx[i] is not None}); v = collections.Counter()
        for c in C:
            for k, ds in kc[c].items():
                if k != w and ds - D: v[known[k]] += 1
        if v: out[w] = v
    return out
def score(V, sub=None):
    ws = [w for w in V if sub is None or w in sub]
    if not ws: return None, None, 0
    right = [strength(V[w])[0] == GM[w] for w in ws]; by = collections.defaultdict(list)
    for w, r in zip(ws, right): by[GM[w]].append(r)
    return sum(right) / len(ws), sum(sum(x) / len(x) for x in by.values()) / len(by), len(ws)
res = {}
for site in ("KN", "PY"):
    docs = [d for d in DOCS if d["site"] == site]; W = sorted({w for d in docs for w in d["words"] if w in GM}); res[site] = {}
    draws = []
    for s in range(30):
        known = {w: k for w, k in random.Random(s).sample(sorted(GM.items()), 42)}; near = propagate("damos", lambda i, site=site: i[:2] == site, known)
        tg = [w for w in W if w not in known]; new = {w for w in tg if not near.get(w) and w not in il}; draws.append((known, tg, new))
    for field in ("hand", "findspot"):
        ctx = [d[field] for d in docs]; have = [i for i, c in enumerate(ctx) if c is not None]
        def run(cx):
            a = [0, 0]; n = [0, 0]; ba = []; bn = []; bins = collections.defaultdict(lambda: [0, 0]); binsn = collections.defaultdict(lambda: [0, 0])
            for known, tg, new in draws:
                V = votes(docs, cx, known, tg)
                for w, v in V.items():
                    top, st = strength(v); ok = top == GM[w]; a[0] += ok; a[1] += 1; bins[st][0] += ok; bins[st][1] += 1
                    if w in new: n[0] += ok; n[1] += 1; binsn[st][0] += ok; binsn[st][1] += 1
                x = score(V); y = score(V, new)
                if x[1] is not None: ba.append(x[1])
                if y[1] is not None: bn.append(y[1])
            return dict(all=a[0] / max(a[1], 1), all_n=a[1], new=n[0] / max(n[1], 1), new_n=n[1], bal_all=sum(ba) / max(len(ba), 1), bal_new=sum(bn) / max(len(bn), 1),
                        bins={k: [v[0], v[1], round(v[0] / v[1], 3)] for k, v in sorted(bins.items())}, bins_new={k: [v[0], v[1], round(v[0] / v[1], 3)] for k, v in sorted(binsn.items())})
        obs = run(ctx); rng = random.Random(313); null = []
        for _ in range(200):
            lab = [ctx[i] for i in have]; rng.shuffle(lab); cx = list(ctx)
            for i, l in zip(have, lab): cx[i] = l
            r = run(cx); null.append((r["all"], r["new"], r["bal_all"], r["bal_new"]))
        p = lambda j, key: (sum(x[j] >= obs[key] for x in null) + 1) / 201
        base = collections.Counter(GM[w] for w in W).most_common(1)[0]
        o = dict(documents_with=len(have), targets_voted=obs["all_n"], share_right=round(obs["all"], 3), null_mean=round(sum(x[0] for x in null) / 200, 3), p=round(p(0, "all"), 4),
                 new_voted=obs["new_n"], new_share_right=round(obs["new"], 3), new_null_mean=round(sum(x[1] for x in null) / 200, 3), new_p=round(p(1, "new"), 4),
                 balanced=round(obs["bal_all"], 3), balanced_null=round(sum(x[2] for x in null) / 200, 3), balanced_p=round(p(2, "bal_all"), 4),
                 balanced_new=round(obs["bal_new"], 3), balanced_new_null=round(sum(x[3] for x in null) / 200, 3), balanced_new_p=round(p(3, "bal_new"), 4),
                 commonest_class=[base[0], round(base[1] / len(W), 3)], bins=obs["bins"], bins_new=obs["bins_new"])
        res[site][field] = o; print(site, field, {k: v for k, v in o.items() if not k.startswith("bins")}, flush=True)
out = dict(test="Z313", sites=res, passes={f: all(res[s][f]["p"] < 0.05 and res[s][f]["new_p"] < 0.05 for s in res) for f in ("hand", "findspot")})
print(out["passes"]); json.dump(out, open(ROOT + "/data/z313_result.json", "w"), indent=1)
