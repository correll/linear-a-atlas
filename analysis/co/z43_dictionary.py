"""P31 Z43 + Z48 (pre-registered 14:43Z / 14:5xZ; rules below written before the run). Dictionary entries as
crossword candidates; Semitic (Kaphtor's compilation of open lexica: Proto-Semitic roots, Hebrew TBESH/BDB, Akkadian
ORACC, Aramaic Root Atlas, Syriac Wiktionary, Amarna Canaanite, Eblaite ELiSiR; data outside the repo) and, as the
rival control, Hurrian (list compiled from Wegner, Laroche, Richter and others; Solari repo copy, outside the repo).
Skeleton: Linear B values, vowels dropped; collapsed classes K (k g q kw), T (t d), P (p b f ph), R (r l),
S (s z sh and emphatics), M, N, W, Y (j y); laryngeals and h dropped. Words with undeciphered or unclear signs skipped.
Candidate: an entry whose collapsed skeleton equals the word's. Role from the meaning by keywords (ROLEKEYS); entries
with no role are not counted. Survival: the role breaks the Z25 rules (strict knowns fixed) on no larger share of the
word's tablets than KU-RO 'total' (0.118), and a named commodity is in the word's domain. Statistic per language: mean
surviving candidates per target and targets with 1+ survivor. Nulls: the same words (same tablets) with their spelling
replaced by random sign strings of the same length (corpus sign frequencies) or by their own signs shuffled; 1,000
each. Known answer: KU-RO keeps an 'all / total' survivor. Writes data/z43_dictionary.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, collections, random
sys.path.insert(0, ROOT + "/analysis/co"); from sentences import tablets, violations
LEX = _os.path.expanduser("~/mnt/Downloads/linear-a-lexicons/kaphtor")
HUR = _os.path.expanduser("~/mnt/Downloads/linear-a-corpora/solari-linear-a-project/HURRIAN_VOCABULARY_DATABASE.txt")
CL = [("K", "kgqḳĝḵ"), ("T", "tdṭθṯ"), ("P", "pbf"), ("R", "rl"), ("S", "szšṣśẓḏṣ́ŝčcj"), ("M", "m"), ("N", "n"), ("W", "wv"), ("Y", "y")]
CMAP = {ch: c for c, chars in CL for ch in chars}
if _os.environ.get("HK"):   # Z53(c) (pre-registered 15:1xZ): Semitic ḫ (and kh, ġ) written with K, as Mycenaean ku-ru-so for ḫurāṣu
    CMAP.update({"ḫ": "K", "ġ": "K", "x": "K"})
def sk_sem(form):
    f = form.lower().replace("kw", "k").replace("sh", "š").replace("th", "θ").replace("ph", "p").replace("kh", "ḫ")
    out = [CMAP[ch] for ch in f if ch in CMAP]
    return "".join(out)
LBC = {"D": "T", "T": "T", "K": "K", "Q": "K", "P": "P", "R": "R", "S": "S", "Z": "S", "M": "M", "N": "N", "W": "W", "J": "Y"}
def sk_la(w):
    out = []
    for s in w.split("-"):
        if s in ("A", "E", "I", "O", "U"): continue
        if re.search(r"[*₃+]|^[A-Z]{3,}", s) and s not in ("RA₂", "TA₂", "PU₂", "RI₂", "RO₂"): return None
        c = LBC.get(s[0]); 
        if c is None: return None
        out.append(c)
    return "".join(out)
ROLEKEYS = [("TOTAL", r"\ball\b|\btotal|entirety|\bwhole\b|totality"), ("DEFICIT", r"\black\b|deficit|missing|\bowe|\bdebt|remainder|shortage"),
            ("GOODS", r"grain|barley|wheat|emmer|flour|bread|\bwine\b|grape|\boil\b|olive|\bfig|cloth|garment|wool|linen|textile|sheep|\bgoat|\box\b|cattle|\bcow|\bbull|\bram\b|\bewe|\blamb|\bpig|honey|cumin|coriander|spice|saffron"),
            ("TRANSACTION", r"\bgive|\bgift|deliver|receiv|\bpay|tribute|\btax|ration|\ballot|allocat|\boffer\b|\bloan|\blend|\bbuy|\bsell|\bprice|\bmeasure|portion|\bshare|contribution|\bissue"),
            ("GROUP", r"\bmen\b|\bman\b|servant|slave|worker|smith|priest|scribe|official|shepherd|herdsman|craftsman|baker|potter|soldier|people|household|\bson\b|daughter|woman|women|\bboy|\bgirl|child|chief|\blord|\bking|master"),
            ("PLACE", r"\bcity|\btown|village|\bland\b|country|mountain|river|\bfield|\bhouse|temple|palace"),
            ("OCCASION", r"\bgod\b|goddess|deity|festival|sacrific|libation|\bholy|sacred|\bfeast|\bmonth|\byear\b")]
COM = {"grain": r"grain|barley|wheat|emmer|flour|bread", "wine": r"wine|grape", "oil": r"\boil\b", "olives": r"olive", "figs": r"\bfig",
       "cloth": r"cloth|garment|wool|linen|textile", "livestock": r"sheep|goat|\box\b|cattle|\bcow|\bbull|\bram\b|\bewe|\blamb|\bpig"}
def role_of(m):
    for r, rx in ROLEKEYS:
        if re.search(rx, m, re.I): return r
    return None
def com_of(m): return [c for c, rx in COM.items() if re.search(rx, m, re.I)]
# ---- lexicon index: skeleton -> list of (lang, form, meaning, role, coms)
IDX = {"semitic": collections.defaultdict(list), "hurrian": collections.defaultdict(list), "anatolian": collections.defaultdict(list)}
def add(L, lang, form, meaning):
    s = sk_sem(form); r = role_of(meaning or "")
    if s and r: IDX[L][s].append((lang, form, (meaning or "")[:60], r, com_of(meaning or "")))
R = json.load(open(LEX + "/semitic_roots.json"))["roots"]
for x in R: add("semitic", "Proto-Semitic", x["ps"], x.get("meaning", ""))
for f, lang in (("hebrew_lexicon.jsonl", "Hebrew"), ("akkadian_lexicon.jsonl", "Akkadian"), ("aramaic_lexicon.jsonl", "Aramaic"), ("syriac_lexicon.jsonl", "Syriac"), ("amarna_canaanite.jsonl", "Amarna")):
    for line in open(LEX + "/" + f):
        e = json.loads(line); add("semitic", lang, e.get("normalized") or e.get("root") or e.get("form") or "", e.get("meaning", ""))
for line in open(LEX + "/eblaite_elisir.jsonl"):
    e = json.loads(line); add("semitic", "Eblaite", e.get("canonical_label", ""), e.get("definition", ""))
for l in open(HUR):
    if l.count("|") >= 2 and not l.startswith("-") and not l.lower().startswith("english"):
        a, b = [x.strip() for x in l.split("|")[:2]]
        for form in re.split(r"[,/;]| also ", re.sub(r"\(.*?\)", "", b)):
            if form.strip(): add("hurrian", "Hurrian", form.strip(), a)
# Z48b (pre-registered 15:2xZ): fair rival of comparable size: Anatolian lexica already in ~/Downloads/linear-a-lexicons
# (eDiAna lemmata, LMU Munich; CLL Luwian lemmata; Hittite from Wiktionary via kaikki and a Wiktionary word list).
LX2 = _os.path.expanduser("~/mnt/Downloads/linear-a-lexicons")
for f in ("ediana_lemmata_all.tsv", "cll_lemmata.tsv"):
    for line in open(LX2 + "/" + f):
        parts = line.rstrip("\n").split("\t")
        if len(parts) < 2: continue
        m = re.match(r"(.+?)\s*[‘'](.*)[’']", parts[1])
        if m:
            for form in m.group(1).split("/"): add("anatolian", "Anatolian", form.strip(" -*()0123456789"), m.group(2))
for line in list(open(LX2 + "/kaikki_Hittite.tsv"))[1:]:
    p_ = line.rstrip("\n").split("\t")
    if len(p_) >= 4: add("anatolian", "Hittite", p_[1] or p_[0], p_[3])
for line in list(open(LX2 + "/lexicon_hit.tsv"))[1:]:
    p_ = line.rstrip("\n").split("\t")
    if len(p_) >= 5: add("anatolian", "Hittite", p_[0], p_[4].replace("_", " "))
# Z72 (pre-registered 15:5xZ, owner 09:55 trade-route argument): period split of the Semitic index.
# bronze = Akkadian, Amarna Canaanite, Eblaite; later = Hebrew, Aramaic, Syriac; Proto-Semitic in neither. LEXS picks the lexica.
PER = {"bronze": {"Akkadian", "Amarna", "Eblaite"}, "later": {"Hebrew", "Aramaic", "Syriac"}}
for L, langs in PER.items():
    IDX[L] = collections.defaultdict(list)
    for sk, v in IDX["semitic"].items():
        for e in v:
            if e[0] in langs: IDX[L][sk].append(e)
# Z71 (pre-registered 15:5xZ): branch-specific reflexes of the Proto-Semitic roots (Huehnergard 2019 table via Kaphtor's
# semitic_correspondences.json): each root rewritten into each branch with the first listed reflex per phoneme (Ø drops it).
FW = json.load(open(LEX + "/semitic_correspondences.json"))["forward"]
def reflex(ps, br):
    out = []
    for ch in ps.strip("*-"):
        e = FW.get("*" + ch, {}).get(br)
        if e is None: out.append(ch); continue
        a_ = e["alternants"][0]
        out.append("" if a_ == "Ø" else a_.split(" > ")[-1])
    return "".join(out)
for br in ("Akkadian", "Ugaritic", "Hebrew", "Aramaic", "Arabic"):
    IDX["br_" + br] = collections.defaultdict(list)
    for x in R:
        f = reflex(x["ps"], br); sk_ = sk_sem(f); r_ = role_of(x.get("meaning", "") or "")
        if sk_ and r_: IDX["br_" + br][sk_].append((br, f, (x.get("meaning") or "")[:60], r_, com_of(x.get("meaning", "") or "")))
# ---- words, tablets, role survival per word
D, rec = tablets(1)
FAM = [("grain", r"^(GRA|HORD)"), ("wine", r"^VIN"), ("oil", r"^OLE"), ("olives", r"^OLIV"), ("figs", r"^(NI|FIC)\b"), ("cloth", r"^TELA"), ("livestock", r"^(\*21|\*22|\*23|\*85|CAP)")]
tabs = collections.defaultdict(list); dom = collections.defaultdict(set)
for t in D:
    f = {n for p in t["phrases"] for l in p["logs"] for n, rx in FAM if re.match(rx, l)}
    # fix 15:0xZ (owner 09:55 discussion): goods signs written inside ligature 'words' (SA-VIN, VIN-SU, GRA+PA, OLE+KI)
    # count for the tablet's domain too; before, SA-MI-DA-E's Zakros wine tablets showed no domain
    # second fix 15:1xZ: only real goods signs inside ligatures count (VIN, GRA, OLE, OLIV, CYP, TELA); the first version
    # also took the syllables NI and *21F inside words as 'figs' and 'livestock'
    LIG = {"VIN": "wine", "GRA": "grain", "OLE": "oil", "OLIV": "olives", "TELA": "cloth"}
    f |= {LIG[part] for p in t["phrases"] for w in p["words"] for part in re.split(r"[-+]", w) if part in LIG}
    for w in {w for p in t["phrases"] for w in p["words"]}: tabs[w].append(t); dom[w] |= f
CR = set(json.load(open(ROOT + "/data/w15_crib_defaults.json"))["contexts"])
PLACES = {"PA-I-TO", "SU-KI-RI-TA", "TU-RU-SA", "A-DI-KI-TE", "A-DI-KI-TE-TE", "I-DA", "SE-TO-I-JA", "PA-SE-JA", "KU-PA-RI", "RI-RU-MA"}
K = {"KU-RO": "TOTAL", "PO-TO-KU-RO": "TOTAL", "KI-RO": "DEFICIT"}; K.update({w: "PERSON" for w in CR if w in rec}); K.update({w: "PLACE" for w in PLACES if w in rec})
def share(w, r):
    role = dict(K); role[w] = r
    return sum(1 for t in tabs[w] if any(w in v[1] for v in violations(t, role))) / len(tabs[w])
BASE = share("KU-RO", "TOTAL")
TG = [w for w in json.load(open(ROOT + "/data/recurring_unknown_targets.json")) if sk_la(w)]
if _os.environ.get("HALF"):   # Z88 (pre-registered 18:5xZ): HALF=seed:part keeps one random half of the targets
    _sd, _pt = _os.environ["HALF"].split(":"); _T = sorted(TG); random.Random(int(_sd)).shuffle(_T); TG = sorted(_T[:len(_T) // 2] if _pt == "0" else _T[len(_T) // 2:])
WORDS = TG + ["KU-RO"]
OK = {w: {r: share(w, r) <= BASE for r, _ in ROLEKEYS} for w in WORDS}
LOREDOM = r"spice|aromatic|perfume|incense|cumin|coriander|saffron|myrrh|resin|cloth|garment|wool|linen|textile|grain|barley|wheat|emmer|flour|\bwine|grape|vessel|\bjar\b|\bjug|\bcup\b|\bbowl|\bpot\b|measure|weight|metal|copper|bronze|\btin\b|\bgold|silver" if _os.environ.get("Z76") else None
def survivors(w, skel, L):
    out = []
    for (lang, form, m, r, coms) in IDX[L].get(skel, []):
        if not OK[w][r]: continue
        if coms and dom[w] and not set(coms) & dom[w]: continue
        if LOREDOM and not re.search(LOREDOM, m, re.I): continue   # Z76 (pre-registered 16:0xZ): lore-domain meanings only
        out.append((lang, form, m, r))
    return out
signs = collections.Counter(s for w in rec for s in w.split("-") if not re.search(r"[*₃+]", s)); pool = list(signs.elements())
MINLEN = int(_os.environ.get("MINLEN", 0))   # Z87 (pre-registered 18:4xZ): drop skeletons shorter than MINLEN consonants
def stat(skel_of, L):
    S = [len(survivors(w, skel_of(w), L)) for w in TG if skel_of(w) is not None and len(skel_of(w)) >= MINLEN]
    return (sum(S) / max(len(S), 1), sum(x > 0 for x in S))
rng = random.Random(43); out = {"lexicon_entries_with_role": {L: sum(len(v) for v in IDX[L].values()) for L in IDX}, "targets_tested": len(TG), "BASE": round(BASE, 3)}
for L in _os.environ.get("LEXS", "semitic,hurrian,anatolian").split(","):
    real = stat(sk_la, L); nr, ns = [], []
    for _ in range(int(_os.environ.get("NNULL", 1000))):
        rnd = {w: sk_la("-".join(rng.choice(pool) for _ in w.split("-"))) for w in TG}
        nr.append(stat(lambda w: rnd[w], L))
        shf = {w: sk_la("-".join(rng.sample(w.split("-"), len(w.split("-"))))) for w in TG}
        ns.append(stat(lambda w: shf[w], L))
    def summ(n, i): v = [x[i] for x in n]; return round(sum(v) / len(v), 3), round(sorted(v)[int(.95 * len(v))], 3)
    out[L] = dict(mean_survivors=round(real[0], 3), targets_with_survivor=real[1],
                  random_mean_and_95=summ(nr, 0), random_targets_with_survivor=summ(nr, 1),
                  shuffled_mean_and_95=summ(ns, 0), shuffled_targets_with_survivor=summ(ns, 1),
                  p_random=round((1 + sum(x[0] >= real[0] for x in nr)) / (1 + len(nr)), 4), p_shuffled=round((1 + sum(x[0] >= real[0] for x in ns)) / (1 + len(ns)), 4))
    out[L + "_KU-RO"] = survivors("KU-RO", sk_la("KU-RO"), L)
    out[L + "_examples"] = {w: survivors(w, sk_la(w), L)[:6] for w in TG if survivors(w, sk_la(w), L)}
    print(L, out[L], "| KU-RO:", [x for x in out[L + "_KU-RO"] if x[3] == "TOTAL"][:5], flush=True)
json.dump(out, open(ROOT + "/data/z43_dictionary" + _os.environ.get("TAG", "") + ".json", "w"), indent=1, ensure_ascii=False)

# ---- subset: targets whose skeleton has 3+ consonants (pre-registered as Z44's condition)
if _os.environ.get("SUB3"):
    TG3 = [w for w in TG if len(sk_la(w)) >= 3]; sub = {}
    def stat3(skel_of, L):
        S = [len(survivors(w, skel_of(w), L)) for w in TG3 if skel_of(w) is not None and len(skel_of(w)) >= 3]
        return (sum(S) / max(len(S), 1), sum(x > 0 for x in S), len(S))
    for L in ("semitic",):
        real = stat3(sk_la, L); nr, ns = [], []
        for _ in range(1000):
            rnd = {w: sk_la("-".join(rng.choice(pool) for _ in w.split("-"))) for w in TG3}; nr.append(stat3(lambda w: rnd[w], L))
            shf = {w: sk_la("-".join(rng.sample(w.split("-"), len(w.split("-"))))) for w in TG3}; ns.append(stat3(lambda w: shf[w], L))
        sub[L] = dict(targets=len(TG3), mean_survivors=round(real[0], 3), with_survivor=real[1],
                      random_mean=round(sum(x[0] for x in nr) / len(nr), 3), p_random=round((1 + sum(x[0] >= real[0] for x in nr)) / 1001, 4),
                      shuffled_mean=round(sum(x[0] for x in ns) / len(ns), 3), p_shuffled=round((1 + sum(x[0] >= real[0] for x in ns)) / 1001, 4),
                      survivors={w: survivors(w, sk_la(w), L)[:5] for w in TG3 if survivors(w, sk_la(w), L)})
    out["subset_3plus_consonants"] = sub; json.dump(out, open(ROOT + "/data/z43_dictionary.json", "w"), indent=1, ensure_ascii=False)
    print("SUB3", {k: v for k, v in sub["semitic"].items() if k != "survivors"}); print(list(sub["semitic"]["survivors"].items())[:12])

# ---- Z50 (pre-registered 15:0xZ, owner 09:55 local: loanwords through trade / cultural exchange). Prediction of the
# 'culture word' view: borrowed words cluster in trade vocabulary. Statistic: among targets whose tablets carry goods
# signs (domain not empty), the number with 1+ surviving Semitic candidate whose meaning is in TRADE; control group:
# targets on tablets without goods signs (no enrichment expected). Nulls as in Z43 (same tablets, random / shuffled
# spellings; 1,000 each).
if _os.environ.get("Z50"):
    TRADE = r"measure|portion|weight|\bmina|shekel|talent|\bjar\b|vessel|container|\bcup\b|\bbowl|grain|barley|wheat|flour|\boil\b|\bwine|cumin|coriander|sesame|spice|saffron|\bgold|silver|copper|\btin\b|bronze|\bwool|linen|cloth|garment|tunic|textile|purple|\bdye|ivory|honey|resin|incense|myrrh|cypress|\bprice|payment|tribute|ration"
    G = [w for w in TG if dom[w]]; NG = [w for w in TG if not dom[w]]
    def trade_hits(ws, skel_of): return sum(1 for w in ws if skel_of(w) and any(re.search(TRADE, m, re.I) for (_, _, m, _) in survivors(w, skel_of(w), "semitic")))
    res = {}
    for name, ws in (("goods tablets", G), ("no goods signs", NG)):
        obs = trade_hits(ws, sk_la); nr, ns = [], []
        for _ in range(1000):
            rnd = {w: sk_la("-".join(rng.choice(pool) for _ in w.split("-"))) for w in ws}; nr.append(trade_hits(ws, lambda w: rnd[w]))
            shf = {w: sk_la("-".join(rng.sample(w.split("-"), len(w.split("-"))))) for w in ws}; ns.append(trade_hits(ws, lambda w: shf[w]))
        res[name] = dict(targets=len(ws), with_trade_survivor=obs, random_mean=round(sum(nr) / 1000, 2), p_random=round((1 + sum(x >= obs for x in nr)) / 1001, 4),
                         shuffled_mean=round(sum(ns) / 1000, 2), p_shuffled=round((1 + sum(x >= obs for x in ns)) / 1001, 4),
                         words={w: [(l, f, m) for (l, f, m, _) in survivors(w, sk_la(w), "semitic") if re.search(TRADE, m, re.I)][:4] for w in ws if sk_la(w) and any(re.search(TRADE, m, re.I) for (_, _, m, _) in survivors(w, sk_la(w), "semitic"))})
        print(name, {k: v for k, v in res[name].items() if k != "words"}, flush=True); print("  ", list(res[name]["words"].items())[:8])
    out["Z50"] = res; json.dump(out, open(ROOT + "/data/z50_trade_words.json", "w"), indent=1, ensure_ascii=False)
