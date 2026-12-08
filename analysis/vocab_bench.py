"""Vocabulary test bench. A proposed vocabulary assigns meanings to Linear A words. Each meaning makes
predictions that can be checked on every document where the word occurs, without reading the language:

  total       - the word is followed by a number and is the last (or next-to-last) numbered entry: it closes a list
  transaction - (deficit, owed, balance, assessment) followed by a number, at the head or the foot of a list
  person      - followed by a number, in a list of 3+ numbered entries, on administrative clay
  recipient   - (a class of people) followed by a number or a goods sign
  goods:X     - the document carries the goods sign X (GRA, VIN, OLE, NI, CYP, ...)
  place:lat,lon - found at a site within 30 km of the place (places with no known location are not scored)
  formula     - (libation-formula words, verbs of giving, divine names) on an offering object

A word's fit is the share of its occurrences that meet the prediction. A vocabulary's score is the mean fit of
its words. Null: each word is replaced by a random one of the 30 words closest to it in frequency, keeping
the meanings, 10,000 draws. A vocabulary that does no better than its shuffles carries no checkable signal.

Every entry is marked 'internal' (the meaning was inferred from Linear A usage, e.g. arithmetic or position: the
bench then only checks consistency) or 'external' (from comparison with another language or later evidence: a
good fit is then real evidence). Writes data/vocab_bench.json."""
import json, math, random, collections, re, sys
import numpy as np, aegean
ROOT = "/home/claude/linear-a-atlas/"
NPERM = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
rng = random.Random(2026)
O = {o["id"]: o for o in json.load(open(ROOT + "data/objects.json"))}
SJ = json.load(open(ROOT + "data/sites.json"))
SITES = {s["site"]: (s["lat"], s["lon"]) for s in SJ if s.get("lat") is not None}
SANCT = {s["site"] for s in SJ if "sanctuary" in str(s.get("site_type"))}
sys.path.insert(0, ROOT + "analysis"); from support import support

# ---------------------------------------------------------------- occurrences
occ = collections.defaultdict(list)
for d in aegean.load("lineara"):
    o = O.get(d.id, {}); toks = [t for t in d.tokens if t.kind.value != "separator"]
    numbered = [i for i, t in enumerate(toks[:-1]) if t.kind.value == "word" and toks[i + 1].kind.value == "numeral"]
    words = [i for i, t in enumerate(toks) if t.kind.value == "word"]
    logos = {re.split(r"[+\s]", t.text)[0] for t in toks if t.kind.value == "logogram"}
    kind = str(support(d) or "")
    site = o.get("site") or d.meta.site
    for i in words:
        nx = toks[i + 1].kind.value if i + 1 < len(toks) else "end"
        occ[toks[i].text].append(dict(
            doc=d.id, num=nx == "numeral", logo=nx == "logogram", first=i == words[0],
            last_num=bool(numbered) and i in numbered[-2:], first_num=bool(numbered) and i == numbered[0],
            list3=len(numbered) >= 3, admin=o.get("group") == "Administrative clay" or "tablet" in kind.lower(), votive=o.get("group") == "Religious / votive" and "tablet" not in kind.lower(),
            logos=logos, site=SITES.get(site), sanctuary=site in SANCT))
freq = {w: len(v) for w, v in occ.items()}
def km(a, b):
    if a is None or b is None: return None
    dy = (a[0] - b[0]) * 111.0; dx = (a[1] - b[1]) * 111.0 * math.cos(math.radians(35.2))
    return math.hypot(dx, dy)

def hit(cat, x):
    if cat == "total": return x["num"] and x["last_num"]
    if cat == "transaction": return x["first"] or (x["num"] and (x["first_num"] or x["last_num"]))
    if cat == "person": return x["num"] and x["list3"] and x["admin"]
    if cat == "recipient": return x["num"] or x["logo"]
    if cat == "formula": return x["votive"] or x["sanctuary"]
    if cat.startswith("goods:"): return bool(set(cat[6:].split("|")) & x["logos"])
    if cat.startswith("place:"):
        ds = [km(x["site"], tuple(map(float, c.split(",")))) for c in cat[6:].split(";")]
        return None if ds[0] is None else min(ds) <= 30
    raise ValueError(cat)
