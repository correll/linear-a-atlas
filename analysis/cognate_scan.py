"""Which candidate language's vocabulary does Linear A resemble more than chance? (owner's approval, 8 Dec, to use
downloaded word lists). Lexicons: ancient-scripts-datasets (Nacryos, CC BY-SA 4.0; Wiktionary, eDiAna,
Palaeolexicon) for Hittite, Luwian, Hurrian, Urartian, Hattic, Ugaritic, Phoenician, Eblaite, Proto-Semitic,
Etruscan, Lycian, Lydian; Greek forms from the Linear B–Greek cognate list of Luo, Cao & Barzilay 2019.
Kept outside the repository (/home/claude/dl/lex); only results are written here.

Every word, in Linear A or in a lexicon, is reduced to what a Linear-B-style syllabary can show:
consonant classes P T K S M N R W J (voicing and aspiration merged, l = r, ts/z = s, h and laryngeals dropped),
the vowel after each consonant, final consonants dropped, and a consonant before another consonant dropped when
it is r, n, m or s (as Linear B spelling does). Linear A words are read with Linear B values.
Match = same consonant skeleton (3+ consonants), or same skeleton of 2 consonants and same vowels.
Null: pseudo-Linear-A vocabularies (signs shuffled position by position within word length), 1,000 draws per
language; excess = real matches / mean pseudo matches. Writes data/cognate_scan.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import csv, re, json, random, collections, sys, os, unicodedata
import numpy as np, aegean
LEXDIR = "/home/claude/dl/lex/asd/data/training/lexicons/"
LANGS = {"hit": "Hittite", "xlw": "Luwian", "xhu": "Hurrian", "xur": "Urartian", "xht": "Hattic", "uga": "Ugaritic", "phn": "Phoenician",
         "xeb": "Eblaite", "sem-pro": "Proto-Semitic", "ett": "Etruscan", "xlc": "Lycian", "xld": "Lydian", "elx": "Elamite", "xce": "Celtiberian"}
SCA_MAP = {"B": "P", "P": "P", "F": "P", "D": "T", "T": "T", "G": "K", "K": "K", "Q": "K", "C": "K", "X": "K", "S": "S", "Z": "S",
           "M": "M", "N": "N", "L": "R", "R": "R", "W": "W", "V": "W", "Y": "J", "J": "J"}
VOW = set("AEIOU")
def render(s):
    """SCA-like uppercase string -> list of (consonant class, vowel or None) as a CV syllabary would show it"""
    s = s.upper().replace("TS", "S").replace("DZ", "S")
    seq = []
    for ch in s:
        if ch in VOW: seq.append(("V", ch))
        elif ch in SCA_MAP: seq.append(("C", SCA_MAP[ch]))
    while seq and seq[-1][0] == "C": seq.pop()                       # final consonants are not written
    out = []; i = 0
    while i < len(seq):
        t, x = seq[i]
        if t == "V":
            if not out or out[-1][1] is not None: out.append((None, x))
            else: out[-1] = (out[-1][0], x)
        else:
            if i + 1 < len(seq) and seq[i + 1][0] == "C" and x in "RNMS":   # r, n, m, s before a consonant are dropped
                i += 1; continue
            if out and out[-1][0] == x and out[-1][1] is None: i += 1; continue   # double consonant
            if out and out[-1][1] is None and out[-1][0] is not None: out[-1] = (out[-1][0], None)
            out.append((x, None))
        i += 1
    return [(c, v) for c, v in out if c is not None or v is not None]
STRICT = os.environ.get("SCAN_STRICT") == "1"
def key_list(syl):
    cons = tuple(c for c, _ in syl if c)
    if STRICT:                                              # consonants and vowels must both agree
        return [("CV", tuple(syl))] if len(cons) >= 2 else []
    vows = tuple(v for c, v in syl if c)
    keys = []
    if len(cons) >= 3: keys.append(("S", cons))
    if len(cons) == 2: keys.append(("SV", cons, vows))
    return keys
LA_C = {"": None, "D": "T", "T": "T", "K": "K", "Q": "K", "P": "P", "R": "R", "S": "S", "Z": "S", "M": "M", "N": "N", "W": "W", "J": "J"}
SY = re.compile(r"^([A-Z]*?)([AEIOU])([₂₃]?)$")
def la_syl(sign):
    m = SY.match(sign)
    if not m: return None
    c = m.group(1)
    if c not in LA_C: return None
    return (LA_C[c], m.group(2))
def la_vocab(corpus="lineara", keep=lambda i: True):
    V = set()
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        for w in d.words:
            if any(ch in w.text for ch in "[]?"): continue
            s = tuple(x.upper().replace("2", "₂").replace("3", "₃") for x in (w.signs or w.text.split("-")))
            if len(s) >= 2 and all(la_syl(x) for x in s): V.add(s)
    return V
def lex(code):
    rows = []
    with open(LEXDIR + code + ".tsv") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            sca = r.get("SCA") or ""
            if sca and sca != "-": rows.append((r["Word"], sca, r.get("Concept_ID") or "-"))
    return rows
GREEK = {"α": "A", "β": "B", "γ": "G", "δ": "D", "ε": "E", "ζ": "Z", "η": "E", "θ": "T", "ι": "I", "κ": "K", "λ": "L", "μ": "M", "ν": "N", "ξ": "KS",
         "ο": "O", "π": "P", "ρ": "R", "σ": "S", "ς": "S", "τ": "T", "υ": "U", "φ": "P", "χ": "K", "ψ": "PS", "ω": "O", "f": "W"}
def lb_translit(s):
    return tuple(unicodedata.name(c).split()[-1].upper() for c in s if unicodedata.name(c, "").startswith("LINEAR B SYLLABLE"))
def greek_lex(exclude=frozenset()):
    """exclude: Linear B words (sign tuples) whose Greek equivalents are left out, so that a Linear B vocabulary is
    matched only against Greek words attested in other Linear B words (held-out control)"""
    rows = []; lines = open("/home/claude/dl/lex/NeuroDecipher/data/linear_b-greek.cog").read().splitlines()[1:]
    banned = {w for line in lines for lb, g in [line.split("\t")] if lb_translit(lb) in exclude for w in g.split("|")}
    for line in lines:
        lb, g = line.split("\t")
        if lb_translit(lb) in exclude or any(w in banned for w in g.split("|")): continue
        for w in g.split("|"):
            w = "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn")
            rows.append((w, "".join(GREEK.get(c, "") for c in w), "-"))
    return rows
IPA = {"ɛ": "E", "ɔ": "O", "y": "U", "θ": "T", "ð": "D", "ɡ": "G", "ŋ": "N", "ɸ": "P", "β": "B", "ɣ": "G", "x": "K", "ʝ": "J", "ç": "K",
       "c": "K", "ɟ": "G", "ɲ": "N", "ʍ": "W", "f": "P", "v": "W", "h": "", "ʰ": "", "ː": ""}
def greek_ind():
    """Independent Ancient Greek list (2,000 words in IPA, phonetic-prior validation set of ancient-scripts-datasets),
    not drawn from Linear B"""
    rows = []
    for w in sorted(set(open("/home/claude/dl/lex/asd/data/validation_phonetic_prior/osc/known_grc.txt").read().split())):
        s = "".join(c for c in unicodedata.normalize("NFD", w.lower()) if unicodedata.category(c) != "Mn")
        rows.append((w, "".join(IPA.get(c, GREEK.get(c, c.upper() if c.isascii() and c.isalpha() else "")) for c in s), "-"))
    return rows
def index(rows):
    I = collections.defaultdict(list)
    for w, sca, gl in rows:
        for k in key_list(render(sca)): I[k].append((w, gl))
    return I
def keys_of_la(w): return key_list([la_syl(x) for x in w])
def count(V, I): return sum(1 for w in V if any(k in I for k in keys_of_la(w)))
def pseudo(V, rng):
    bylen = collections.defaultdict(list)
    for w in V: bylen[len(w)].append(list(w))
    out = set()
    for L, ws in bylen.items():
        cols = [[w[i] for w in ws] for i in range(L)]
        for c in cols: rng.shuffle(c)
        out |= {tuple(c[j] for c in cols) for j in range(len(ws))}
    return out
if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    CORP = os.environ.get("SCAN_CORPUS", "lineara")
    if CORP == "lineara": V = la_vocab()
    else:                                                     # Linear B positive control: Knossos words, cut to Linear A's vocabulary size
        MULT = float(os.environ.get("SCAN_SIZE", "1"))            # power runs: multiples of Linear A's vocabulary size
        VB = sorted(la_vocab("damos", (lambda i: i[:2] == "KN") if os.environ.get("SCAN_POOL", "KN") == "KN" else (lambda i: True)))
        V = set(random.Random(1).sample(VB, min(len(VB), int(MULT * len(la_vocab())))))
    rng = random.Random(12); P = [pseudo(V, rng) for _ in range(N)]
    res = {}
    if os.environ.get("SCAN_GREEK_ONLY"): LANGS.clear()
    langs = [(c, n, lex(c)) for c, n in LANGS.items() if os.path.exists(LEXDIR + c + ".tsv")] + [("grc", "Greek (Mycenaean-attested forms)", greek_lex())]
    langs.append(("grc-ind", "Greek, independent list (2,000 words)", greek_ind()))
    if CORP != "lineara": langs.append(("grc-ho", "Greek, held out (forms of the sampled words removed)", greek_lex(frozenset(V))))
    for code, name, rows in langs:
        I = index(rows); obs = count(V, I); null = np.array([count(p, I) for p in P])
        hits = sorted({("-".join(w), I[k][0][0], I[k][0][1]) for w in V for k in keys_of_la(w) if k in I})
        res[name] = dict(entries=len(rows), keys=len(I), matches=obs, pseudo_mean=round(float(null.mean()), 2), excess=round(obs / max(null.mean(), 0.1), 2),
                         p=float(((null >= obs).sum() + 1) / (N + 1)), examples=hits[:40])
        print(f"{name:32s} {len(rows):5d} entries  {obs:4d} matches  pseudo {null.mean():6.1f}  excess {res[name]['excess']:.2f}  p {res[name]['p']:.4f}")
    json.dump(dict(la_words=len(V), draws=N, languages=res), open(ROOT + "/data/cognate_scan%s%s.json" % ("" if CORP == "lineara" else "_lb", "_strict" if STRICT else "") + (("_x" + os.environ["SCAN_SIZE"]) if os.environ.get("SCAN_SIZE", "1") != "1" else ""), "w"), indent=1, ensure_ascii=False)
