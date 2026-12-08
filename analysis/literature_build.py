"""Build the literature layer of the atlas.

Inputs (not in the repo, see README): OpenAlex metadata for ~600 works
(lit/openalex.json), full texts extracted from PDFs (lit/texts/*.txt) and the
access log (lit/errors.json).  Outputs (in data/):

  literature.json   one record per work: bibliographic data, access status,
                    publication kind, topics, an auto-generated profile
                    (distinctive terms, inscriptions and words it mentions).
                    No abstracts or text from the papers are published.
  lit_objects.json  object id -> [[work id, mentions], ...]
  lit_words.json    Linear A word -> [[work id, mentions], ...]
  lit_stats.json    corpus-level counts for the Literature page.
"""
import json, os, re, math, collections, sys

LIT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/lit"
DATA = os.path.join(os.path.dirname(__file__), "..", "data")

W = json.load(open(f"{LIT}/openalex.json"))
errors = json.load(open(f"{LIT}/errors.json")) if os.path.exists(f"{LIT}/errors.json") else {}
texts = {f[:-4]: open(f"{LIT}/texts/{f}", errors="ignore").read() for f in os.listdir(f"{LIT}/texts")}
objects = json.load(open(f"{DATA}/objects.json"))
words = json.load(open(f"{DATA}/words.json"))

# ---------- publication kind ----------
SELF = re.compile(r"zenodo|ssrn|figshare|researchgate|academia\.edu|preprints|osf|authorea|vixra|qeios|techrxiv", re.I)
REPO = re.compile(r"universit|repositor|scholarworks|apollo|gredos|dr-ntu|crosbi|archivio|research at|pure|digital commons|hal|portal|library|bibliograph|open access|eprints|dspace", re.I)
def kind(w):
    v = w.get("venue") or ""
    if w["type"] in ("preprint", "dataset", "software", "other") or SELF.search(v):
        return "self-deposited / preprint"
    if w["type"] == "dissertation":
        return "thesis"
    if w["type"] in ("book-review", "review", "peer-review"):
        return "review"
    if REPO.search(v) and not w.get("doi"):
        return "repository copy"
    return "published (scholarly venue)"

BOT = re.compile(r"persee\.fr|dr\.ntu\.edu\.sg|gredos\.usal\.es")
def access(w):
    if w["id"] in texts:
        return "full text read"
    url = " ".join(filter(None, [w.get("oa_url"), w.get("landing"), w.get("pdf")]))
    if BOT.search(url):
        return "behind a bot check"
    if w["oa"] in ("gold", "diamond", "green", "hybrid", "bronze") and w.get("oa_url"):
        return "open access (not yet read)"
    return "paywalled"

# ---------- topics ----------
TOPICS = {
    "Linear A": r"linear\s*a\b",
    "Linear B": r"linear\s*b\b|mycenaean",
    "Cretan Hieroglyphic": r"hieroglyph",
    "Phaistos Disc": r"phaist[oe]s\s*dis[ck]",
    "Cypro-Minoan": r"cypro-?minoan",
    "seals & sealings": r"\bseal|sealing|nodule|roundel|cretula|noduli",
    "administration & economy": r"administrat|account|economy|commodit|tablet|ration|wool|textile",
    "language & decipherment": r"decipher|language|phonolog|morpholog|linguistic|etymolog|semitic|luwian|anatolian|indo-european",
    "libation formula & religion": r"libation|votive|sanctuary|peak sanctuar|religio|ritual|offering",
    "palaeography & sign list": r"palaeograph|paleograph|sign\s*list|signary|ductus|scribe|scribal|sign repertoire",
    "numerals & metrology": r"fraction|numeral|metrolog|weight|measure",
    "computational": r"computational|machine learning|neural|statistic|algorithm|entropy|corpus analysis|digital",
}
TOPIC_RE = {k: re.compile(v, re.I) for k, v in TOPICS.items()}
def topics(w, text):
    s = " ".join(filter(None, [w["title"], w.get("abstract"), text[:200000] if text else ""]))
    out = []
    for k, r in TOPIC_RE.items():
        n = len(r.findall(s))
        if r.search(w["title"] or ""):
            n += 1000
        if n >= (1 if not text else 8):
            out.append((n, k))
    return [k for n, k in sorted(out, reverse=True)]