def fit(word, cat):
    v = [hit(cat, x) for x in occ.get(word, [])]; v = [a for a in v if a is not None]
    return (sum(v) / len(v)) if v else None

# ---------------------------------------------------------------- vocabularies
PLACES = {  # approximate coordinates of the proposed referents (a place with no agreed location is left out)
    "Phaistos": (35.051, 24.814), "Tylissos": (35.299, 25.019), "Sybrita": (35.25, 24.63), "Ida": (35.21, 24.77),
    "Dikte": "35.162,25.445;35.198,26.258",  # Psychro cave; Palaikastro temple of Diktaian Zeus
    "Riruma": (35.37, 24.47), "Sitia": (35.21, 26.10)}
def from_knowledge():
    """meanings published in the literature (knowledge_seed), mapped to checkable categories"""
    K = json.load(open(ROOT + "data/knowledge.json")); out = []
    for f in K["facts"]:
        if f["layer"] != "literature" or not f["s"].startswith("w:"): continue
        w, o, refs = f["s"][2:], str(f["o"]), ", ".join(f.get("refs") or [])
        lo = o.lower(); cat = None
        if f["p"] == "names_place":
            pl = o.split(":", 1)[1].split(" (")[0]
            if pl in PLACES: cat = "place:" + (PLACES[pl] if isinstance(PLACES[pl], str) else "%s,%s" % PLACES[pl])
        elif f["p"] in ("means", "function"):
            if "grand total" in lo or lo.startswith("total"): cat = "total"
            elif any(k in lo for k in ("deficit", "owed", "balance", "assessment")): cat = "transaction"
            elif "personal name" in lo: cat = "person"
            elif any(k in lo for k in ("class of people", "age group", "grown-ups")): cat = "recipient"
            elif "emmer" in lo or "wheat" in lo: cat = "goods:GRA"
            elif "sycamore fig" in lo: cat = "goods:NI"
            elif "sesame" in lo: cat = "goods:SA|*415"
            elif any(k in lo for k in ("libation", "gives", "give ", "offering", "favour", "divine", "goddess", "demeter",
                                       "homage", "boon", "requesting", "requested", "this thing", "lord", "slot")): cat = "formula"
            elif "supervisor" in lo: cat = "person"
        if cat:
            internal = any(k in lo for k in ("total", "deficit", "owed", "balance", "assessment", "slot", "this thing")) or f["p"] == "function" and "slot" in lo
            basis = "findspot" if cat == "formula" else "internal" if internal else "external"
            out.append(dict(word=w, cat=cat, gloss=o, source=refs, status=f["status"], basis=basis))
    return out
SEMITIC = [  # Gordon 1975 (W2170104863) and S. Davis 1959 (W2098500371); Akkadian/West Semitic etymologies, paraphrased
    dict(word="KU-RO", cat="total", gloss="'all' (Semitic kull)", source="Gordon 1975", status="proposed", basis="context-chosen"),
    dict(word="KU-NI-SU", cat="goods:GRA", gloss="emmer (Akkadian kunāšu)", source="Pope; Gordon 1975; S. Davis 1959", status="proposed", basis="context-chosen"),
    dict(word="DA-ME", cat="goods:GRA", gloss="a kind of wheat (Akkadian dāmu 'dark')", source="S. Davis 1959", status="proposed", basis="context-chosen"),
    dict(word="U-TI", cat="goods:GRA", gloss="grain (Akkadian uttetu)", source="S. Davis 1959", status="proposed", basis="context-chosen"),
    dict(word="QE-RA₂-U", cat="goods:GRA", gloss="parched grain (Hebrew qālî)", source="S. Davis 1959", status="proposed", basis="context-chosen"),
    dict(word="SA-SA-ME", cat="goods:SA|*415", gloss="sesame (Akkadian šamaššammū)", source="S. Davis 1959", status="proposed", basis="context-chosen"),
    dict(word="A-RA-NA-RE", cat="person", gloss="personal name", source="Gordon 1975", status="proposed", basis="external"),
]
ALL = [e for e in from_knowledge() + SEMITIC if e["word"] in occ]
def pick(pred):
    seen, out = set(), []
    for e in ALL:
        if pred(e) and (e["word"], e["cat"]) not in seen: seen.add((e["word"], e["cat"])); out.append(e)
    return out
