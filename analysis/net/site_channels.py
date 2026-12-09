"""Plan P7 / N2: site-to-site affinity from each evidence channel alone, against shuffles that keep every site's
number of documents of each support type (tablet, nodule, roundel, stone vessel ...). Channels:
  words   word types written at both sites (all kinds)
  names   word types the evidence store calls a person/name
  terms   other kinded word types (transaction, religious, place, other)
  signs   syllabic signs and logograms used at both sites, weighted by rarity (1/number of sites using the sign)
  goods   cosine of commodity profiles (logogram heads on documents)
  seals   seals or rings whose impressions occur at both sites (data/seals.json) - fixed, not shuffled
  arch    overlap of production evidence in the site archaeology (data/site_context.json) - fixed
Env: CORPUS=lineara|damos, MIN_DOCS, NPERM, OUT. Writes data/site_channels[_lb].json."""
import os, sys, json, math, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import aegean
sys.path.insert(0, ROOT + "/analysis"); from support import support as SUPPORT
N = int(os.environ.get("NPERM", 10000)); rng = np.random.default_rng(7)
CORPUS = os.environ.get("CORPUS", "lineara"); MIN = int(os.environ.get("MIN_DOCS", 3))
LB_SITES = {"KN": ("Knossos", 35.298, 25.163), "KH": ("Khania", 35.517, 24.020), "PY": ("Pylos", 37.028, 21.695),
            "TH": ("Thebes", 38.320, 23.319), "MY": ("Mycenae", 37.731, 22.756), "TI": ("Tiryns", 37.600, 22.800)}
if CORPUS == "lineara":
    SITES = {s["site"]: (s["lat"], s["lon"]) for s in json.load(open(ROOT + "/data/sites.json")) if s.get("region") == "Crete"}
    ev = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
    KIND = {w: v.get("kind") for w, v in ev.items()}
else:
    SITES = {v[0]: v[1:] for v in LB_SITES.values()}
    sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
    KIND = dict(SERIES_GOLD); KIND.update(GOLD)
def km(a, b):
    (la, lo), (lb, lob) = SITES[a], SITES[b]; p = math.pi / 180
    x = math.sin((lb - la) * p / 2) ** 2 + math.cos(la * p) * math.cos(lb * p) * math.sin((lob - lo) * p / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(x))
def clean(x): return x and "[" not in x and "]" not in x and "?" not in x
docs = []
for d in aegean.load(CORPUS):
    s = d.meta.site if CORPUS == "lineara" else LB_SITES.get(d.id[:2], (None,))[0]
    if CORPUS != "lineara" and os.environ.get("LB_DEPOSITS"):
        fs = (d.meta.findspot or "").split(",")[-1].strip(); fs = fs.split(" — ")[0].split(":")[0].strip()
        s = (d.id[:2] + " " + fs) if d.id[:2] in ("KN", "PY") and fs else None
        if s and s not in SITES: SITES[s] = LB_SITES[d.id[:2]][1:]
    if s not in SITES: continue
    words = {t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text and clean(t.text)}
    signs = set()
    for t in d.tokens:
        if t.kind.value == "word": signs |= {x for x in t.text.split("-") if clean(x)}
        if t.kind.value == "logogram" and clean(t.text): signs.add(t.text)
    goods = collections.Counter(t.text.split("+")[0] for t in d.tokens if t.kind.value == "logogram" and t.text.split("+")[0].isupper() and len(t.text.split("+")[0]) >= 3)
    sup = (SUPPORT(d) or "").lower() if CORPUS == "lineara" else (d.id.split()[1][:1] if len(d.id.split()) > 1 else "?")   # LB: series letter
    if os.environ.get("TABLETS_ONLY") and not ("tablet" in sup or "lames" in sup or "bar" in sup or CORPUS != "lineara"): continue
    words -= set(os.environ.get("DROP", "").split(","))
    if words: docs.append(dict(site=s, support=sup, words=words, signs=signs, goods=goods))
wd = collections.Counter(d["site"] for d in docs)
SEL = sorted(s for s, n in wd.items() if n >= MIN); docs = [d for d in docs if d["site"] in SEL]
print("sites:", [(s, wd[s]) for s in SEL], "docs", len(docs))
def mat(key, vocab=None):
    V = sorted({x for d in docs for x in d[key]}) if vocab is None else vocab; ix = {v: i for i, v in enumerate(V)}
    X = np.zeros((len(docs), len(V)), dtype=np.float32)
    for i, d in enumerate(docs):
        for x in d[key]: X[i, ix[x]] = d[key][x] if isinstance(d[key], collections.Counter) else 1
    return V, X
