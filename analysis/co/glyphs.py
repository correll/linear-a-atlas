"""Linear A signs (Unicode) for a transliterated word or sign, from pyaegean's sign list (label -> glyph).
glyphs('KU-RO') -> '𐘓𐘶'; unknown parts are left out and reported by glyphs(..., strict=True) as None."""
import os, json, re
import aegean
_S = json.load(open(os.path.join(os.path.dirname(aegean.__file__), "data/bundled/lineara/signs.json")))
G = {}
for s in _S:
    G.setdefault(s["label"].upper(), s["glyph"])
def _key(p):
    p = p.upper().replace("₂", "2").replace("₃", "3").replace("ʹ", "")
    return p
def sign(p):
    k = _key(p)
    if k in G: return G[k]
    m = re.fullmatch(r"\*(\d+)([A-Z]?)", k)
    if m:
        for c in (f"A{m.group(1)}{m.group(2)}", f"AB{int(m.group(1)):03d}{m.group(2)}", f"A{m.group(1)}"):
            if c in G: return G[c]
    if "+" in k:
        parts = [sign(x) for x in k.split("+")]
        if all(parts): return "".join(parts)
    return None
def glyphs(word, strict=False):
    parts = [sign(p) for p in re.split(r"-", word) if p]
    if strict and not all(parts): return None
    return "".join(p for p in parts if p)
if __name__ == "__main__":
    for w in ("KU-RO", "PA₃-NI", "SA-RA₂", "A-TA-I-*301-WA-JA", "*21F-TU-NE", "DA-SI-*118", "VIN", "*304", "MA+RU", "*559", "GRA+PA"):
        print(w, glyphs(w), glyphs(w, True))