LEX = {
    "Accepted readings (positive control)": pick(lambda e: e["status"] == "accepted"),
    "Transaction terms (Younger 2024 and others)": pick(lambda e: e["cat"] in ("total", "transaction") and e["status"] != "accepted"),
    "Libation-formula glosses (Davis 2026, Thomas 2020, others)": pick(lambda e: e["cat"] == "formula"),
    "Goods and loanwords (Gordon, Neumann, Facchetti)": pick(lambda e: e["cat"].startswith("goods:")),
    "Groups of people (Schrijver 2014; Finkelberg, Uchitel)": pick(lambda e: e["cat"] == "recipient"),
    "Proposed place names (Valério, Davis, others)": pick(lambda e: e["cat"].startswith("place:") and e["status"] != "accepted"),
    "Semitic etymologies (Gordon 1975; S. Davis 1959)": pick(lambda e: e["source"].startswith(("Gordon", "S. Davis", "Pope;"))),
    "Everything published, external basis only": pick(lambda e: e["basis"] == "external"),
}

# ---------------------------------------------------------------- scoring against frequency-matched words
LEXW = sorted((w for w in freq if "-" in w), key=lambda w: freq[w])
def bin_of(w, k=30):
    """the k words closest in frequency (ties broken at random once), so very frequent words get a real comparison set"""
    i = min(range(len(LEXW)), key=lambda j: (abs(math.log(freq[LEXW[j]]) - math.log(freq[w])), j))
    lo = max(0, min(i - k // 2, len(LEXW) - k)); return LEXW[lo:lo + k]
def score(lex):
    items = [(e, fit(e["word"], e["cat"])) for e in lex]; items = [(e, f) for e, f in items if f is not None]
    if not items: return None
    obs = float(np.mean([f for _, f in items])); null = np.empty(NPERM)
    pools = [[fit(w, e["cat"]) for w in bin_of(e["word"])] for e, _ in items]
    pools = [[x for x in p if x is not None] for p in pools]
    for i in range(NPERM): null[i] = np.mean([rng.choice(p) for p in pools])
    per = []
    for (e, f), p in zip(items, pools):
        per.append(dict(e, fit=round(f, 3), bin_mean=round(float(np.mean(p)), 3), rank_p=round((sum(x >= f for x in p) + 1) / (len(p) + 1), 4),
                        uses=freq[e["word"]]))
    return dict(words=len(items), score=round(obs, 3), null_mean=round(float(null.mean()), 3),
                p=round(float(((null >= obs).sum() + 1) / (NPERM + 1)), 5), entries=per)
res = {}
for name, lex in LEX.items():
    r = score(lex)
    if r: res[name] = r; print(f"{name}: {r['words']} words, fit {r['score']} vs {r['null_mean']} (p {r['p']})")
for name, r in res.items():
    for e in r["entries"]: print("   ", name[:20], e["word"], e["cat"][:22], e["fit"], e["bin_mean"], e["rank_p"], e["basis"])
json.dump(dict(nperm=NPERM, categories=sorted({e["cat"].split(":")[0] for e in ALL}), vocabularies=res),
          open(ROOT + "data/vocab_bench.json", "w"), indent=1, ensure_ascii=False)
