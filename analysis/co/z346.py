"""Z346 (key data/z346_key.json): hands and goods on tablets with enough different signs to judge a hand by. Run in a scratch
copy. Writes data/z346_result.json. 'dry' prints only the sizes."""
import os, sys, re, json, random, collections, io, contextlib
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/net")
with contextlib.redirect_stdout(io.StringIO()): import goods_by_hand as G
import aegean
g = G.g; N = 10000; r3 = lambda x: round(float(x), 4); name = lambda i: re.sub(r"[a-e]$", "", i.split("+")[0].strip())
def signs(corpus):   # different syllabic signs on a tablet, both faces together
    S = collections.defaultdict(set)
    for d in aegean.load(corpus):
        for t in d.tokens:
            if t.kind.value == "word": S[name(d.id)] |= {x for x in (re.sub(r"[^A-Za-z0-9*₂₃]", "", s) for s in t.text.split("-")) if x}
    return S
SB, SA = signs("damos"), signs("lineara"); lbhand = lambda d: d.meta.scribe.replace("?", "").strip() or None
order = lambda T: sorted((t for t in T if t[2]), key=G.key)
HT = {k: order(g["tablets"]("lineara", lambda d: d.id.startswith("HT") and g["tab_kind"](d) and len(SA[name(d.id)]) >= k, lambda d: d.meta.scribe)) for k in (0, 10, 15, 20)}
prof = g["profile"](HT[0]); whole = G.agree(HT[0]); out = dict(test="Z346", samples=N, haghia_triada={}, archives={}, verdict={})
for k in (10, 15, 20): out["haghia_triada"][str(k)] = dict(tablets=len(HT[k]), hands=len({t[0] for t in HT[k]}), same_hand_pairs=sum(a[0] == b[0] for i, a in enumerate(HT[k]) for b in HT[k][:i]))   # pairs added after the first run, to show how little the value at 20 rests on
for site in ("PY", "KN"):
    out["archives"][site] = {}
    for k in (10, 15, 20):
        M = order(g["tablets"]("damos", lambda d: d.id.startswith(site) and len(SB[name(d.id)]) >= k, lbhand)); c = collections.Counter(t[0] for t in M)
        hs = sorted((h for h in c if c[h] >= 2), key=lambda h: (-c[h], h))[:len(prof)]; by = {h: [t for t in M if t[0] == h] for h in hs}; e = dict(tablets=len(M), scribes=len(hs), tablets_of_them=sum(c[h] for h in hs), largest=[c[h] for h in hs][:8])
        if "dry" in sys.argv: print(site, k, e); continue
        rng = random.Random(f"Z346 {site} {k}"); v = np.array([G.agree([t for p, h in zip(prof, hs) for t in rng.sample(by[h], min(p, len(by[h])))]) for _ in range(N)])
        e.update(all_their_tablets=r3(G.agree([t for h in hs for t in by[h]])), mean=r3(v.mean()), p5=r3(np.percentile(v, 5)), p95=r3(np.percentile(v, 95)), at_or_below_haghia_triada=int((v <= whole).sum())); out["archives"][site][str(k)] = e
if "dry" in sys.argv: print("HT", prof, out["haghia_triada"]); sys.exit()
out["haghia_triada"]["all"] = dict(tablets=len(HT[0]), agreement=r3(whole))
for k in (10, 15, 20): out["haghia_triada"][str(k)]["agreement"] = r3(G.agree(HT[k]))
K = json.load(open(ROOT + "/data/z346_key.json"))["signs"]
for site in ("PY", "KN"): out["verdict"][site] = "CONTRAST REMAINS" if max(whole, out["haghia_triada"][str(K)]["agreement"]) < out["archives"][site][str(K)]["p5"] else "NOT SHOWN"
out["signs"] = K; json.dump(out, open(ROOT + "/data/z346_result.json", "w"), indent=1); print(json.dumps(out))