# ---------- inscriptions ----------
ids = {o["id"] for o in objects}
by_base = collections.defaultdict(list)   # HT6 -> [HT6a, HT6b]
for i in ids:
    m = re.match(r"(.*?\d+)([a-z]?)$", i)
    if m:
        by_base[m.group(1)].append(i)
prefixes = sorted({re.match(r"[A-Z]+", i).group(0) for i in ids if re.match(r"[A-Z]+", i)}, key=len, reverse=True)
# split prefix into site + series where the series is W?/Z? (HTWa -> HT Wa)
INSC = re.compile(r"\b(" + "|".join(sorted({p[:2] if re.match(r"^[A-Z]{2}(W|Z)", p) else p for p in prefixes}, key=len, reverse=True)) +
                  r")[  .]?((?:W|Z)[a-z])?[  .]?(\d{1,4})\s?([ab])?\b")
def inscriptions(text):
    c = collections.Counter()
    for site, ser, num, side in INSC.findall(text):
        key = f"{site}{ser or ''}{num}"
        if side and key + side in ids:
            c[key + side] += 1
        elif key in ids:
            c[key] += 1
        elif key in by_base:
            c[sorted(by_base[key])[0]] += 1
    return c

# ---------- Linear A words ----------
cand = [x["word"] for x in words if x["n_docs"] >= 2 and x["word"].count("-") >= 1 and "*" not in x["word"]]
def _pat(wd):
    p = re.escape(wd).replace("\\-", "[-–]")
    for sub, d in (("₂", "2"), ("₃", "3")):
        p = p.replace(sub, f"(?:{sub}|{d}|<sub>{d}</sub>)")
    # no letter, digit, subscript or hyphen on either side, so SA-RA does not match inside SA-RA2
    return re.compile(r"(?<![A-Za-z0-9₀-₉\-])" + p + r"(?![A-Za-z0-9₀-₉\-])", re.I)
WORD_RE = {wd: _pat(wd) for wd in cand}
def la_words(text):
    c = collections.Counter()
    for wd, r in WORD_RE.items():
        n = len(r.findall(text))
        if n:
            c[wd] = n
    return c

# ---------- distinctive terms (tf-idf over everything we have) ----------
STOP = set("""the of and to in a is that for on as by with from this are be it or an was which at not has have were their its can also these than but there into other such more one two may been some only all they them we our between both however would should could
les des une est dans pour par sur aux qui que pas plus sont avec elle ses nous vous ils leur cette ces del della dei degli delle che per con una nel nella sono come anche più the und der die das ein eine mit von zu den dem auf ist sich nicht
fig figs table see pp ibid cf vol no et al op cit p n eds ed press university journal page pages new also however although therefore thus whereas""".split())
TOK = re.compile(r"[a-zà-ÿ][a-zà-ÿ\-]{3,}")
def toks(s):
    return [t for t in TOK.findall(s.lower()) if t not in STOP and not t.startswith("http")]
docs = {}
for w in W:
    s = texts.get(w["id"]) or " ".join(filter(None, [w["title"], w.get("abstract")]))
    docs[w["id"]] = collections.Counter(toks(s))
df = collections.Counter()
for c in docs.values():
    df.update(set(c))
N = len(docs)
def key_terms(wid, k=8):
    c = docs[wid]
    tot = sum(c.values()) or 1
    sc = {t: (n / tot) * math.log(N / (1 + df[t])) for t, n in c.items() if df[t] >= 2 and n >= (3 if wid in texts else 1)}
    return [t for t, _ in sorted(sc.items(), key=lambda x: -x[1])[:k]]

