"""Plan P3: one run per language hypothesis with meaning-constrained matching (co/language_test.py). Glossed word
lists of candidate languages (ancient-scripts-datasets, Nacryos 2026, CC BY-SA 4.0: Wiktionary, eDiAna, Palaeolexicon;
kept outside the repository in ~/Downloads/linear-a-lexicons): Hittite, Luwian, Hurrian, Urartian, Ugaritic,
Proto-Semitic, Etruscan, Lycian, Elamite; Greek = Dodson's lexicon; Hebrew = Strong's dictionary; Akkadian = Oracc
lemmas with translations (ANEE Lexical Portal dataset). For each list:
  control  Linear B terms with their fine semantic fields: only Greek should stand out;
  test     Linear A terms (kind at 80%+ in the evidence store) with coarse fields.
Score = form-matched terms whose matched word has a gloss in the term's field; null = fields shuffled among the terms
(10,000). Lists differ greatly in size, so each row also gives the number of glossed entries.
Writes data/language_hyp.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, csv, sys, collections, os, re
sys.path.insert(0, ROOT + "/analysis/co")
import language_test as LT
LEX = os.path.expanduser(os.environ.get("ATLAS_LEX", "~/mnt/Downloads/linear-a-lexicons"))
NAMES = {"hit": "Hittite", "xlw": "Luwian", "xhu": "Hurrian", "xur": "Urartian", "uga": "Ugaritic", "sem-pro": "Proto-Semitic", "ett": "Etruscan", "xlc": "Lycian", "elx": "Elamite"}
def tsv_index(code):
    I = collections.defaultdict(list); n = 0; p = os.path.join(LEX, f"lexicon_{code}.tsv")
    if not os.path.exists(p) or os.path.getsize(p) < 1000: return None, 0
    for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"):
        gl = (r.get("Concept_ID") or "").replace("_", " "); sca = r.get("SCA") or ""
        if gl in ("", "-", "(unknown)") or sca in ("", "-"): continue
        n += 1
        for k in LT.key_list(LT.render(sca)): I[k].append((r["Word"], gl))
    return I, n
def hebrew_index():
    """Strong's Hebrew dictionary (1894, public domain; JSON by Open Scriptures, CC BY-SA): 8,674 lemmas with
    transliteration and glosses. Biblical Hebrew stands in for West Semitic as later Greek stands in for Mycenaean."""
    import unicodedata
    p = os.path.join(LEX, "strongs_hebrew.js")
    if not os.path.exists(p): return None, 0
    s = open(p, encoding="utf-8").read(); s = s[s.index("{", s.index("var strongsHebrewDictionary")):s.rindex("}") + 1]
    D = json.loads(s); I = collections.defaultdict(list)
    for e in D.values():
        x = "".join(c for c in unicodedata.normalize("NFD", (e.get("xlit") or "").lower()) if unicodedata.category(c) != "Mn")
        for a, b in (("ch", "k"), ("sh", "s"), ("ts", "s"), ("th", "t"), ("ph", "p"), ("kh", "k"), ("y", "j")): x = x.replace(a, b)
        sca = "".join(c for c in x.upper() if c.isalpha() and c.isascii() and c != "H")
        gl = (e.get("strongs_def") or "") + "; " + (e.get("kjv_def") or "")
        for k in LT.key_list(LT.render(sca)): I[k].append((e.get("xlit"), gl))
    return I, len(D)
def akkadian_index():
    """Akkadian lemmas with English translations from Oracc, as collected in the ANEE Lexical Portal dataset
    (University of Helsinki, Zenodo 4646662, CC BY-SA 3.0): dictionary forms only (logograms and proper names left out)."""
    import unicodedata
    p = os.path.join(LEX, "anee", "wordsWithTranslation")
    if not os.path.exists(p): return None, 0
    I = collections.defaultdict(list); n = 0
    for line in open(p, encoding="utf-8"):
        if "\t" not in line: continue
        w, gl = line.rstrip("\n").split("\t", 1)
        if not w or not w[0].islower() or "." in w or "-" in w: continue
        x = w.lower().replace("š", "s").replace("ṣ", "s").replace("ṭ", "t").replace("ḫ", "k").replace("h", "k").replace("q", "k").replace("y", "j")
        x = "".join(c for c in unicodedata.normalize("NFD", x) if unicodedata.category(c) != "Mn")
        sca = "".join(c for c in x.upper() if c.isalpha() and c.isascii()); n += 1
        for k in LT.key_list(LT.render(sca)): I[k].append((w, gl))
    return I, n
def kaikki_index(lang):
    """Wiktionary entries extracted by kaikki.org (CC BY-SA), reduced in the browser to word, romanization, part of
    speech and gloss: larger than the asd lists for Hittite (515) and Ugaritic (1,108)."""
    import unicodedata
    p = os.path.join(LEX, f"kaikki_{lang}.tsv")
    if not os.path.exists(p): return None, 0
    I = collections.defaultdict(list); n = 0
    for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"):
        rom = (r.get("romanization") or r.get("word") or "").lower(); gl = r.get("gloss") or ""
        if not rom or not gl or (r.get("pos") or "") in ("name", "character", "symbol"): continue
        x = rom
        for a, b in (("š", "s"), ("ṣ", "s"), ("ṯ", "s"), ("ś", "s"), ("ṭ", "t"), ("ḫ", "k"), ("ḥ", "k"), ("ġ", "g"), ("ẓ", "s"), ("ḏ", "d"), ("q", "k"), ("y", "j"), ("h", "k")): x = x.replace(a, b)
        x = "".join(c for c in unicodedata.normalize("NFD", x) if unicodedata.category(c) != "Mn")
        sca = "".join(c for c in x.upper() if c.isalpha() and c.isascii())
        if len(sca) < 2: continue
        n += 1
        for k in LT.key_list(LT.render(sca)): I[k].append((rom, gl))
    return I, n
DE_EN = [  # German gloss words -> English keywords that the field regexes (language_test.KEYS) recognise
 (r"ganz|gesamt|Summe|alle[sr]?\b", "all whole total"), (r"schuld|fehlen|Mangel", "owe debt lack"),
 (r"\bgeben|Gabe|schenk|zahl|Lohn|bring|liefer|kauf|Preis|wiegen|wägen", "give gift pay bring buy price weigh"),
 (r"Feld|\bLand\b|Acker|säen|Saat|besitz|Grundstück|bauen", "land field sow seed possess built"),
 (r"Schmied|Hirt|Weber|Walker|Bote|Wächter|Biene|Honig|Ruderer|Handwerker|Arbeiter", "smith shepherd weaver fuller messenger keeper bee honey rower craftsman worker"),
 (r"König|Herr\b|Herrscher|Fürst|Statthalter|Volk|Ältest|\bRat\b|Befehlshaber|königlich", "king lord ruler chief governor people elder council commander royal"),
 (r"Knabe|Junge|Mädchen|Kind|Sohn|Tochter|Jüngling|Sklav|Diener|Magd", "boy girl child son daughter youth slave servant"),
 (r"Gott|Göttin|göttlich|Priester|heilig|Herrin|Tempel|verehr", "god goddess divine priest priestess holy lady temple worship"),
 (r"Stoff|Kleid|Gewand|Bronze|Kupfer|Öl\b|Olive|Leinen|Flachs|Wolle|Elfenbein|Gewürz|Purpur|\brot\b", "cloth garment bronze copper oil olive linen flax wool ivory spice purple red"),
 (r"\bRad\b|Wagen|Tisch|Schemel|Schwert|Becher|Gefäß|Helm|Zügel", "wheel chariot table footstool sword cup vessel helmet rein"),
 (r"\bneu|\balt\b|groß|klein|\bjung|weiß|\bfrei|besser|bemalt|jährlich", "new old great large small young white free better painted yearly"),
 (r"Monat|\bJahr|Mond", "month year moon"),
 (r"\bvon\b|\bbei\b|\bmit\b|haben|halten|\bund\b|nicht|\bauf\b|über|\bfür\b|\bweil\b|unter|\bnach\b|\btun\b|arbeiten", "from by with have hold and not upon over for because among after do work"),
 (r"Stadt|Dorf|Berg|\bOrt\b|Fluss", "city village mountain place river")]
def cll_index():
    """Melchert, Cuneiform Luvian Lexicon (1993; online version 2001, free reproduction allowed by the author): 623
    lemmata with an English meaning parsed from the PDF in ~/Downloads/linear-a-lexicons (local cll_lemmata.tsv, same
    line format as the eDiAna list); lemmata glossed '?' and rejected (bracketed) ones are left out."""
    return ediana_index("cll_lemmata.tsv")
def ediana_index(fname="ediana_lemmata_all.tsv"):
    """eDiAna (LMU Munich, remake site, read 9 Dec 2026): 3,799 lemmata of the minor Anatolian languages (Cuneiform and
    Hieroglyphic Luwian, Lycian A and B, Lydian, Palaic, Carian, ...) with their English meanings, from the lemma list
    pages (local copy ediana_lemmata_all.tsv). Lemmata glossed '(unknown)' are left out."""
    import unicodedata
    p = os.path.join(LEX, fname)
    if not os.path.exists(p): return None, 0
    I = collections.defaultdict(list); n = 0
    for line in open(p, encoding="utf-8"):
        m = re.match(r"\S+\t(.+?) ‘(.+)’", line.strip())
        if not m: continue
        lem, gl = m.group(1), m.group(2)
        if "unknown" in gl or lem.startswith("*"): continue
        x = re.sub(r"\(.*?\)|[-=.\d]", "", lem.lower().split()[0])
        for a, b in (("š", "s"), ("ś", "s"), ("ẽ", "e"), ("ã", "a"), ("ñ", "n"), ("ḫ", "k"), ("h", "k"), ("q", "k"), ("y", "j"), ("τ", "t"), ("χ", "k")): x = x.replace(a, b)
        x = "".join(c for c in unicodedata.normalize("NFD", x) if unicodedata.category(c) != "Mn")
        sca = "".join(c for c in x.upper() if c.isalpha() and c.isascii())
        if len(sca) < 2: continue
        n += 1
        for k in LT.key_list(LT.render(sca)): I[k].append((lem, gl))
    return I, n
def hittite_hpm_index():
    """Hittite word forms with German meanings from 7,099 glossed texts of the Hethitologie Portal Mainz (Zenodo
    14266302, CC BY 4.0). Syllabically written forms only (Sumerograms and Akkadograms left out); the German meaning is
    mapped to English field keywords (DE_EN) so the same field test applies. Inflected forms are kept as attested."""
    import unicodedata
    p = os.path.join(LEX, "hittite_hpm_glossed.csv")
    if not os.path.exists(p): return None, 0
    I = collections.defaultdict(list); seen = set()
    for r in csv.DictReader(open(p, encoding="utf-8")):
        tr = re.sub(r"\{[^}]*\}|[\[\]⸢⸣<>()!?*]", "", r.get("translit") or ""); de = (r.get("trans_de") or "").strip()
        if not tr or not de or re.search(r"[A-ZŠḪ]", tr) or (tr, de) in seen: continue
        seen.add((tr, de))
        x = tr.lower().replace("-", "").replace("š", "s").replace("ḫ", "k").replace("h", "k").replace("q", "k").replace("y", "j")
        x = "".join(c for c in unicodedata.normalize("NFD", x) if unicodedata.category(c) != "Mn")
        sca = "".join(c for c in x.upper() if c.isalpha() and c.isascii())
        if len(sca) < 2: continue
        en = " ".join(e for pat, e in DE_EN if re.search(pat, de, re.I))
        for k in LT.key_list(LT.render(sca)): I[k].append((tr, de + " [" + en + "]"))
    return I, len(seen)

if __name__ == "__main__":
    FINE = dict(LT.KEYS); TB = {w: f for f, s in LT.FIELD.items() for w in s.split()}
    COARSE = {"LA transaction": "|".join(FINE[k] for k in ("total, so much", "owed, not delivered", "delivery, payment, allocation")),
              "LA religious": "|".join(FINE[k] for k in ("deity, cult", "delivery, payment, allocation")),
              "LA place": r"\b(city|town|village|mountain|place|land|river)\b"}
    led = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
    TA = {w: "LA " + x["kind"] for w, x in led.items() if x["posterior"] >= .8 and x["kind"] in ("transaction", "religious", "place")}
    # wide term set (fixed in advance, 8 Dec): adds every word found only on offering objects (field: religious) and
    # every word the combined kind model calls a transaction term (field: transaction); noisier but four times larger
    WIDE = dict(TA)
    for w, x in json.load(open(ROOT + "/data/offering_classes.json"))["words"].items(): WIDE.setdefault(w, "LA religious")
    for w, k in json.load(open(ROOT + "/data/combined_kinds.json"))["lexicon"].items():
        if k == "transaction" and "-" in w: WIDE.setdefault(w, "LA transaction")
    for w, x in led.items():
        if x["kind"] == "place" and x["posterior"] >= .5: WIDE.setdefault(w, "LA place")
    lists = [("Greek (Dodson)", LT.greek_index(), 5408), ("Hebrew (Strong)",) + hebrew_index(), ("Akkadian (Oracc)",) + akkadian_index(), ("Hittite (Wiktionary)",) + kaikki_index("Hittite"), ("Hittite (HPM glossed texts)",) + hittite_hpm_index(), ("Ugaritic (Wiktionary)",) + kaikki_index("Ugaritic"), ("Luwian, Lycian, Lydian, Palaic (eDiAna)",) + ediana_index(), ("Cuneiform Luwian (Melchert CLL 1993)",) + cll_index()] + [(NAMES[c],) + tsv_index(c) for c in NAMES]
    only = os.environ.get("ONLY")
    if only: lists = [x for x in lists if only.lower() in x[0].lower()]; prev = json.load(open(ROOT + "/data/language_hyp.json"))
    out = {"linear_a_terms": len(TA), "linear_b_terms": len(TB), "languages": {}}
    if only: out["languages"] = prev["languages"]
    for name, I, n in lists:
        if I is None: out["languages"][name] = "list not available"; print(name, "not available"); continue
        LT.KEYS.clear(); LT.KEYS.update(FINE); b = LT.run(TB, I)
        LT.KEYS.clear(); LT.KEYS.update(COARSE); a = LT.run(TA, I); wd = LT.run(WIDE, I)
        out["languages"][name] = dict(glossed_entries=n, linear_b=b, linear_a=a, linear_a_wide=wd)
        print(f"   wide: {wd['terms']} terms, fits {wd['meaning_fits']}/{wd['with_a_form_match']} shuffled {wd['shuffled_mean']:.2f} p {wd['p']:.3f}")
        print(f"{name:16s} entries {n:5d} | LB fits {b['meaning_fits']:2d}/{b['with_a_form_match']:3d} shuffled {b['shuffled_mean']:5.2f} p {b['p']:.4f} | LA fits {a['meaning_fits']}/{a['with_a_form_match']} shuffled {a['shuffled_mean']:.2f} p {a['p']:.3f} {a['examples'][:4]}")
    json.dump(out, open(ROOT + "/data/language_hyp.json", "w"), indent=1, ensure_ascii=False)
