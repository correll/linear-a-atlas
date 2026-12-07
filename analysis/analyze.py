"""Build the geographic + semantic dataset for the Linear A explorer.

Outputs (in this folder):
  docs.json        one row per inscription: site, coords, object, period, scribe, text, 2-D semantic coords, cluster
  sites.json       one row per findspot: counts by object group, coords
  edges.json       site pairs sharing words (>=2 signs), with the shared words
  words.json       every word: where it occurs
  tests.json       hypothesis tests (toponym permutation test, locality of vocabulary)
"""
import json, random, collections, math, re
import numpy as np
import aegean
from sites import SITES
REF = dict(SITES); REF["Sybrita (Thronos Kefala)"] = (35.2550, 24.6370, "site", "Crete")

random.seed(7); np.random.seed(7)
docs = list(aegean.load("lineara"))

GROUP = {
    "Tablet": "Administrative clay", "Lames (short thin tablet)": "Administrative clay",
    "3-sided bar": "Administrative clay", "4-sided bar": "Administrative clay", "Label": "Administrative clay",
    "Nodule": "Sealing devices", "Roundel": "Sealing devices", "Sealing": "Sealing devices",
    "Stone vessel": "Religious / votive", "Stone object": "Religious / votive", "Metal object": "Religious / votive",
    "Architecture": "Religious / votive", "Triton": "Religious / votive", "ivory object": "Religious / votive",
    "Clay vessel": "Pottery & graffiti", "clay vessel": "Pottery & graffiti", "Inked inscription": "Pottery & graffiti",
    "Graffito": "Pottery & graffiti", "Loom weight": "Pottery & graffiti",
}

def km(a, b):
    la1, lo1 = map(math.radians, a); la2, lo2 = map(math.radians, b)
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 6371*2*math.asin(math.sqrt(h))

# ---------- per-document rows ----------
rows, feats = [], []
for d in docs:
    m = d.meta
    sup = m.support
    # pyaegean labels the Zakros tablets (GORILA ZA 1-33, no W/Z series letter) as stone vessels
    if re.fullmatch(r"ZA\d+[a-z]*", d.id) and sup == "Stone vessel":
        sup = "Tablet"
    site = m.site or "Unknown"
    lat, lon, prec, region = SITES.get(site, (None, None, "none", "Unknown"))
    words = [w.text for w in d.words if len(w.signs) >= 2]
    logos = [t.text for t in d.logograms]
    bigr = [f"{w.signs[i]}~{w.signs[i+1]}" for w in d.words for i in range(len(w.signs)-1)]
    f = [f"w:{w}" for w in words] + [f"l:{l}" for l in logos] + [f"b:{b}" for b in bigr]
    feats.append(f)
    rows.append(dict(
        id=d.id, site=site, lat=lat, lon=lon, precision=prec, region=region,
        object=sup, group=GROUP.get(sup, "Other"), period=m.period or "",
        scribe=m.scribe or "", findspot=m.findspot or "",
        words=words, logograms=logos, numerals=len(d.numerals),
        reading=" ".join(t for t in (d.translations or []) if t.strip()),
    ))

# ---------- semantic projection ----------
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.manifold import TSNE
from sklearn.cluster import KMeans

has = [i for i, f in enumerate(feats) if f]
vec = TfidfVectorizer(analyzer=lambda x: x, min_df=1, sublinear_tf=True)
X = vec.fit_transform([feats[i] for i in has])
k = min(50, X.shape[1]-1)
Z = TruncatedSVD(n_components=k, random_state=7).fit_transform(X)
Zn = Z / (np.linalg.norm(Z, axis=1, keepdims=True) + 1e-9)
P = TSNE(n_components=2, metric="cosine", perplexity=30, init="pca", random_state=7).fit_transform(Zn)
P = (P - P.min(0)) / (P.max(0) - P.min(0))
K = 14
lab = KMeans(n_clusters=K, n_init=10, random_state=7).fit_predict(Zn)

# describe clusters by their most distinctive features
cl_terms = {}
names = np.array(vec.get_feature_names_out())
for c in range(K):
    idx = np.where(lab == c)[0]
    mean = np.asarray(X[idx].mean(0)).ravel()
    top = [n for n in names[np.argsort(-mean)][:40] if not n.startswith("b:")][:5]
    groups = collections.Counter(rows[has[i]]["group"] for i in idx).most_common(1)[0][0]
    sites_ = collections.Counter(rows[has[i]]["site"] for i in idx)
    cl_terms[c] = dict(cluster=c, size=int(len(idx)), terms=[t[2:] for t in top], main_group=groups,
                       n_sites=len(sites_), top_sites=[s for s, _ in sites_.most_common(4)])
for j, i in enumerate(has):
    rows[i]["x"] = round(float(P[j, 0]), 4); rows[i]["y"] = round(float(P[j, 1]), 4)
    rows[i]["cluster"] = int(lab[j])
for r in rows:
    r.setdefault("x", None); r.setdefault("y", None); r.setdefault("cluster", -1)

# ---------- sites ----------
by_site = collections.defaultdict(list)
for r in rows: by_site[r["site"]].append(r)
site_rows = []
for s, rs in by_site.items():
    lat, lon, prec, region = SITES.get(s, (None, None, "none", "Unknown"))
    g = collections.Counter(r["group"] for r in rs)
    site_rows.append(dict(site=s, lat=lat, lon=lon, precision=prec, region=region, n=len(rs),
                          n_words=len({w for r in rs for w in r["words"]}), **{k: g.get(k, 0) for k in
                          ["Administrative clay", "Sealing devices", "Religious / votive", "Pottery & graffiti", "Other"]}))
