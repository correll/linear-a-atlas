"""Z287 (data/z287_key.json): is the order of goods in Linear A accounts fixed across tablets, scribes, sites? PYTHONHASHSEED=0."""
import os, re, json, random, collections, itertools, aegean
from scipy.stats import binomtest
ROOT = os.environ["ATLAS_ROOT"]; FAMS = ["GRA", "OLE", "NI", "VIN", "CYP"]
base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
fam = lambda t: "GRA" if t.startswith("GRA") else "OLE" if t.startswith("OLE") else "NI" if t == "NI" else "VIN" if t.startswith("VIN") else "CYP" if t.startswith("CYP") else None
SKIP = {"KU-RO", "PO-TO-KU-RO", "KI-RO"}; per = collections.defaultdict(list); site = {}
for d in aegean.load("lineara"):
    toks = [t for t in d.tokens if t.kind.value != "separator"]; site[base(d.id)] = d.meta.site
    for i, t in enumerate(toks):
        if t.kind.value == "word" and len(t.text.split("-")) >= 2 and t.text not in SKIP and not re.search(r"[\[\]?]", t.text):
            L = []
            for u in toks[i + 1:]:
                if u.kind.value == "word": break
                if u.kind.value == "logogram" and fam(u.text) and fam(u.text) not in L: L.append(fam(u.text))
            if L: per[(base(d.id), t.text)].append(L)
T = collections.defaultdict(list)
for (tab, w), v in sorted(per.items()):
    L = max(v, key=len)
    if len(L) >= 2: T[tab].append(L)
hand = {}
for o in json.load(open(ROOT + "/data/objects.json")):
    if o.get("scribe"): hand[base(o["id"])] = o["scribe"]
tabs = sorted(T)
def learn(TT, train):
    cnt = collections.Counter()
    for t in train:
        for L in TT[t]:
            for x, y in itertools.combinations(L, 2): cnt[(x, y)] += 1
    return cnt
def score(TT, splits, detail=False):
    ok = tot = 0; rows = []
    for test, train in splits:
        cnt = learn(TT, train); freq = collections.Counter(g for t in train for g in {g for L in TT[t] for g in L})
        for t in test:
            for L in TT[t]:
                for x, y in itertools.combinations(L, 2):
                    if cnt[(x, y)] == cnt[(y, x)]: continue
                    h = cnt[(x, y)] > cnt[(y, x)]; ok += h; tot += 1
                    if detail and freq[x] != freq[y]: rows.append((h, freq[x] > freq[y]))
    return (ok, tot, rows) if detail else (ok, tot)
S_tab = [([t], [u for u in tabs if u != t]) for t in tabs]
hands = sorted({hand[t] for t in tabs if t in hand})
S_hand = [([t for t in tabs if hand.get(t) == h], [t for t in tabs if hand.get(t) != h]) for h in hands]
HT = [t for t in tabs if site[t] == "Haghia Triada"]; S_site = [([t for t in tabs if site[t] != "Haghia Triada"], HT)]
def shuffled(rng):
    N = {}
    for t in tabs:
        o = FAMS[:]; rng.shuffle(o); N[t] = [sorted(L, key=o.index) for L in T[t]]
    return N
obs = {k: score(T, S) for k, S in (("tablet", S_tab), ("scribe", S_hand), ("site", S_site))}
rng = random.Random(287); null = {k: [] for k in obs}; NP = int(os.environ.get("NPERM", 10000))
for _ in range(NP):
    N = shuffled(rng)
    for k, S in (("tablet", S_tab), ("scribe", S_hand), ("site", S_site)):
        a, b = score(N, S); null[k].append(a / b if b else 0.0)
res = dict(tablets=len(tabs), lists=sum(len(v) for v in T.values()), by_site=dict(collections.Counter(site[t] for t in tabs)), tablets_with_hand=sum(t in hand for t in tabs), hands=len(hands))
for k in obs:
    a, b = obs[k]; r = a / b if b else None
    res[k] = dict(agree=f"{a} of {b}", share=round(r, 3) if b else None, null_mean=round(sum(null[k]) / NP, 3), null_95=round(sorted(null[k])[int(0.95 * NP)], 3),
                  p=round((sum(x >= r for x in null[k]) + 1) / (NP + 1), 4) if b else None)
_, _, rows = score(T, S_tab, detail=True); dis = [h for h, c in rows if h != c]
res["rival"] = dict(pairs_with_both=len(rows), learned_right=sum(h for h, c in rows), commoner_first_right=sum(c for h, c in rows), disagree=len(dis), learned_right_when_disagree=sum(dis),
                    p=round(float(binomtest(sum(dis), len(dis), 0.5, alternative="greater").pvalue), 4) if dis else None)
cnt = learn(T, tabs); res["pair_counts"] = {f"{x}<{y}": [cnt[(x, y)], cnt[(y, x)]] for x, y in itertools.combinations(FAMS, 2)}
res["by_hand"] = {h: "%d of %d" % score(T, [s]) for h, s in zip(hands, S_hand)}
res["P1"] = dict(holds=res["tablet"]["p"] < 0.01); res["P2"] = dict(holds=(res["scribe"]["share"] or 0) >= 0.75 and res["scribe"]["p"] < 0.05)
b = obs["site"][1]; res["P3"] = dict(holds=(b >= 8 and obs["site"][0] / b >= 0.75) if b >= 8 else None); res["P4"] = dict(holds=bool(dis) and res["rival"]["p"] < 0.05)
_p = os.environ.get("OUT") or ROOT + "/data/z287_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
