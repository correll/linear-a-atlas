"""Internal check: do the numbers in the transliteration ('reading') equal the numbers written in the Unicode
glyph string of the same object (Aegean numerals U+10107-U+10133)? A mismatch is a transcription error in one of the
two fields. Writes data/numeral_check.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections
def val(c):
    o = ord(c)
    if 0x10107 <= o <= 0x10133:
        k = o - 0x10107; return (k % 9 + 1) * 10 ** (k // 9)
    return None
def glyph_numbers(g):
    out = []; cur = 0; on = False
    for c in g:
        v = val(c)
        if v is not None: cur += v; on = True
        else:
            if on: out.append(cur)
            cur = 0; on = False
    if on: out.append(cur)
    return out
def reading_numbers(r):
    return [int(t) for t in re.split(r"\s+", r) if re.fullmatch(r"\d+", t)]
if __name__ == "__main__":
    O = json.load(open(ROOT + "/data/objects.json")); res = {}; C = collections.Counter()
    for o in O:
        g, r = o.get("glyphs") or "", o.get("reading") or ""
        G, R = glyph_numbers(g), reading_numbers(r)
        if not G and not R: continue
        C["with numbers"] += 1
        if collections.Counter(G) == collections.Counter(R): C["agree"] += 1; continue
        if sorted(G) != sorted(R):
            only_g = list((collections.Counter(G) - collections.Counter(R)).elements()); only_r = list((collections.Counter(R) - collections.Counter(G)).elements())
            res[o["id"]] = dict(glyphs_only=only_g, reading_only=only_r, n_glyph=len(G), n_reading=len(R)); C["differ"] += 1
    json.dump(res, open(ROOT + "/data/numeral_check.json", "w"), indent=1)
    print(dict(C)); [print(" ", k, v) for k, v in list(res.items())[:40]]
