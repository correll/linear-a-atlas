"""Direction 1 + 2 (first pass): Minoan words preserved by other cultures, tested against Linear A.

A. Linear B at Knossos vs Pylos. If Knossos Linear B kept Minoan words (names, places), Linear A
   vocabulary should turn up there more often than at Pylos, *beyond* what shuffled sign values give
   (the shuffle keeps word shapes and corpus sizes, so it controls for size and syllable frequencies).
B. Ancient Cretan place names (Pleiades). Count Linear A words whose consonant skeleton, spelled the
   Linear B way, matches an ancient Cretan name; control = random relabelling of consonant classes.
   Then the map test: are look-alikes found closer to their namesake than other Linear A words are?
C. Egyptian evidence: Kom el-Hetan Cretan toponyms and the BM 5647 'names of Keftiu'.
D. Pre-Greek words tied to Crete (Hesychius 'Cretan' glosses, cult names) – listed, matched, and
   checked against what the Linear A word goes with.
"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, random, math, collections, unicodedata
import numpy as np
import aegean

rng = random.Random(11)
OUT = {}
SITES = {s["site"]: s for s in json.load(open(ROOT + "/data/sites.json"))}

def km(a, b):
    la1, lo1 = map(math.radians, a); la2, lo2 = map(math.radians, b)
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))

# ---------------- Linear A words with findspots ----------------
SUB = str.maketrans("", "", "₂₃₄")
la_docs = list(aegean.load("lineara"))
la_sites = collections.defaultdict(set)
la_docs_of = collections.defaultdict(set)
for d in la_docs:
    for w in d.words:
        s = w.signs
        if len(s) < 2 or any(x.startswith("*") or "+" in x for x in s):
            continue
        t = "-".join(s)
        la_sites[t].add(d.meta.site or "Unknown")
        la_docs_of[t].add(d.id)
LA = sorted(la_sites)
print("Linear A words:", len(LA))

# ---------------- A. Knossos vs Pylos ----------------
lb = list(aegean.load("damos"))
voc = {"KN": set(), "PY": set(), "TH": set(), "KH": set()}
for d in lb:
    p = d.id.split()[0]
    if p in voc:
        for w in d.words:
            voc[p].add(w.text.upper())
syll = sorted({s for w in LA for s in w.split("-")})
def overlap(mapping):
    c = collections.Counter()
    for w in LA:
        t = "-".join(mapping[s] for s in w.split("-"))
        for k, v in voc.items():
            if t in v:
                c[k] += 1
    return c
obs = overlap({s: s for s in syll})
null = []
for _ in range(2000):
    perm = syll[:]; rng.shuffle(perm)
    null.append(overlap(dict(zip(syll, perm))))
resA = {}
for k in voc:
    arr = np.array([n[k] for n in null])
    resA[k] = dict(vocab=len(voc[k]), observed=obs[k], shuffled_mean=round(float(arr.mean()), 2),
                   shuffled_max=int(arr.max()), ratio=round(obs[k] / max(arr.mean(), 0.01), 1),
                   p=round(float(((arr >= obs[k]).sum() + 1) / (len(arr) + 1)), 4))
# enrichment of Knossos over Pylos relative to the shuffle
ratio_obs = (obs["KN"] / len(voc["KN"])) / max(obs["PY"] / len(voc["PY"]), 1e-9)
ratio_null = [(n["KN"] / len(voc["KN"])) / max(n["PY"] / len(voc["PY"]), 1e-9) for n in null if n["PY"]]
kn_only = sorted(w for w in LA if w in voc["KN"] and w not in voc["PY"] and w not in voc["TH"])
OUT["linear_b_sites"] = dict(per_site=resA, kn_over_py_observed=round(ratio_obs, 2),
                             kn_over_py_shuffled_median=round(float(np.median(ratio_null)), 2),
                             p_kn_enriched=round(float((np.array(ratio_null) >= ratio_obs).mean()), 4),
                             words_only_at_knossos=kn_only)
print("A:", json.dumps(OUT["linear_b_sites"]["per_site"]), OUT["linear_b_sites"]["kn_over_py_observed"],
      OUT["linear_b_sites"]["kn_over_py_shuffled_median"], OUT["linear_b_sites"]["p_kn_enriched"])

# ---------------- skeletons ----------------
CL = {'P': 'P', 'B': 'P', 'F': 'P', 'T': 'T', 'D': 'T', 'K': 'K', 'Q': 'K', 'G': 'K', 'C': 'K', 'X': 'K', 'S': 'S', 'Z': 'S',
      'R': 'R', 'L': 'R', 'N': 'N', 'M': 'M'}
def la_skel(w):
    out = []
    for s in w.translate(SUB).split("-"):
        m = re.match(r"([A-Z]*?)([AEIOU]+)$", s)
        if not m:
            return None
        c = m.group(1)
        if c and c[0] in CL:
            out.append(CL[c[0]])
    return "".join(out)
def deaccent(s):
    return "".join(ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch) != "Mn")
GR = dict(zip("αβγδεζηθικλμνξοπρστυφχψωςϝ", ["a", "b", "g", "d", "e", "z", "e", "th", "i", "k", "l", "m", "n", "x", "o", "p", "r", "s", "t", "u", "ph", "kh", "ps", "o", "s", "w"]))
def latin(name):
    s = deaccent(name.lower())
    return "".join(GR.get(ch, ch) for ch in s)
STOP = set("ptkbdgq")
def gr_skels(name):
    """Possible Linear-B-style consonant skeletons of a Greek/Latin name."""
    s = latin(name)
    s = re.sub(r"[^a-z]", "", s)
    s = s.replace("ph", "P").replace("th", "T").replace("kh", "K").replace("ch", "K").replace("x", "ks").replace("ps", "ps").replace("qu", "k")
    s = re.sub(r"(.)\1", r"\1", s)                 # geminates
    s = re.sub(r"^h", "", s)
    s = re.sub(r"[sn]$", "", s); s = re.sub(r"[sn]$", "", s)   # final -s, -n, -ns
    s = re.sub(r"(os|on|es|as|is|us|um|ai|oi|a|e|o|ia|ion|eion|aion)$", "", s) if len(s) > 4 else s
    cons = [(ch.upper(), i) for i, ch in enumerate(s) if ch.upper() in "PTKBDGQCSZRLNM" or ch in "PTK"]
    # optional deletions: s before a stop, nasal before a stop, liquid before a consonant, final consonant
    base = []
    for j, (c, i) in enumerate(cons):
        nxt = s[i + 1] if i + 1 < len(s) else ""
        before_cons = nxt and (nxt.upper() in "PTKBDGQCSZRLNM" or nxt in "PTK")
        optional = (c in "S" and before_cons and nxt.lower() in STOP | {"P", "T", "K"}) or \
                   (c in "NM" and before_cons and nxt.lower() in STOP | {"P", "T", "K"}) or \
                   (c in "RL" and before_cons) or (c == "S" and i == len(s) - 1)
        base.append((CL.get(c, c), optional))
    out = {""}
    for c, opt in base:
        out = {o + c for o in out} | (out if opt else set())
    return {o for o in out if len(o) >= 2}

LA_SK = collections.defaultdict(list)
for w in LA:
    k = la_skel(w)
    if k and len(k) >= 2:
        LA_SK[k].append(w)

# ---------------- B. Ancient Cretan place names ----------------
P = json.load(open("anchors/pleiades_crete_places.json"))
N = json.load(open("anchors/pleiades_crete_names.json"))
ANCIENT = re.compile(r"archaic|classical|hellenistic|roman|bronze|minoan|geometric|mycenaean", re.I)
MODERN = re.compile(r"^(ag\.|agios|agia|agioi|ayios|άγ|kato |ano |palace|villa|tholos|cave of|sanctuary at|theater|bouleuterion|sebasteion|neolithic|bronze age|west house|the |peak sanctuary)|\(|,|\bt\.$|\?$", re.I)
places = {}
for p in P:
    t = p["title"].strip("*? ")
    if not ANCIENT.search(p["periods"] or "") or MODERN.search(p["title"]) or len(t) < 4:
        continue
    places.setdefault(t, (p["lat"], p["lon"], p["types"]))
for n in N:
    if n["nameLanguage"] in ("", "grc", "la", "grc-latn") and ANCIENT.search(n.get("timePeriodsKeys") or ""):
        for nm in re.split(r",\s*", n["nameTransliterated"] or ""):
            nm = nm.strip("*? ")
            if len(nm) >= 4 and not MODERN.search(nm):
                places.setdefault(nm, (n["lat"], n["lon"], "name"))
print("ancient Cretan names:", len(places))
place_sk = {nm: gr_skels(nm) for nm in places}

def match_places(la_sk_map, minlen):
    hits = []
    for nm, sks in place_sk.items():
        for sk in sks:
            if len(sk) >= minlen and sk in la_sk_map:
                for w in la_sk_map[sk]:
                    hits.append((nm, w, sk))
    return hits

classes = ["P", "T", "K", "S", "R", "N", "M"]
def relabel(perm):
    m = dict(zip(classes, perm))
    d = collections.defaultdict(list)
    for k, ws in LA_SK.items():
        d["".join(m[c] for c in k)].extend(ws)
    return d

resB = {}
for minlen in (2, 3):
    real = match_places(LA_SK, minlen)
    n_real_words = len({w for _, w, _ in real})
    nulls = []
    for _ in range(3000):
        perm = classes[:]; rng.shuffle(perm)
        nulls.append(len({w for _, w, _ in match_places(relabel(perm), minlen)}))
    arr = np.array(nulls)
    resB[f"min_consonants_{minlen}"] = dict(words_matching=n_real_words, pairs=len(real),
                                            shuffled_mean=round(float(arr.mean()), 1), p=round(float(((arr >= n_real_words).sum() + 1) / (len(arr) + 1)), 4))

# map test: are look-alikes closer to their namesake than other words are?
def site_xy(s):
    r = SITES.get(s)
    return (r["lat"], r["lon"]) if r and r.get("lat") else None
def min_dist(word, place):
    pts = [site_xy(s) for s in la_sites[word]]
    pts = [p for p in pts if p]
    return min(km(p, places[place][:2]) for p in pts) if pts else None
geo = {}
for minlen in (2, 3):
    real = match_places(LA_SK, minlen)
    pairs = [(nm, w) for nm, w, _ in real if min_dist(w, nm) is not None]
    dists = [min_dist(w, nm) for nm, w in pairs]
    words_with_xy = [w for w in LA if any(site_xy(s) for s in la_sites[w])]
    near_obs = sum(d <= 25 for d in dists)
    sims = []
    for _ in range(3000):
        sims.append(sum(min_dist(rng.choice(words_with_xy), nm) <= 25 for nm, _ in pairs))
    arr = np.array(sims)
    close = sorted([(round(min_dist(w, nm)), nm, w, sorted(la_sites[w])) for nm, w in pairs if min_dist(w, nm) <= 25])
    geo[f"min_consonants_{minlen}"] = dict(pairs=len(pairs), within_25km=near_obs, random_word_mean=round(float(arr.mean()), 1),
                                          p=round(float(((arr >= near_obs).sum() + 1) / (len(arr) + 1)), 4),
                                          median_km=round(float(np.median(dists)), 1) if dists else None, close_pairs=close[:60])
OUT["cretan_place_names"] = dict(n_names=len(places), count_test=resB, map_test=geo)
print("B:", json.dumps(resB), json.dumps({k: {x: v[x] for x in ("pairs", "within_25km", "random_word_mean", "p", "median_km")} for k, v in geo.items()}))

# ---------------- C. Egyptian sources ----------------
KOM = {"Amnisos": "’a-m-ni-š", "Phaistos": "bei-š-ta-ya", "Kydonia": "ku-tu-na-ya", "Knossos": "ku-nu-š", "Lyktos": "ri-ka-ta"}
KEFTIU_NAMES = ["I-sa-ha-ra", "Na-su-ja", "I-ka-su", "Bi-n-ta-si-ra", "I-ti-na-i", "Pi-na-ru-ti", "Ru-sa"]
def eg_skel(w):
    w = w.upper().replace("’", "").replace("Š", "S").replace("Ḥ", "H").replace("Ḏ", "T")
    out = []
    for part in re.split(r"[-\s]", w):
        c = re.match(r"([A-Z]*?)[AEIOUY]*$", part)
        c = c.group(1) if c else part
        for ch in c:
            if ch in CL: out.append(CL[ch])
    return "".join(out)
egy = []
for nm in KEFTIU_NAMES:
    sk = eg_skel(nm)
    egy.append(dict(source="BM 5647 'names of Keftiu'", form=nm, skeleton=sk, linear_a=LA_SK.get(sk, [])))
for gk, eg in KOM.items():
    sk = eg_skel(eg)
    egy.append(dict(source="Kom el-Hetan (Amenhotep III)", form=eg, greek=gk, skeleton=sk, linear_a=LA_SK.get(sk, [])))
# null for the Keftiu names: same skeleton lengths, consonants drawn from the names' own pool
pool = [c for nm in KEFTIU_NAMES for c in eg_skel(nm)]
n_obs_k = sum(bool(LA_SK.get(eg_skel(nm))) for nm in KEFTIU_NAMES)
sims = []
for _ in range(20000):
    n = 0
    for nm in KEFTIU_NAMES:
        L = len(eg_skel(nm)); sk = "".join(rng.choice(pool) for _ in range(L))
        n += bool(LA_SK.get(sk))
    sims.append(n)
arr = np.array(sims)
OUT["egyptian"] = dict(items=egy, keftiu_names_with_match=n_obs_k, keftiu_random_mean=round(float(arr.mean()), 2),
                       p=round(float(((arr >= n_obs_k).sum() + 1) / (len(arr) + 1)), 4))
print("C:", n_obs_k, round(float(arr.mean()), 2), OUT["egyptian"]["p"])
for e in egy: print("  ", e["form"], e["skeleton"], e["linear_a"][:8])

# ---------------- D. Pre-Greek words tied to Crete ----------------
PREGREEK = [  # Greek form, gloss, source note (all listed in Davis 2026 ch. 3 or classic references)
    ("argetos", "juniper", "Hesychius, Cretan"), ("daukos", "wild carrot", "Hesychius, Cretan"),
    ("likhazai", "to throw", "Hesychius, Cretan"), ("thapta", "fly, gnat", "Hesychius, Cretan"),
    ("othrun", "mountain", "Hesychius, Cretan"), ("britu", "sweet", "Hesychius, Cretan"),
    ("britomartis", "'sweet maiden', Cretan goddess", "Hesychius; Solinus"), ("dikte", "Mt Dikte", "toponym"),
    ("diktunna", "Cretan goddess", "theonym"), ("daburinthos", "labyrinth (Linear B da-pu2-ri-to)", "Knossos Linear B"),
    ("labrus", "double axe (Lydian/Carian)", "Plutarch"), ("welkhanos", "Cretan Zeus/Velchanos", "theonym"),
    ("eleuthuia", "birth goddess (Linear B e-re-u-ti-ja, Amnisos)", "theonym"), ("asterios", "Cretan king", "myth"),
    ("ariadne", "Cretan princess", "myth"), ("pasiphae", "Cretan queen", "myth"), ("minos", "Cretan king", "myth"),
    ("rhadamanthus", "Cretan judge", "myth"), ("idaia", "of Mt Ida", "toponym"), ("akakallis", "Cretan nymph / narcissus (Hesychius)", "myth"),
    ("kaptara", "Crete (Akkadian)", "Mari"), ("keftiu", "Crete (Egyptian)", "Egyptian"),
]
pg = []
for g, gloss, src in PREGREEK:
    sks = gr_skels(g)
    hits = sorted({w for sk in sks for w in LA_SK.get(sk, []) if len(sk) >= 2})
    pg.append(dict(form=g, gloss=gloss, source=src, skeletons=sorted(sks), linear_a=hits,
                   sites={w: sorted(la_sites[w]) for w in hits}))
OUT["pregreek"] = pg
for r in pg:
    if r["linear_a"]: print("  D", r["form"], r["gloss"], "->", r["linear_a"][:8])
json.dump(OUT, open("anchors/anchor_tests.json", "w"), ensure_ascii=False, indent=1)
