"""Z386 (data/z386_key.json): Z385 rerun with two larger open lexicons added: Urartian (eCUT glossary on ORACC,
CC BY-SA 3.0) beside Hurrian, and the Etruscan Texts Project vocabulary from the Larth dataset (CC BY 4.0) beside the
Wiktionary Etruscan list. Same model, rule and known-answer check as Z385 (co/z385.py); adds a pooled lexicon per
family as a secondary analysis. Writes data/z386_result.json."""
import os, sys, json, re, random, math
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
os.environ.setdefault("ATLAS_LEX", os.path.expanduser("~/Downloads/linear-a-lexicons"))
import language_test as LT, language_hyp as LH, language_fine as LF
import ast, csv, collections, unicodedata
LEX = os.environ["ATLAS_LEX"]
def _sca(x, table):
    x = x.lower()
    for a, b in table: x = x.replace(a, b)
    x = "".join(c for c in unicodedata.normalize("NFD", x) if unicodedata.category(c) != "Mn")
    return "".join(c for c in x.upper() if c.isalpha() and c.isascii())
ETT = (("θ", "t"), ("χ", "k"), ("φ", "p"), ("σ", "s"), ("ś", "s"), ("š", "s"), ("ς", "s"), ("h", ""))
XUR = (("ʾ", ""), ("š", "s"), ("ṣ", "s"), ("ṭ", "t"), ("ḫ", "k"), ("ḥ", "k"), ("q", "k"), ("y", "j"), ("h", "k"))
def etp_index():
    """Etruscan Texts Project vocabulary as packaged in the Larth dataset (Vico and Spanakis 2023; Data/ETP_POS.csv):
    word, translations, grammatical tags. Suffixes and proper names (praenomen, nomen, cognomen, theonym, place) left out."""
    p = os.path.join(LEX, "larth", "ETP_POS.csv")
    if not os.path.exists(p): return None, 0
    I = collections.defaultdict(list); n = 0
    for r in csv.DictReader(open(p, encoding="utf-8")):
        pos = r.get("POS") or ""
        if r.get("Is suffix") == "True" or re.search(r"\b(prae|nomen|cogn|theo|name)\b", pos): continue
        try: tr = [t for _, t in ast.literal_eval(r.get("Translations") or "()") if isinstance(t, str)]
        except Exception: tr = []
        gl = "; ".join(t for t in tr if t.strip("?( ) "))
        sca = _sca(re.sub(r"[\[\]{}<>().:'^+/•-]", "", r["Etruscan"]), ETT)
        if not gl or len(sca) < 2: continue
        n += 1
        for k in LT.key_list(LT.render(sca)): I[k].append((r["Etruscan"], gl))
    return I, n
def ecut_index():
    """Urartian glossary of eCUT (ORACC json, gloss-xur.json): citation form, guide word and senses. Logograms
    (citation forms with capitals) and entries without a guide word left out."""
    p = os.path.join(LEX, "ecut", "ecut", "gloss-xur.json")
    if not os.path.exists(p): return None, 0
    I = collections.defaultdict(list); n = 0
    for e in json.load(open(p, encoding="utf-8"))["entries"]:
        cf = e.get("cf") or ""; gw = e.get("gw") or ""
        if not cf or any(c.isupper() for c in cf) or gw in ("", "X", "?"): continue
        gl = "; ".join([gw] + [s.get("mng", "") for s in e.get("senses", []) if s.get("mng")])
        sca = _sca(cf.rstrip("-"), XUR)
        if len(sca) < 2: continue
        n += 1
        for k in LT.key_list(LT.render(sca)): I[k].append((cf, gl))
    return I, n
LT.KEYS["place"] = LF.PLACE
LT.KEYS["commodity, material"] = LT.KEYS["commodity, material"].replace("|red)", "|red|fig|figs|fleece|hair)")
KEYS = dict(LT.KEYS); FIELDS = list(KEYS); LBF = [f for f in FIELDS if f != "place"]
LISTS = [("Greek (Dodson)", LT.greek_index(), 5408), ("Hebrew (Strong)",) + LH.hebrew_index(), ("Akkadian (Oracc)",) + LH.akkadian_index(),
         ("Hittite (Wiktionary)",) + LH.kaikki_index("Hittite"), ("Hittite (HPM glossed texts)",) + LH.hittite_hpm_index(), ("Ugaritic (Wiktionary)",) + LH.kaikki_index("Ugaritic"),
         ("Luwian, Lycian, Lydian, Palaic (eDiAna)",) + LH.ediana_index(), ("Cuneiform Luwian (Melchert CLL 1993)",) + LH.cll_index()] + [(LH.NAMES[c],) + LH.tsv_index(c) for c in ("xhu", "ett", "elx", "sem-pro")] + [("Urartian (eCUT)",) + ecut_index(), ("Etruscan (ETP vocabulary, Larth)",) + etp_index()]
LISTS = [x for x in LISTS if x[1] is not None]
FAM = json.load(open(ROOT + "/data/z386_key.json"))["data"]["families"]
R = float(os.environ.get("R", 0.5)); NKA = int(os.environ.get("NKA", 200))

def matrix(words, I):
    """form-matched words and their fit over all fields"""
    W = [w for w in words if any(k in I for k in LT.keys_of(w))]
    cand = {w: [gl for k in LT.keys_of(w) for _, gl in I.get(k, [])] for w in W}
    H = np.array([[any(re.search(KEYS[f], gl, re.I) for gl in cand[w]) for f in FIELDS] for w in W], bool).reshape(len(W), len(FIELDS))
    return W, H
