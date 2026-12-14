"""Z283 (data/z283_key.json): fractions on people entries against goods entries, counted by tablet. PYTHONHASHSEED=0."""
import os, re, json, collections, aegean
from scipy.stats import fisher_exact, binomtest
ROOT = os.environ["ATLAS_ROOT"]; O = json.load(open(ROOT + "/data/objects.json")); TAB = {o["id"] for o in O if o.get("object") == "Tablet"}
def famof(t):
    return ("grain" if t.startswith("GRA") else "wine" if t.startswith("VIN") else "oil" if t.startswith("OLE") else "olives" if t.startswith("OLIV") else "figs" if t == "NI" else "cyperus" if t.startswith("CYP")
            else "people" if t.startswith("VIR") else None)
has = collections.defaultdict(lambda: collections.defaultdict(bool))   # tablet -> family -> any fraction
for d in aegean.load("lineara"):
    if d.id not in TAB: continue
    tab = re.sub(r"[a-e]$", "", d.id); cur = None; prev = None
    for t in d.tokens:
        k = t.kind.value
        if k == "logogram":
            f = famof(t.text); cur = f or cur
        elif k == "word": prev = t.text
        elif k == "numeral" and cur and prev not in ("KU-RO", "PO-TO-KU-RO"):
            has[tab][cur] = has[tab][cur] or not re.fullmatch(r"\d+", t.text)
cnt = {f: [sum(1 for t in has if f in has[t] and has[t][f]), sum(1 for t in has if f in has[t])] for f in ("people", "cyperus", "wine", "oil", "figs", "grain", "olives")}
res = dict(tablets_with_fraction_of_tablets={f: f"{a} of {b}" for f, (a, b) in cnt.items()}, P1={})
p0 = cnt["people"]
for g in ("cyperus", "wine", "oil", "figs"):
    a, b = cnt[g]; res["P1"][g] = round(float(fisher_exact([[p0[0], p0[1] - p0[0]], [a, b - a]], alternative="less").pvalue), 5)
res["P1"]["holds"] = all(v < 0.01 for v in res["P1"].values())
both = [t for t in has if "people" in has[t] and any(g in has[t] for g in ("cyperus", "wine", "oil", "figs"))]
gf = lambda t: any(has[t].get(g, False) for g in ("cyperus", "wine", "oil", "figs"))
n10 = sum(1 for t in both if gf(t) and not has[t]["people"]); n01 = sum(1 for t in both if has[t]["people"] and not gf(t))
res["P2"] = dict(tablets_with_both=len(both), goods_fraction_people_whole=n10, people_fraction_goods_whole=n01,
                 p=round(float(binomtest(n10, n10 + n01, 0.5, alternative="greater").pvalue), 4) if n10 + n01 else None)
res["P2"]["holds"] = bool(res["P2"]["p"] is not None and res["P2"]["p"] < 0.05)
_p = ROOT + "/data/z283_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1))