WV, XW = mat("words"); SV, XS = mat("signs"); GV, XG = mat("goods")
isname = np.array([KIND.get(w) in ("person", "name") for w in WV]); isterm = np.array([KIND.get(w) not in (None, "person", "name") for w in WV])
site_ix = {s: i for i, s in enumerate(SEL)}
lab0 = np.array([site_ix[d["site"]] for d in docs])
iu = np.triu_indices(len(SEL), 1)
def stats(lab):
    M = np.zeros((len(SEL), len(docs)), dtype=np.float32); M[lab, np.arange(len(docs))] = 1
    PW = (M @ XW > 0).astype(np.float32); PS = (M @ XS > 0).astype(np.float32); G = M @ XG
    out = {"words": (PW @ PW.T)[iu], "names": (PW[:, isname] @ PW[:, isname].T)[iu], "terms": (PW[:, isterm] @ PW[:, isterm].T)[iu]}
    ns = PS.sum(0); ns[ns == 0] = 1; out["signs"] = ((PS / ns) @ PS.T)[iu]
    nrm = np.linalg.norm(G, axis=1); nrm[nrm == 0] = np.nan; out["goods"] = ((G @ G.T) / np.outer(nrm, nrm))[iu]
    return out
obs = stats(lab0)
groups = collections.defaultdict(list)
for i, d in enumerate(docs): groups[d["support"]].append(i)
groups = [np.array(v) for v in groups.values()]
acc = {c: [] for c in obs}
for r in range(N):
    lab = lab0.copy()
    for g in groups: lab[g] = lab0[rng.permutation(g)]
    st = stats(lab)
    for c in st: acc[c].append(st[c])
res = {}; glob = {}
pairs = [(SEL[i], SEL[j]) for i, j in zip(*iu)]
for c in obs:
    A = np.array(acc[c]); m = np.nanmean(A, 0); sd = np.nanstd(A, 0); sd[sd == 0] = 1e-9
    ph = (1 + np.nansum(A >= obs[c] - 1e-9, 0)) / (1 + N); pl = (1 + np.nansum(A <= obs[c] + 1e-9, 0)) / (1 + N)
    Z = (A - m) / sd; zo = (obs[c] - m) / sd
    if np.isfinite(zo).any():
        mx = np.nanmax(np.where(np.isfinite(Z), Z, -np.inf), 1); top = int(np.nanargmax(np.where(np.isfinite(zo), zo, -np.inf)))
        glob[c] = dict(top_pair=list(pairs[top]), top_z=round(float(zo[top]), 2), p_any_pair_this_high=round(float((1 + (mx >= zo[top] - 1e-9).sum()) / (1 + N)), 5))
    res[c] = [dict(a=a, b=b, km=round(km(a, b)), obs=round(float(o), 3), null=round(float(mm), 3), z=None if o != o else round(float((o - mm) / s), 2), p_high=round(float(h), 5), p_low=round(float(l), 5))
              for (a, b), o, mm, s, h, l in zip(pairs, obs[c], m, sd, ph, pl)]
if CORPUS == "lineara":
    sl = collections.Counter()
    for s in json.load(open(ROOT + "/data/seals.json")):
        ss = sorted({x.split("(")[0].strip() for x in s["sites"].split(";")} & set(SEL))
        for i, a in enumerate(ss):
            for b in ss[i + 1:]: sl[(a, b)] += 1
    res["seals"] = [dict(a=a, b=b, km=round(km(a, b)), obs=sl[(a, b)]) for a, b in pairs]
    ctx = json.load(open(ROOT + "/data/site_context.json"))
    def prod(s): return set(ctx.get(s, {}).get("production", []))
    res["arch"] = [dict(a=a, b=b, km=round(km(a, b)), obs=round(len(prod(a) & prod(b)) / len(prod(a) | prod(b)), 3) if prod(a) | prod(b) else None) for a, b in pairs]
out = dict(corpus=CORPUS, sites={s: dict(docs_with_words=wd[s], lat=SITES[s][0], lon=SITES[s][1]) for s in SEL},
           permutations=N, global_max_test=glob, null="documents' site labels shuffled within support type (Linear B: within series letter)", channels=res)
OUT = os.environ.get("OUT") or ROOT + "/data/site_channels" + ("" if CORPUS == "lineara" else "_lb") + ".json"
json.dump(out, open(OUT, "w"), indent=1, ensure_ascii=False)
print("global:", glob)
for c in res:
    rows = [r for r in res[c] if r.get("z") is not None] if "z" in res[c][0] else []
    if rows: print(c, [(r["a"][:7], r["b"][:7], r["km"], r["obs"], r["z"], r["p_high"]) for r in sorted(rows, key=lambda r: -r["z"])[:5]])
