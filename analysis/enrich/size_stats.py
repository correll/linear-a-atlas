"""Estimated physical size of drawn objects (GORILA vols I and III, ~61 px/cm) and tests: does size cluster by scribe, by site, and does it track content?"""
import json, re, collections, random, numpy as np
random.seed(5)
REPO = "/home/claude/dl/lineara/repo"
INS = dict((n, r) for n, r in json.load(open(f"{REPO}/items_analysis/inscriptions.json")))
SPR = json.load(open("enrich/sprites/index.json")); Y = json.load(open("enrich/younger.json"))
O = {o["id"]: o for o in json.load(open("out/objects.json"))}
PX = 60.9
size = {}
for n, r in INS.items():
    m = re.match(r"papers/GORILA-Vol(\d)\.pdf", r.get("imageRightsURL", ""))
    if m and m.group(1) in ("1", "3") and n in SPR and "drawing" in SPR[n]:
        d = SPR[n]["drawing"]; size[n] = {"h": round(d["h"] / PX, 1), "w": round(d["w"] / PX, 1), "vol": m.group(1)}
json.dump(size, open("enrich/size_est.json", "w"))
print("sizes:", len(size))
tabs = [n for n in size if n in O and O[n]["object"] == "Tablet"]
print("tablets with size:", len(tabs))
def base(n): return re.sub(r"[ab]$", "", n)
# one row per physical tablet (merge a/b faces)
T = {}
for n in tabs:
    b = base(n); s = size[n]
    T.setdefault(b, {"h": s["h"], "w": s["w"], "scribe": O[n]["scribe"], "site": O[n]["site"], "kuro": O[n]["kuro"], "nsign": 0, "lines": 0, "shape": Y.get(n, {}).get("shape", "")})
    T[b]["nsign"] += O[n]["n_signs"]; T[b]["h"] = max(T[b]["h"], s["h"]); T[b]["w"] = max(T[b]["w"], s["w"])
rows = list(T.values()); print("physical tablets:", len(rows), collections.Counter(r["site"] for r in rows).most_common(6))
def ratio_test(rows, key, feat, n=5000, minc=3):
    rr = [r for r in rows if r[key]]; c = collections.Counter(r[key] for r in rr); rr = [r for r in rr if c[r[key]] >= minc]
    X = np.array([feat(r) for r in rr]); g = [r[key] for r in rr]
    def within(gs):
        d = collections.defaultdict(list)
        for x, k in zip(X, gs): d[k].append(x)
        return np.mean([np.var(v, axis=0).sum() for v in d.values() for _ in v])
    obs = within(g); null = []
    for _ in range(n): gg = g[:]; random.shuffle(gg); null.append(within(gg))
    return {"group_by": key, "n": len(rr), "groups": len(set(g)), "within_var": round(float(obs), 3), "null_mean": round(float(np.mean(null)), 3), "null_min": round(float(np.min(null)), 3), "p": (1 + sum(v <= obs for v in null)) / (n + 1), "ratio": round(float(obs / np.mean(null)), 2)}
feat = lambda r: np.array([np.log(r["h"]), np.log(r["w"])])
res = []
for key in ["scribe", "site"]:
    for scope in ["all", "Haghia Triada"]:
        sub = [r for r in rows if scope == "all" or r["site"] == scope]
        if key == "site" and scope != "all": continue
        t = ratio_test(sub, key, feat); t["scope"] = scope; t["feature"] = "log height + log width"; res.append(t); print(t)
# shape (aspect) only, scribe
t = ratio_test([r for r in rows if r["site"] == "Haghia Triada"], "scribe", lambda r: np.array([np.log(r["h"] / r["w"])])); t["scope"] = "Haghia Triada"; t["feature"] = "aspect (height/width)"; res.append(t); print(t)
# signs per cm2: do larger tablets hold proportionally more text?
A = np.array([r["h"] * r["w"] for r in rows if r["nsign"] > 0]); S = np.array([r["nsign"] for r in rows if r["nsign"] > 0])
print("corr log area vs log signs", np.corrcoef(np.log(A), np.log(S))[0, 1].round(3), "n", len(A))
kh = [r for r in rows if r["kuro"]]; nk = [r for r in rows if not r["kuro"]]
print("KU-RO tablets median area", np.median([r["h"] * r["w"] for r in kh]), "others", np.median([r["h"] * r["w"] for r in nk]), len(kh))
# per scribe summary
summ = []
for s, g in collections.defaultdict(list, {k: [r for r in rows if r["scribe"] == k] for k in set(r["scribe"] for r in rows if r["scribe"])}).items():
    if len(g) < 3: continue
    summ.append({"scribe": s, "site": g[0]["site"], "tablets": len(g), "median_h_cm": float(np.median([r["h"] for r in g])), "median_w_cm": float(np.median([r["w"] for r in g])), "median_aspect": round(float(np.median([r["h"] / r["w"] for r in g])), 2), "page_share_pct": round(100 * np.mean([r["h"] > r["w"] for r in g]))})
summ.sort(key=lambda r: -r["tablets"])
for s in summ: print(s)
json.dump({"tests": res, "scribes": summ}, open("enrich/size_stats.json", "w"))
