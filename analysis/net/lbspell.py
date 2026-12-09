"""Write words of any language (given as a Latin phonemic transliteration) the way the Linear B syllabary writes Greek.
Rules (Linear B orthography, simplified): open CV syllables only; consonants merged into the Linear B series
(voiced and aspirated stops with the plain ones, except d; l with r; h dropped; b,ph,p -> p; g,kh,k -> k; th,t -> t;
z/zd/dz -> z; w and j kept); a word-final consonant is dropped; a consonant before another consonant is dropped if it
is s, m, n, r or l (as Linear B drops pre-consonantal liquids, nasals and s), otherwise written with the vowel of the
next syllable (dummy vowel); diphthongs ai/ei/oi/ui are written with the first vowel plus j (a-i -> a-ja style is not
used; the i is dropped, as Linear B usually leaves it out except before vowels); u-diphthongs keep u as w only before a
vowel. Output: tuple of upper-case syllables such as ('PA', 'RO')."""
import re, unicodedata
VOW = set("aeiou")
CMAP = [("ph", "p"), ("th", "t"), ("kh", "k"), ("ch", "k"), ("ps", "ps"), ("ks", "ks"), ("x", "ks"), ("b", "p"), ("g", "k"),
        ("l", "r"), ("h", ""), ("c", "k"), ("f", "p"), ("v", "w"), ("y", "j"), ("q", "k"), ("ž", "z"), ("š", "s"), ("ṣ", "s"),
        ("ś", "s"), ("ṭ", "t"), ("ḫ", "k"), ("ḥ", "k"), ("ʿ", ""), ("ʾ", ""), ("'", ""), ("ʃ", "s"), ("ʒ", "z"), ("θ", "t"),
        ("χ", "k"), ("φ", "p"), ("ʔ", ""), ("ː", ""), ("ɡ", "g"), ("ɛ", "e"), ("ɔ", "o"), ("ə", "e"), ("ɨ", "i"), ("ṯ", "t"), ("ḏ", "d"), ("ẓ", "z"), ("ġ", "k"), ("ḳ", "k"), ("ŋ", "n"), ("ı", "i"), ("ø", "o"), ("æ", "e"), ("ð", "d"), ("þ", "t")]
def normalise(w):
    w = w.lower()
    for a, b in CMAP: w = w.replace(a, b)
    w = "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn")
    for a, b in CMAP: w = w.replace(a, b)
    w = re.sub(r"[^a-z]", "", w)
    # long vowels and vowel letters outside aeiou already removed; collapse doubled consonants and vowels
    w = re.sub(r"([^aeiou])\1+", r"\1", w); w = re.sub(r"([aeiou])\1+", r"\1", w)
    return w
DROP_CODA = set("smnr")
def lbspell(word):
    w = normalise(word)
    if not w or not any(c in VOW for c in w): return ()
    # diphthongs: drop the second element i/u before a consonant or word end
    w = re.sub(r"([aeo])i(?=[^aeiou]|$)", r"\1", w)
    syl, i, n = [], 0, len(w)
    pending = ""   # consonants waiting for a vowel
    while i < n:
        c = w[i]
        if c in VOW:
            on = pending[-1] if pending else ""
            # earlier consonants of a cluster: s, m, n, r dropped, stops written with this vowel (dummy)
            for x in pending[:-1]:
                if x not in DROP_CODA: syl.append(x + c)
            syl.append(on + c); pending = ""
        else:
            pending += c
        i += 1
    # word-final consonants dropped
    return tuple(s.upper() for s in syl)
if __name__ == "__main__":
    for w in ["anthropos", "basileus", "poimenes", "khalkos", "Alexandros", "teukhea", "Atreides", "polemos"]: print(w, "-".join(lbspell(w)))
