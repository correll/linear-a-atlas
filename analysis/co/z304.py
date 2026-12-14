"""Z304 (data/z304_key.json): order of goods, learned sequence against 'larger amount first'. PYTHONHASHSEED=0. Run with analysis/ on sys.path."""
import os, re, json, collections, itertools, aegean
from fractions import Fraction
from scipy.stats import binomtest
ROOT = os.environ["ATLAS_ROOT"]; base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0]); SKIP = {"KU-RO", "PO-TO-KU-RO", "KI-RO"}
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉⁄", "01234567890123456789/")
def num(s):
    try: return Fraction(s.translate(SUP))
    except Exception: return None
def fam(t):
    t = t.upper()
    return "GRA" if t.startswith(("GRA", "HORD")) else "OLE" if t.startswith("OLE") else "NI" if t.split("+")[0] == "NI" else "VIN" if t.startswith("VIN") else "CYP" if t.startswith("CYP") else None
DRY = {"T": Fraction(1, 10), "V": Fraction(1, 60), "Z": Fraction(1, 240)}; LIQ = {"S": Fraction(1, 3), "V": Fraction(1, 18), "Z": Fraction(1, 72)}
def goods(toks, lb):
    """ordered [(family, amount)] for the first occurrence of each family in toks"""
    L = []; cur = None; f = Fraction(1); seen = set()
    for t in toks:
        k = t.kind.value
        if k == "logogram":
            x = fam(t.text)
            if x: cur = None if x in seen else [x, Fraction(0), False]; seen.add(x); f = Fraction(1); L += [cur] if cur else []; continue
            if lb and cur and t.text in ("T", "V", "Z", "S"): f = (LIQ if cur[0] in ("VIN", "OLE") else DRY).get(t.text, Fraction(0)); continue
            cur = None
        elif k == "numeral" and cur:
            v = num(t.text)
            if v is not None: cur[1] += v * f; cur[2] = True
        elif k == "word": cur = None
    return [(a, b) for a, b, ok in L if ok]
LA = collections.defaultdict(list); per = collections.defaultdict(list)
for d in aegean.load("lineara"):
    toks = [t for t in d.tokens if t.kind.value != "separator"]
    for i, t in enumerate(toks):
        if t.kind.value == "word" and len(t.text.split("-")) >= 2 and t.text not in SKIP and not re.search(r"[\[\]?]", t.text):
            j = i + 1
            while j < len(toks) and toks[j].kind.value != "word": j += 1
            L = goods(toks[i + 1:j], False)
            if len(L) >= 2: per[(base(d.id), t.text)].append(L)
for (tab, w), v in sorted(per.items()): LA[tab].append(max(v, key=len))
LB = collections.defaultdict(list)
for d in aegean.load("damos"):
    if d.id[:2] in ("KN", "PY"):
        L = goods([t for t in d.tokens if t.kind.value != "separator"], True)
        if len(L) >= 2: LB[d.id].append(L)
def run(D):
    tot = collections.Counter()
    for k, Ls in D.items():
        for L in Ls:
            for (x, _), (y, _) in itertools.combinations(L, 2): tot[(x, y)] += 1
    n = lr = sr = dis = dl = up = upl = 0
    for k, Ls in D.items():
        own = collections.Counter()
        for L in Ls:
            for (x, _), (y, _) in itertools.combinations(L, 2): own[(x, y)] += 1
        for L in Ls:
            for (x, ax), (y, ay) in itertools.combinations(L, 2):
                a = tot[(x, y)] - own[(x, y)]; b = tot[(y, x)] - own[(y, x)]
                if a == b or ax == ay: continue
                h = a > b; s = ax > ay; n += 1; lr += h; sr += s
                if h != s: dis += 1; dl += h
                if not s: up += 1; upl += h
    return dict(tablets=len(D), pairs=n, learned_right=lr, learned_share=round(lr / n, 3) if n else None, size_right=sr, size_share=round(sr / n, 3) if n else None, disagree=dis, learned_right_when_disagree=dl,
                p=round(float(binomtest(dl, dis, 0.5, alternative="greater").pvalue), 4) if dis else None, later_good_larger=up, learned_right_there=upl)
res = dict(linear_a=run(LA), linear_b=run(LB), KN=run({k: v for k, v in LB.items() if k.startswith("KN")}), PY=run({k: v for k, v in LB.items() if k.startswith("PY")}))
a, b = res["linear_a"], res["linear_b"]
res["P1"] = dict(testable=a["disagree"] >= 10, holds=a["disagree"] >= 10 and a["p"] < 0.05); res["P2"] = dict(holds=a["size_share"] is not None and a["size_share"] < 0.65); res["P3"] = dict(testable=b["disagree"] >= 10, holds=b["disagree"] >= 10 and b["p"] < 0.05)
_p = os.environ.get("OUT") or ROOT + "/data/z304_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
