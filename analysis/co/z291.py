"""Z291 (data/z291_key.json): Linear B gate, do word pairs keep their order across documents? PYTHONHASHSEED=0."""
import os, re, sys, json, random, collections, itertools, aegean
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
CL = {w: ("place" if k == "place" else "person" if k in ("person", "title", "function") else "other") for w, k in GOLD.items()}
ok_word = lambda t: t.kind.value == "word" and len(t.text.split("-")) >= 2 and not re.search(r"[\[\]?⌜⌝]", t.text)
def seqs(site, entries):
    D = {}
    for d in aegean.load("damos"):
        if d.id[:2] != site: continue
        toks = [t for t in d.tokens if t.kind.value != "separator"]; L = []
        for i, t in enumerate(toks):
            if not ok_word(t) or t.text in L: continue
            if entries and not (i + 1 < len(toks) and toks[i + 1].kind.value in ("numeral", "logogram")): continue
            L.append(t.text)
        if len(L) >= 2: D[d.id] = L
    return D
def run(D, seed, NP):
    pd = collections.defaultdict(list)
    for k, L in D.items():
        for x, y in itertools.combinations(sorted(L), 2): pd[(x, y)].append(k)
    pd = {p: v for p, v in pd.items() if len(v) >= 2}; docs = sorted({k for v in pd.values() for k in v})
    def stat(pos, by=False):
        ok = n = 0; cls = collections.Counter()
        for (x, y), ks in pd.items():
            s = [pos[k][x] < pos[k][y] for k in ks]; a = sum(s); m = len(s)
            for v in s:
                o = (a - v, m - 1 - (a - v))
                if o[0] == o[1]: continue
                h = (o[0] > o[1]) == v; ok += h; n += 1
                if by:
                    c = "-".join(sorted((CL.get(x, "?"), CL.get(y, "?")))); cls[(c, h)] += 1
        return (ok, n, cls) if by else (ok / n if n else 0.0)
    pos = {k: {w: i for i, w in enumerate(D[k])} for k in docs}; ok, n, cls = stat(pos, True); rng = random.Random(seed); null = []
    for _ in range(NP):
        P = {}
        for k in docs:
            L = D[k][:]; rng.shuffle(L); P[k] = {w: i for i, w in enumerate(L)}
        null.append(stat(P))
    r = ok / n if n else 0.0; out = dict(documents=len(docs), pairs=len(pd), agree=f"{ok} of {n}", share=round(r, 3), null_mean=round(sum(null) / NP, 3), null_95=round(sorted(null)[int(0.95 * NP)], 3),
                                         p=round((sum(x >= r for x in null) + 1) / (NP + 1), 4))
    out["by_class"] = {c: f"{cls[(c, True)]} of {cls[(c, True)] + cls[(c, False)]}" for c in sorted({c for c, _ in cls}) if "?" not in c}
    top = sorted(pd.items(), key=lambda kv: -len(kv[1]))[:8]; out["commonest_pairs"] = [[x, y, len(ks), sum(pos[k][x] < pos[k][y] for k in ks)] for (x, y), ks in top]
    return out
NP = int(os.environ.get("NPERM", 5000)); res = {}
for site in ("KN", "PY"):
    res[site] = dict(all_words=run(seqs(site, False), 291, NP), entries_only=run(seqs(site, True), 292, NP))
res["P1"] = dict(holds=all(res[s]["all_words"]["p"] < 0.01 for s in ("KN", "PY"))); res["P2"] = dict(holds=all(res[s]["entries_only"]["p"] < 0.05 for s in ("KN", "PY")))
_p = os.environ.get("OUT") or ROOT + "/data/z291_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
