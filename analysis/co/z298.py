"""Z298 (data/z298_key.json): are list entries in descending order of amount? Linear A and Linear B. PYTHONHASHSEED=0."""
import os, re, sys, json, random, collections, itertools, aegean
from fractions import Fraction
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
N = int(os.environ.get("NSH", 2000)); rng = random.Random(298)
TOT = {"lineara": {"KU-RO", "PO-TO-KU-RO", "KI-RO"}, "damos": {w for w, k in GOLD.items() if k == "transaction"}}
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉⁄", "01234567890123456789/")
def num(s):
    try: return Fraction(s.translate(SUP))
    except Exception: return None
DRY = {"T": Fraction(1, 10), "V": Fraction(1, 60), "Z": Fraction(1, 240)}; LIQ = {"S": Fraction(1, 3), "V": Fraction(1, 18), "Z": Fraction(1, 72)}
def entries(tokens, corpus):
    """-> list of (word, commodity, amount) or None markers that break a list"""
    toks = [t for t in tokens if t.kind.value != "separator"]; out = []; i = 0
    while i < len(toks):
        t = toks[i]
        if t.kind.value != "word": out.append(None); i += 1; continue
        j = i + 1; body = []
        while j < len(toks) and toks[j].kind.value != "word": body.append(toks[j]); j += 1
        i = j
        if t.text in TOT[corpus] or re.search(r"[\[\]?]", t.text) or any(b.kind.value not in ("numeral", "logogram") for b in body): out.append(None); continue
        com = None; amt = Fraction(0); got = False; f = Fraction(1); simple = True
        for b in body:
            if b.kind.value == "logogram":
                x = b.text
                if corpus == "damos" and com is not None and x in ("T", "V", "Z", "S"):
                    f = (LIQ if com.startswith(("VIN", "OLE", "MEL")) else DRY).get(x, None)
                    if f is None: simple = False; break
                    continue
                if com is None and not got: com = x; continue
                break                                   # a second commodity: first one only
            else:
                v = num(b.text)
                if v is None:
                    if corpus == "lineara": continue    # fraction sign without an ordinary value
                    simple = False; break
                amt += v * f; got = True
        out.append((t.text, com, amt) if got and simple else None)
    return out
def lists(corpus, keep):
    L = []
    for d in aegean.load(corpus):
        if not keep(d): continue
        run = []
        for e in entries(d.tokens, corpus) + [None]:
            if e is not None and (not run or run[-1][1] == e[1]): run.append(e); continue
            if len(run) >= 3 and len({x[2] for x in run}) > 1: L.append((re.sub(r"[a-e]$", "", d.id.split("+")[0].strip()), [x[2] for x in run]))
            run = [e] if e is not None else []
    return L
def desc(L):
    c = n = 0
    for _, a in L:
        for i, j in itertools.combinations(range(len(a)), 2):
            if a[i] != a[j]: n += 1; c += a[i] > a[j]
    return c, n
def first(L): return sum(a[0] == max(a) for _, a in L)
def last(L): return sum(a[-1] == min(a) for _, a in L)
def test(L, n=N):
    c, m = desc(L); f = first(L); la = last(L); gc = gf = gl = lc = 0; nu = []
    for _ in range(n):
        P = [(k, rng.sample(a, len(a))) for k, a in L]; x = desc(P)[0]; nu.append(x); gc += x >= c; lc += x <= c; gf += first(P) >= f; gl += last(P) >= la
    nu.sort()
    return dict(lists=len(L), tablets=len({k for k, _ in L}), pairs=m, earlier_larger=c, share=round(c / m, 3) if m else None, null_95=round(nu[int(.95 * n)] / m, 3) if m else None, p=round((gc + 1) / (n + 1), 4), p_ascending=round((lc + 1) / (n + 1), 4),
                first_is_largest=f, first_share=round(f / len(L), 3) if L else None, p_first=round((gf + 1) / (n + 1), 4), last_is_smallest=la, p_last=round((gl + 1) / (n + 1), 4))
LA = lists("lineara", lambda d: re.match(r"^[A-Z]+\d", d.id) is not None); res = dict(linear_a=test(LA))
res["linear_a"]["haghia_triada"] = test([x for x in LA if x[0].startswith("HT")]); res["linear_a"]["other_sites"] = test([x for x in LA if not x[0].startswith("HT")])
res["linear_a"]["lengths"] = sorted((len(a) for _, a in LA), reverse=True)
for s in ("KN", "PY"):
    LBs = lists("damos", lambda d, s=s: d.id.startswith(s)); r = test(LBs); sig = 0; sh = []; k = 0
    for _ in range(200):
        M = []
        for _, a in LA:
            cand = [b for _, b in LBs if len(b) >= len(a)]
            if not cand: continue
            b = rng.choice(cand); o = rng.randrange(len(b) - len(a) + 1); w = b[o:o + len(a)]
            if len(set(w)) > 1: M.append(("x%d" % len(M), w))
        if not M: continue
        t = test(M, 200); k += 1; sig += t["p"] < 0.05; sh.append(t["share"])
    r["at_linear_a_lengths"] = dict(samples=k, share_mean=round(sum(sh) / len(sh), 3) if sh else None, significant=round(sig / k, 3) if k else None); res[s] = r
res["P1"] = dict(holds=any(res[s]["p"] < 0.05 for s in ("KN", "PY"))); res["P2"] = dict(holds=res["linear_a"]["p"] < 0.05); res["P3"] = dict(holds=res["linear_a"]["p_first"] < 0.05)
_p = os.environ.get("OUT") or ROOT + "/data/z298_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