site_rows.sort(key=lambda x: -x["n"])

# ---------- word index + site network ----------
wocc = collections.defaultdict(list)
for r in rows:
    for w in set(r["words"]): wocc[w].append(r["id"])
id2 = {r["id"]: r for r in rows}
words_out = []
for w, ids in wocc.items():
    ss = collections.Counter(id2[i]["site"] for i in ids)
    gs = collections.Counter(id2[i]["group"] for i in ids)
    words_out.append(dict(word=w, n_docs=len(ids), n_sites=len(ss), sites=dict(ss), groups=dict(gs), docs=ids))
words_out.sort(key=lambda x: (-x["n_sites"], -x["n_docs"]))

pair = collections.defaultdict(set)
for w in words_out:
    ss = sorted(s for s in w["sites"] if s != "Unknown" and s != "Crete")
    for i in range(len(ss)):
        for j in range(i+1, len(ss)):
            pair[(ss[i], ss[j])].add(w["word"])
vocab = {s: {w for r in rs for w in r["words"]} for s, rs in by_site.items()}
edges = []
for (a, b), ws in pair.items():
    jac = len(ws) / len(vocab[a] | vocab[b])
    edges.append(dict(a=a, b=b, shared=len(ws), jaccard=round(jac, 4), words=sorted(ws),
                      km=round(km(SITES[a][:2], SITES[b][:2])) if a in SITES and b in SITES else None))
edges.sort(key=lambda e: -e["shared"])

# ---------- test 1: Linear B toponyms read with Linear B values ----------
TOP = {"KO-NO-SO": "Knossos", "PA-I-TO": "Phaistos", "KU-DO-NI-JA": "Khania", "TU-RI-SO": "Tylissos",
       "A-MI-NI-SO": "Poros Herakleiou", "SU-KI-RI-TA": "Sybrita (Thronos Kefala)", "RU-KI-TO": None, "SE-TO-I-JA": "Sitia",
       "RA-TO": None, "U-TA-NO": None, "DA-WO": None, "E-KO-SO": None, "QA-MO": None, "WA-TO": None,
       "KU-TA-TO": None, "TU-NI-JA": None, "RI-JO-NO": None, "KA-U-DA": None, "PU-NA-SO": None, "DI-KA-TA": None}
top_sets = {tuple(t.split("-")) for t in TOP}
la_words = {tuple(w.split("-")) for w in wocc}
syll = sorted({s for w in la_words for s in w if not s.startswith("*") and "+" not in s})
def matches(mapping):
    out = set()
    for w in la_words:
        if all(s in mapping for s in w):
            t = tuple(mapping[s] for s in w)
            if t in top_sets: out.add("-".join(t))
    return out
real = matches({s: s for s in syll})
null = []
for _ in range(20000):
    perm = syll[:]; random.shuffle(perm)
    null.append(len(matches(dict(zip(syll, perm)))))
null = np.array(null)
p_val = float((null >= len(real)).mean())
real_detail = []
for t in sorted(real):
    for i in wocc[t]:
        r = id2[i]
        real_detail.append(dict(word=t, doc=i, site=r["site"], object=r["object"],
                                lb_place=TOP[t], km_to_lb_place=(round(km((r["lat"], r["lon"]), REF[TOP[t]][:2]))
                                                                 if TOP[t] and r["lat"] else None)))

# ---------- test 2: is vocabulary more local than chance, by object group? ----------
def concentration(rows_, shuffle=False):
    sites_ = [r["site"] for r in rows_]
    if shuffle: random.shuffle(sites_)
    occ = collections.defaultdict(set); cnt = collections.Counter()
    for r, s in zip(rows_, sites_):
        for w in set(r["words"]): occ[w].add(s); cnt[w] += 1
    rep = [w for w in cnt if cnt[w] >= 2]
    if not rep: return None, 0
    return float(np.mean([len(occ[w]) == 1 for w in rep])), len(rep)
locality = []
for g in ["Administrative clay", "Sealing devices", "Religious / votive", "Pottery & graffiti"]:
    rg = [r for r in rows if r["group"] == g and r["words"]]
    obs, n = concentration(rg)
    if obs is None: continue
    sims = [concentration(rg, True)[0] for _ in range(2000)]
    locality.append(dict(group=g, docs_with_words=len(rg), repeated_words=n,
                         observed_single_site=round(obs, 3), expected_if_random=round(float(np.mean(sims)), 3),
                         p_value=round(float(np.mean([s >= obs for s in sims])), 4)))

tests = dict(
    toponym=dict(real_matches=sorted(real), n_real=len(real), null_mean=round(float(null.mean()), 3),
                 null_p95=int(np.percentile(null, 95)), null_max=int(null.max()), permutations=len(null),
                 p_value=p_val, detail=real_detail, toponyms=TOP),
    locality=locality,
    clusters=[cl_terms[c] for c in range(K)],
)

json.dump(rows, open("docs.json", "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(site_rows, open("sites.json", "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(edges, open("edges.json", "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(words_out, open("words.json", "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(tests, open("tests.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in tests.items()}, ensure_ascii=False, indent=1)[:4500])
print("sites", len(site_rows), "edges", len(edges), "words", len(words_out), "embedded", len(has))
print("top edges", [(e["a"], e["b"], e["shared"], e["words"][:5]) for e in edges[:12]])
print("pan-site words", [(w["word"], w["n_sites"], w["n_docs"]) for w in words_out[:20]])
