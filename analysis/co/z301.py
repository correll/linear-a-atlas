"""Z301 (data/z301_key.json): scale of amounts by hand within one commodity class. PYTHONHASHSEED=0. Run with analysis/ on sys.path."""
import os, re, json, math, random, collections, aegean
ROOT = os.environ["ATLAS_ROOT"]; src = open(ROOT + "/analysis/co/z298.py").read(); g = {"__name__": "z"}; exec(compile(src[:src.index("LA = lists(")], "z298", "exec"), g)
entries = g["entries"]; rng = random.Random(301); N = 2000
COARSE = [("grain", ("GRA", "HORD", "FAR")), ("wine", ("VIN",)), ("oil", ("OLE",)), ("olives", ("OLIV",)), ("figs", ("NI",)), ("livestock", ("OVIS", "CAP", "SUS", "BOS", "EQU")), ("people", ("VIR", "MUL")),
          ("textiles", ("LANA", "TELA", "TUN")), ("metal", ("AES", "AUR")), ("spices", ("CYP", "AROM", "CROC")), ("vessels", ("VAS",))]
def cls(x):
    for name, pre in COARSE:
        if any(x.startswith(p) for p in pre): return name
def cells(corpus, keep, hand):
    C = collections.defaultdict(list); H = {}
    for d in aegean.load(corpus):
        if not keep(d): continue
        h = hand(d)
        if not h: continue
        tab = re.sub(r"[a-e]$", "", d.id.split("+")[0].strip()); H[tab] = h
        toks = [t for t in d.tokens if t.kind.value != "separator"]; cur = None; i = 0
        while i < len(toks):
            t = toks[i]
            if t.kind.value != "word":
                if t.kind.value == "logogram" and cls(t.text): cur = cls(t.text)
                i += 1; continue
            j = i + 1
            while j < len(toks) and toks[j].kind.value != "word": j += 1
            own = next((cls(b.text) for b in toks[i + 1:j] if b.kind.value == "logogram" and cls(b.text)), None); e = entries(toks[i:j], corpus)[0]; c = own or cur
            if own: cur = own
            if e is not None and e[2] > 0 and c: C[(tab, c)].append(math.log2(float(e[2])))
            i = j
    return [(H[tab], c, sum(v) / len(v)) for (tab, c), v in sorted(C.items())]
def stat(X):
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for h, c, v in X: by[c][h].append(v)
    ssb = sst = 0.0
    for c, hv in by.items():
        allv = [x for v in hv.values() for x in v]; m = sum(allv) / len(allv); sst += sum((x - m) ** 2 for x in allv); ssb += sum(len(v) * (sum(v) / len(v) - m) ** 2 for v in hv.values())
    return ssb / sst if sst else float("nan")
def test(X):
    n = collections.Counter((h, c) for h, c, _ in X); X = [x for x in X if n[(x[0], x[1])] >= 2]; nh = collections.defaultdict(set)
    for h, c, _ in X: nh[c].add(h)
    X = [x for x in X if len(nh[x[1]]) >= 2]
    if not X: return None
    o = stat(X); idx = collections.defaultdict(list)
    for i, x in enumerate(X): idx[x[1]].append(i)
    nu = []
    for _ in range(N):
        hs = [x[0] for x in X]
        for c, ii in idx.items():
            p = [hs[i] for i in ii]; rng.shuffle(p)
            for i, h in zip(ii, p): hs[i] = h
        nu.append(stat([(h, x[1], x[2]) for h, x in zip(hs, X)]))
    nu.sort()
    return dict(cells=len(X), hands=len({x[0] for x in X}), classes={c: len(ii) for c, ii in idx.items()}, eta2=round(o, 3), shuffled_mean=round(sum(nu) / N, 3), shuffled_95=round(nu[int(.95 * N)], 3), p=round((sum(x >= o for x in nu) + 1) / (N + 1), 4))
HT = cells("lineara", lambda d: d.id.startswith("HT") and re.match(r"^[A-Z]+\d", d.id), lambda d: d.meta.scribe)
res = dict(all_hands=test(HT), without_scribe_10=test([x for x in HT if x[0] != "HT Scribe 10"]))
for s in ("KN", "PY"): res[s] = test(cells("damos", lambda d, s=s: d.id.startswith(s), lambda d: (d.meta.scribe or "").replace("?", "").strip() or None))
res["P1"] = dict(holds=bool(res["all_hands"]) and res["all_hands"]["p"] < 0.05); res["P2"] = dict(holds=bool(res["without_scribe_10"]) and res["without_scribe_10"]["p"] < 0.05)
_p = os.environ.get("OUT") or ROOT + "/data/z301_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