def counts(W, H, fld):
    """fits, form-matched, expected fits with fields shuffled among the form-matched terms"""
    if not W: return 0, 0, 0.0
    fi = np.array([FIELDS.index(fld[w]) for w in W]); k = len(W)
    obs = int(H[np.arange(k), fi].sum()); exp = float(H[:, fi].sum() / k)
    return obs, k, exp
def binom(f, k, q):
    q = min(max(q, 1e-9), 1 - 1e-9); return math.comb(k, f) * q ** f * (1 - q) ** (k - f)
def bf(f, k, e, q1, r):
    if k == 0: return 1.0
    q0 = e / k; q1x = r * q1 + (1 - r) * q0
    return binom(f, k, q1x) / binom(f, k, q0)

TB = {w: f for f, s in LT.FIELD.items() for w in s.split()}; LBW = sorted(TB)
TA = dict(LF.TERMS); LAW = sorted(TA)
MB = {n: matrix(LBW, I) for n, I, _ in LISTS}; MA = {n: matrix(LAW, I) for n, I, _ in LISTS}
Wg, Hg = MB["Greek (Dodson)"]; f_, k_, e_ = counts(Wg, Hg, TB); Q1 = f_ / k_
res = {"test": "Z386", "r_primary": 0.5, "q1_linear_b_vs_greek": dict(fits=f_, form_matched=k_, q1=round(Q1, 3), shuffled_expected=round(e_, 2)), "linear_a": {}, "families": {}}
for r in (0.5, 1.0):
    tab = {}
    for n, _, size in LISTS:
        W, H = MA[n]; f, k, e = counts(W, H, TA)
        tab[n] = dict(entries=size, form_matched=k, fits=f, shuffled_expected=round(e, 2), bf=round(bf(f, k, e, Q1, r), 4))
    res["linear_a"][f"r={r}"] = tab
    fam = {}
    for F, ns in FAM.items():
        b = max(tab[x]["bf"] for x in ns if x in tab); fam[F] = dict(bf=b, verdict="EXCLUDED AS CLOSE" if b < 0.1 else ("SUPPORTED" if b > 10 else "UNDECIDED"))
    res["families"][f"r={r}"] = fam
    pool = {}
    for F, ns in FAM.items():
        I = collections.defaultdict(list)
        for n, Ix, _ in LISTS:
            if n in ns:
                for k, v in Ix.items(): I[k] += v
        W, H = matrix(LAW, I); f, k, e = counts(W, H, TA); b = round(bf(f, k, e, Q1, r), 4)
        pool[F] = dict(form_matched=k, fits=f, shuffled_expected=round(e, 2), bf=b, verdict="EXCLUDED AS CLOSE" if b < 0.1 else ("SUPPORTED" if b > 10 else "UNDECIDED"))
    res.setdefault("families_pooled_secondary", {})[f"r={r}"] = pool

# ---- known answer on Linear B
rng = random.Random(386); gex = 0; gsup = 0; wsup = 0; cells = 0; per = {n: [] for n, _, _ in LISTS}
for s in range(NKA):
    sub = sorted(rng.sample(LBW, 27)); rest = [w for w in LBW if w not in set(sub)]
    fld = {w: (TB[w] if rng.random() < R else rng.choice(LBF)) for w in sub}
    Wr = [w for w in Wg if w in set(rest)]; Hr = Hg[[Wg.index(w) for w in Wr]]; fr, kr, _ = counts(Wr, Hr, TB); q1 = fr / kr
    for n, _, _ in LISTS:
        W, H = MB[n]; keep = [i for i, w in enumerate(W) if w in set(sub)]; Ws = [W[i] for i in keep]; Hs = H[keep]
        f, k, e = counts(Ws, Hs, fld); b = bf(f, k, e, q1, R); per[n].append(b)
        if n == "Greek (Dodson)": gex += b < 0.1; gsup += b > 10
        else: wsup += b > 10; cells += 1
ka = dict(sets=NKA, r=R, greek_excluded_share=round(gex / NKA, 3), greek_supported_share=round(gsup / NKA, 3), wrong_supported_share=round(wsup / cells, 4),
          median_bf={n: round(float(np.median(v)), 4) for n, v in per.items()})
ka["verdict"] = "SAFE" if ka["greek_excluded_share"] < 0.05 and ka["wrong_supported_share"] < 0.05 else "NOT SAFE"
res["known_answer"] = ka
if ka["verdict"] != "SAFE":
    for r in res["families"]: res["families"][r] = {F: dict(v, verdict="NOT USABLE") for F, v in res["families"][r].items()}
P = res["families"]["r=0.5"]
P1x = res["families"]["r=1.0"]
res["predictions"] = dict(P1=ka["verdict"] == "SAFE", P2=not any(v["verdict"] == "SUPPORTED" for v in P.values()),
                          P3=all(P[F]["verdict"] == "UNDECIDED" for F in ("Hurro-Urartian", "Tyrsenian")),
                          P4=P1x["Hurro-Urartian"]["verdict"] == "EXCLUDED AS CLOSE")
res["lexicon_sizes"] = {n: size for n, _, size in LISTS}
json.dump(res, open(ROOT + "/data/z386_result.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))
