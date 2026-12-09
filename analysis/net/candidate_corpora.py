"""Word-type corpora for the candidate-language tests: Linear A, Linear B (Knossos, Pylos), and other languages written
the way Linear B writes Greek (analysis/net/lbspell.py). C maps a corpus name to its sorted word types (tuples of
sign values); KIND says what sort of corpus it is. Inputs outside the repository: LEX (linear-a-lexicons).
Sources (texts stay outside the repository; only statistics enter data/): Iliad, Perseus Digital Library (Greek text,
CC BY-SA); Hebrew Bible (Genesis, Exodus, Deuteronomy, 1 Kings, Isaiah), Open Scriptures morphhb (CC BY 4.0);
Hittite texts, Hethitologie Portal Mainz glossed export; Universal Dependencies treebanks (Basque BDT, Turkish IMST,
Finnish TDT, Hungarian Szeged, Latin Perseus, Akkadian RIAO, Indonesian GSD, Georgian GLC, Arabic PADT, Tamil TTB,
Coptic Scriptorium; licences as given by each treebank); lemma lists: Melchert's Cuneiform Luvian Lexicon (eDiAna
lemma list), and the ancient-scripts-datasets lexicons (Wiktionary/WikiPron) for Hittite, Etruscan, Ugaritic,
Elamite and Proto-Semitic; Eteocypriot from the Cypriot syllabary corpus in pyaegean (Amathus)."""
import os, sys, json, math, random, collections, re, csv
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
LEX = os.environ.get("LEX") or os.path.join(os.path.dirname(ROOT), "linear-a-lexicons")
sys.path.insert(0, ROOT + "/analysis/net")
from lbspell import lbspell
import aegean
def wt(d):
    out = set()
    for t in d.tokens:
        if t.kind.value != "word" or any(c in t.text for c in "[]?⸤⸥⌞⌟̣*"): continue
        s = tuple(x.upper().replace("₂", "2").replace("₃", "3") for x in t.text.split("-"))
        if len(s) >= 2 and all(x.isalnum() for x in s): out.add(s)
    return out
def spelled(words):
    return sorted({t for t in (lbspell(w) for w in words) if len(t) >= 2})
C, KIND = {}, {}
C["Linear A"] = sorted(set().union(*[wt(d) for d in aegean.load("lineara")])); KIND["Linear A"] = "target"
for a in ("KN", "PY"):
    C[f"Linear B {a}"] = sorted(set().union(*[wt(d) for d in aegean.load("damos") if d.id.startswith(a)])); KIND[f"Linear B {a}"] = "known answer"
C["Greek (Iliad), respelled"] = sorted({tuple(w.split("-")) for w in json.load(open(LEX + "/lbspelled/greek_iliad_lb.json"))}); KIND["Greek (Iliad), respelled"] = "running text, pipeline check"
C["Hebrew (5 books), respelled"] = sorted({tuple(w.split("-")) for w in json.load(open(LEX + "/lbspelled/hebrew_lb.json"))}); KIND["Hebrew (5 books), respelled"] = "running text"
C["Hebrew, prefixes and suffixes split off"] = sorted({tuple(w.split("-")) for w in json.load(open(LEX + "/lbspelled/hebrew_split_lb.json"))}); KIND["Hebrew, prefixes and suffixes split off"] = "running text, word-division control"
import glob as _g
for f in sorted(_g.glob(LEX + "/lbspelled/ud_*_lb.json")):
    lang = os.path.basename(f)[3:-8].capitalize()
    C[f"{lang} (UD treebank), respelled"] = sorted({tuple(w.split("-")) for w in json.load(open(f))}); KIND[f"{lang} (UD treebank), respelled"] = "running text, Universal Dependencies"
hit = []
for r in csv.DictReader(open(LEX + "/hittite_hpm_glossed.csv")):
    t = r.get("translit") or ""
    if not t or re.search(r"[A-Z]|[\[\]⸢⸣\d.?x]", t.replace("-", "")): continue
    hit.append(t)
C["Hittite (Hethitologie Portal texts), respelled"] = spelled(hit); KIND["Hittite (Hethitologie Portal texts), respelled"] = "running text"
def tsv(f, col="Word"):
    return [r[col] for r in csv.DictReader(open(LEX + "/" + f), delimiter="\t") if r.get(col)]
for name, f, col in (("Hittite lemmas", "lexicon_hit.tsv", "Word"), ("Etruscan lemmas", "lexicon_ett.tsv", "IPA"), ("Ugaritic lemmas", "lexicon_uga.tsv", "Word"),
                     ("Elamite lemmas", "lexicon_elx.tsv", "Word"), ("Proto-Semitic roots", "lexicon_sem-pro.tsv", "Word")):
    C[name] = spelled(tsv(f, col)); KIND[name] = "lemma list"
luw = [l.split("\t")[1].split("‘")[0].split("/")[0].strip() for l in open(LEX + "/cll_lemmata.tsv") if "\t" in l]
C["Luwian lemmas (CLL)"] = spelled(luw); KIND["Luwian lemmas (CLL)"] = "lemma list"
# Eteocypriot (Amathus) is already syllabic: Cypriot l -> r, and a final dead-e syllable dropped as Linear B would
def cyp(w):
    t = tuple(x.upper().replace("L", "R") for x in w.split("-"))
    return t[:-1] if len(t) >= 3 and t[-1] in ("SE", "NE", "RE", "KE") else t
def cyp_types(site):
    T = set()
    for d in aegean.load("cypriot"):
        if d.meta.site != site: continue
        for t in d.tokens:
            w = t.text.rstrip(".").lower() if t.kind.value == "word" else ""
            if re.fullmatch(r"[a-z₂₃]+(-[a-z₂₃]+)+", w) and ".." not in w: T.add(w)
    return sorted(T)
C["Eteocypriot (Amathus)"] = sorted({cyp(w) for w in cyp_types("Amathus") if len(cyp(w)) >= 2}); KIND["Eteocypriot (Amathus)"] = "inscriptions"