# ---------- assemble ----------
lit, lit_obj, lit_word = [], collections.defaultdict(list), collections.defaultdict(list)
for w in W:
    text = texts.get(w["id"], "")
    blob = text or " ".join(filter(None, [w["title"], w.get("abstract")]))
    ins = inscriptions(blob)
    lw = la_words(blob)
    for o, n in ins.items():
        lit_obj[o].append([w["id"], n])
    for wd, n in lw.items():
        lit_word[wd].append([w["id"], n])
    tp = topics(w, text)
    acc = access(w)
    k = kind(w)
    pages = text.count("\f") + 1 if text else None
    # auto-generated profile, written from computed features only
    bits = []
    if tp:
        bits.append("Topics: " + ", ".join(tp[:4]) + ".")
    if ins:
        top = ", ".join(f"{o} ({n}×)" if n > 1 else o for o, n in ins.most_common(6))
        bits.append(f"Cites {len(ins)} Linear A document{'s' if len(ins) > 1 else ''} in the atlas" + (f", most often {top}." if top else "."))
    if lw:
        bits.append("Linear A words discussed: " + ", ".join(wd for wd, _ in lw.most_common(6)) + ".")
    kt = key_terms(w["id"])
    if kt:
        bits.append("Distinctive vocabulary: " + ", ".join(kt) + ".")
    if text:
        bits.append(f"Profile computed from the full text (~{len(text)//1800} pages of text).")
    elif w.get("abstract"):
        bits.append("Profile computed from the title and abstract only.")
    else:
        bits.append("Profile computed from the title only.")
    lit.append({
        "id": w["id"], "title": w["title"], "year": w["year"],
        "authors": (w.get("authors") or [])[:4], "n_authors": len(w.get("authors") or []),
        "venue": w.get("venue"), "type": w["type"], "doi": w.get("doi"),
        "url": w.get("oa_url") or w.get("landing") or w.get("doi"),
        "oa": w["oa"], "cited": w.get("cited") or 0,
        "access": acc, "kind": k, "topics": tp,
        "n_inscriptions": len(ins), "inscriptions": [o for o, _ in ins.most_common(40)],
        "words": [wd for wd, _ in lw.most_common(20)],
        "terms": kt, "profile": " ".join(bits), "fulltext": bool(text),
    })

lit.sort(key=lambda r: (-(r["fulltext"]), -(r["cited"]), -(r["year"] or 0)))
for d in (lit_obj, lit_word):
    for k in d:
        d[k].sort(key=lambda x: -x[1])

# corpus stats for the page
acc_c = collections.Counter(r["access"] for r in lit)
kind_c = collections.Counter(r["kind"] for r in lit)
dec = collections.Counter((r["year"] // 10 * 10) for r in lit if r["year"])
top_obj = sorted(((o, len(v), sum(n for _, n in v)) for o, v in lit_obj.items()), key=lambda x: (-x[1], -x[2]))[:40]
top_word = sorted(((wd, len(v), sum(n for _, n in v)) for wd, v in lit_word.items()), key=lambda x: (-x[1], -x[2]))[:40]
# attention vs. evidence: how literature attention relates to the size of each site's corpus
site_of = {o["id"]: o.get("site") for o in objects}
site_docs = collections.Counter(o.get("site") for o in objects)
site_att = collections.Counter()
for o, v in lit_obj.items():
    site_att[site_of.get(o)] += len(v)
attention = [{"site": s, "documents": site_docs[s], "paper_mentions": site_att[s],
              "per_document": round(site_att[s] / site_docs[s], 2)} for s in site_docs if s and site_docs[s] >= 5]
attention.sort(key=lambda x: -x["per_document"])
# frequent words the literature rarely discusses (4+ documents), fewest works per document first
wdocs = {x["word"]: x["n_docs"] for x in words}
quiet = sorted(([w, n, len(lit_word.get(w, []))] for w, n in wdocs.items() if n >= 4 and "-" in w and "*" not in w),
               key=lambda r: (r[2] / r[1], -r[1]))[:15]
stats = {"n_works": len(lit), "quiet_words": quiet, "fulltext": sum(r["fulltext"] for r in lit), "access": acc_c, "kind": kind_c,
         "decades": sorted(dec.items()), "top_objects": top_obj, "top_words": top_word,
         "objects_cited": len(lit_obj), "attention_by_site": attention,
         "topics": collections.Counter(t for r in lit for t in r["topics"]).most_common()}

json.dump(lit, open(f"{DATA}/literature.json", "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(lit_obj, open(f"{DATA}/lit_objects.json", "w"), separators=(",", ":"))
json.dump(lit_word, open(f"{DATA}/lit_words.json", "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(stats, open(f"{DATA}/lit_stats.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: stats[k] for k in ("n_works", "fulltext", "access", "kind", "objects_cited")}, indent=1))
print("top objects", top_obj[:15])
print("top words", top_word[:15])
print("attention", attention[:6], attention[-4:])
