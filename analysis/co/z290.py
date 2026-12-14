"""Z290 (data/z290_key.json): order of oil and cyperus variants within Linear A tablets. PYTHONHASHSEED=0."""
import os, re, json, random, collections, itertools, aegean
from scipy.stats import binomtest
ROOT = os.environ["ATLAS_ROOT"]; base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
tk = collections.defaultdict(list); site = {}
for d in aegean.load("lineara"): tk[base(d.id)] += list(d.tokens); site[base(d.id)] = d.meta.site
hand = {base(o["id"]): o["scribe"] for o in json.load(open(ROOT + "/data/objects.json")) if o.get("scribe")}
def lists(fam, keep=lambda t: True):
    T = {}
    for k, v in sorted(tk.items()):
        if not keep(k): continue
        L = []
        for t in v:
            x = re.sub(r"[\[\]?]", "", t.text)
            if t.kind.value == "logogram" and x.startswith(fam) and x not in L: L.append(x)
        if len(L) >= 2: T[k] = L
    return T
def learn(T, train):
    c = collections.Counter()
    for t in train:
        for x, y in itertools.combinations(T[t], 2): c[(x, y)] += 1
    return c
def score(T, splits, detail=False):
    ok = tot = 0; rows = []
    for test, train in splits:
        c = learn(T, train); fr = collections.Counter(g for t in train for g in T[t])
        for t in test:
            for x, y in itertools.combinations(T[t], 2):
                if c[(x, y)] == c[(y, x)]: continue
                h = c[(x, y)] > c[(y, x)]; ok += h; tot += 1
                if fr[x] != fr[y]: rows.append((h, fr[x] > fr[y]))
    return (ok, tot, rows) if detail else (ok, tot)
def test(T, splits, seed, NP=int(os.environ.get("NPERM", 10000))):
    a, b = score(T, splits)
    if not b: return dict(agree="0 of 0", share=None, p=None)
    rng = random.Random(seed); null = []
    for _ in range(NP):
        N = {t: random.Random(rng.random()).sample(L, len(L)) for t, L in T.items()}; x, y = score(N, splits); null.append(x / y if y else 0.0)
    r = a / b
    return dict(agree=f"{a} of {b}", share=round(r, 3), null_mean=round(sum(null) / NP, 3), null_95=round(sorted(null)[int(0.95 * NP)], 3), p=round((sum(x >= r for x in null) + 1) / (NP + 1), 4))
O = lists("OLE"); ko = sorted(O); S_tab = [([t], [u for u in ko if u != t]) for t in ko]; hs = sorted({hand[t] for t in ko if t in hand})
S_hand = [([t for t in ko if hand.get(t) == h], [t for t in ko if hand.get(t) != h]) for h in hs]
res = dict(oil=dict(tablets=len(O), by_site=dict(collections.Counter(site[t] for t in ko)), with_hand=sum(t in hand for t in ko), hands=len(hs), by_hand_tablets=dict(collections.Counter(hand[t] for t in ko if t in hand)),
                    tablet=test(O, S_tab, 290), scribe=test(O, S_hand, 291), lists={t: O[t] for t in ko}))
_, _, rows = score(O, S_tab, detail=True); dis = [h for h, c in rows if h != c]
res["oil"]["rival"] = dict(pairs=len(rows), learned_right=sum(h for h, c in rows), commoner_first_right=sum(c for h, c in rows), disagree=len(dis), learned_right_when_disagree=sum(dis),
                           p=round(float(binomtest(sum(dis), len(dis), 0.5, alternative="greater").pvalue), 4) if dis else None)
C = lists("CYP", keep=lambda k: site[k] == "Khania"); kc = sorted(C)
res["cyperus_khania"] = dict(tablets=len(C), tablet=test(C, [([t], [u for u in kc if u != t]) for t in kc], 292), lists={t: C[t] for t in kc})
res["P1"] = dict(holds=(res["oil"]["tablet"]["p"] or 1) < 0.01); s = res["oil"]["scribe"]; res["P2"] = dict(holds=bool(s["share"]) and s["share"] >= 0.75 and s["p"] < 0.05)
res["P3"] = dict(holds=(res["cyperus_khania"]["tablet"]["p"] or 1) < 0.05); res["P4"] = dict(holds=bool(dis) and res["oil"]["rival"]["p"] < 0.05)
_p = os.environ.get("OUT") or ROOT + "/data/z290_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
