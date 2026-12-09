"""Token hygiene for the constraint optimisation. The corpus tokenises some sign groups as 'words' that are goods or
vessel signs, alone or with syllables attached: *411-VS (a vessel sign), *815-SU-PA3-RA (vessel sign + its name written
out), SA-VIN, PU-VIN, I-GRA+PA (a syllable beside a goods sign), ligatures with '+'. They are not unknown words:
  'sign'           every part is a goods/vessel sign or a ligature: a logogram, to be left out of word counts;
  'sign with name' a vessel or goods sign with 2+ syllables attached: the syllables name or qualify the goods
                   (HT 31's vessel names are read this way since Gordon 1957 and in every edition since);
  'sign with mark' a goods sign with one syllable: a variety mark, as in the ligatures.
Logograms: VS, VIN, OLE, OLIV, GRA, CYP, VIR, AROM, TELA, FIC, any part with '+', and sign numbers *4xx-*9xx (the
*3xx range holds undeciphered syllabograms and is treated as syllabic)."""
import re
# Sign groups that the corpus writes as words but the editions read as the wool monogram MA+RU (GORILA A 559, the
# forerunner of Linear B *145 LANA; Greek mallos) with a sign beside it: HT 24a (Younger's edition: KI MA+RU, MA+RU ME).
MONOGRAM_WORDS = {"KI-MA-RU": "the wool sign MA+RU with KI", "MA-RU-ME": "the wool sign MA+RU with ME", "MA-RU": "the wool sign MA+RU"}
LOGO = re.compile(r"^(VS|VIN[a-z]?|OLE|OLIV|GRA|CYP|VIR|AROM|TELA|FIC|\*[4-9]\d\d[A-Z]*|.*\+.*)$")
def sign_class(word):
    if word in MONOGRAM_WORDS: return "sign"
    parts = word.split("-"); lg = [bool(LOGO.match(p)) for p in parts]
    if not any(lg): return None
    syl = len(parts) - sum(lg)
    return "sign" if syl == 0 else "sign with name" if syl >= 2 else "sign with mark"
if __name__ == "__main__":
    import aegean, collections
    c = collections.Counter(); ex = collections.defaultdict(list)
    for d in aegean.load("lineara"):
        for t in d.tokens:
            if t.kind.value == "word" and "-" in t.text and sign_class(t.text):
                k = sign_class(t.text); c[k] += 1
                if t.text not in ex[k]: ex[k].append(t.text)
    print(dict(c)); [print(k, len(v), v[:25]) for k, v in ex.items()]
