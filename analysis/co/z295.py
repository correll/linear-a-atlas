"""Z295 (data/z295_key.json): amounts on Linear A faces sharing 3+ words. PYTHONHASHSEED=0."""
import os, re, json, random, runpy, collections, itertools, aegean
from fractions import Fraction
ROOT = os.environ["ATLAS_ROOT"]; SKIP = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}
FR = {"¹⁄₂": Fraction(1, 2), "¹⁄₄": Fraction(1, 4), "¹⁄₈": Fraction(1, 8), "³⁄₄": Fraction(3, 4), "¹⁄₃": Fraction(1, 3), "²⁄₃": Fraction(2, 3), "¹⁄₅": Fraction(1, 5), "¹⁄₆": Fraction(1, 6), "¹⁄₁₆": Fraction(1, 16), "³⁄₈": Fraction(3, 8)}
val = lambda s: Fraction(int(s)) if re.fullmatch(r"\d+", s) else FR.get(s)
okw = lambda t: t.kind.value == "word" and len(t.text.split("-")) >= 2 and t.text not in SKIP and not re.search(r"[\[\]?]", t.text)
D = {}
for d in aegean.load("lineara"):
    toks = [t for t in d.tokens if t.kind.value != "separator"]; cnt = collections.Counter(t.text for t in toks if t.kind.value == "word"); W = set(); A = {}
    for i, t in enumerate(toks):
        if not okw(t): continue
        W.add(t.text)
        if cnt[t.text] != 1: continue
        vs = []
        for u in toks[i + 1:]:
            if u.kind.value == "word": break
            if u.kind.value == "numeral": vs.append(val(u.text))
        if vs and None not in vs and sum(vs) > 0: A[t.text] = sum(vs)
    D[d.id] = (W, A)
P = {}
for a, b in itertools.combinations(sorted(D), 2):
    if len(D[a][0] & D[b][0]) >= 3:
        ws = sorted(set(D[a][1]) & set(D[b][1]))
        if len(ws) >= 2: P[(a, b)] = ws
def modal(x, y): return collections.Counter(u / v for u, v in zip(x, y)).most_common(1)[0]
data = [([D[a][1][w] for w in ws], [D[b][1][w] for w in ws]) for (a, b), ws in P.items()]; n = sum(len(x) for x, _ in data)
obs = sum(modal(x, y)[1] for x, y in data); eq = sum(sum(u == v for u, v in zip(x, y)) for x, y in data); rng = random.Random(295); NP = int(os.environ.get("NPERM", 10000)); nm = []; ne = []
for _ in range(NP):
    s = e = 0
    for x, y in data:
        z = y[:]; rng.shuffle(z); s += modal(x, z)[1]; e += sum(u == v for u, v in zip(x, z))
    nm.append(s); ne.append(e)
f = lambda q: str(q.numerator) if q.denominator == 1 else f"{float(q):g}"
res = dict(pairs=len(P), shared_amounts=n, at_modal_ratio=obs, share=round(obs / n, 3), null_mean=round(sum(nm) / NP / n, 3), null_95=round(sorted(nm)[int(0.95 * NP)] / n, 3), p=round((sum(v >= obs for v in nm) + 1) / (NP + 1), 4),
           identical=eq, identical_share=round(eq / n, 3), identical_null_mean=round(sum(ne) / NP / n, 3), p_identical=round((sum(v >= eq for v in ne) + 1) / (NP + 1), 4))
base = lambda k: re.sub(r"[a-e]$", "", k)
res["listing"] = [dict(pair=[a, b], same_tablet=base(a) == base(b), words=ws, a=[f(D[a][1][w]) for w in ws], b=[f(D[b][1][w]) for w in ws], modal_ratio=f(modal(*d)[0]), at_modal=modal(*d)[1]) for ((a, b), ws), d in zip(P.items(), data)]
res["rates"] = [r["pair"] for r in res["listing"] if not r["same_tablet"] and len(r["words"]) >= 3 and r["at_modal"] == len(r["words"]) and r["modal_ratio"] != "1"]
os.environ["OUT"] = os.environ.get("SCR", "/tmp") + "/z294_for_power.json"; os.environ["NPERM"] = "1"
g = runpy.run_path(ROOT + "/analysis/co/z294.py"); DB = {d.id: g["amounts"](d.tokens) for d in aegean.load("damos") if d.id[:2] == "PY"}; PB = g["parallels"](DB); kb = sorted(PB); r2 = random.Random(1); hit = 0; thr = sorted(nm)[int(0.95 * NP)] / n
for _ in range(2000):
    s = m = 0
    for (a, b) in r2.sample(kb, len(P)):
        ws = PB[(a, b)]; x = [DB[a][1][w] for w in ws]; y = [DB[b][1][w] for w in ws]; s += g["modal"](x, y)[1]; m += len(ws)
    hit += s / m > thr
res["power_pylos_same_number_of_pairs"] = round(hit / 2000, 3)
res["P1"] = dict(holds=res["p"] < 0.05); res["P2"] = dict(holds=res["p_identical"] < 0.05); res["P3"] = dict(holds=bool(res["rates"]))
_p = ROOT + "/data/z295_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
