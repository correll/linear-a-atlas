"""Corrections to the transliteration field ('reading', from lineara.xyz) of data/objects.json, each backed by the
object's own sign string and by Younger's edition (after GORILA). Applied by analysis/build_site_data.py and by running
this file (idempotent). The original value is kept in 'reading_original'. Writes data/corpus_corrections.json.
1. Commodity labels: the transliteration renders the undeciphered commodity signs *304 and *308 as 'olive oil'.
   GORILA and Younger keep them as *304 and *308 (Salgarella 2024: an unidentified commodity, perhaps a cereal).
2. Numbers where the transliteration disagrees with the sign string and Younger's edition agrees with the sign string
   (analysis/co/numeral_check.py, analysis/co/edition_check.py).
3. Signs: HT 17's RA-*164-TI carries a private-use character (U+FD1EB) for *164 in the source (found by the SigLA
   cross-check, 9 Dec; SigLA and HT 19 have *164)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re
SIGNS = {"\U000fd1eb": "*164"}
def fix_signs(w):
    for a, b in SIGNS.items(): w = w.replace(a, b)
    return w
NUMBERS = {"HT107": (84, 86), "HT127b": (291, 292), "HT131b": (451, 452), "TY2": (82, 84)}
LABELS = ["olive oil", "olives", "grain", "figs", "wine", "cyperus", "men", "women", "sheep", "goats", "pigs", "cattle", "cloth", "wool", "spice",
          "liquid?", "talent", "vinegar", "fodder?", "double mina"]
EXPECT = {"GRA": "grain", "OLE": "olive oil", "OLIV": "olives", "NI": "figs", "VIN": "wine", "CYP": "cyperus", "*304": "olive oil", "*308": "olive oil",
          "QA2": "liquid?", "MI": "liquid?", "*118": "talent", "*131C": "vinegar", "*171": "fodder?"}
def expect(x): return {EXPECT.get(x.split("+")[0]), x} - {None}
def align(r, lg):
    """Longest common subsequence of the object's sign string and the labels (or literal sign names) in its
    transliteration, a label matching a sign only where it is the label the transliteration uses for that sign."""
    pat = re.compile("|".join(re.escape(t) for t in sorted(set(LABELS) | set(lg), key=len, reverse=True)))
    T = list(pat.finditer(r)); n, m = len(lg), len(T); D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            D[i][j] = max(D[i + 1][j], D[i][j + 1], (1 + D[i + 1][j + 1]) if T[j].group(0) in expect(lg[i]) else 0)
    i = j = 0; pairs = []
    while i < n and j < m:
        if T[j].group(0) in expect(lg[i]) and D[i][j] == 1 + D[i + 1][j + 1]: pairs.append((lg[i], T[j])); i += 1; j += 1
        elif D[i + 1][j] >= D[i][j + 1]: i += 1
        else: j += 1
    return pairs
def fix(o):
    notes = []
    r = o.get("reading_original") or o.get("reading") or ""; new = r
    lg = [x for x in (o.get("logograms") or "").split() if x != "[?]"]
    parts = []; last = 0
    for x, m in align(r, lg):
        base = x.split("+")[0]
        if base in ("*304", "*308") and m.group(0) == "olive oil":
            parts.append(r[last:m.start()] + base); notes.append(f"{base} was rendered 'olive oil'"); last = m.end()
    new = "".join(parts) + r[last:]
    if fix_signs(new) != new: notes.append("private-use character read as *164 (as SigLA and HT 19)"); new = fix_signs(new)
    if o["id"] in NUMBERS:
        a, b = NUMBERS[o["id"]]
        new2 = re.sub(rf"(?<![\d.]){a}(?![\d])", str(b), new, count=1)
        if new2 != new: notes.append(f"number {a} corrected to {b} (sign string and Younger's edition)"); new = new2
    return new, notes
def patch_numbers(d):
    """Correct the numeral tokens (NUMBERS) and stray sign characters (SIGNS) of an aegean document in place."""
    for t in d.tokens:
        if t.kind.value == "word" and fix_signs(t.text) != t.text:
            try: t.text = fix_signs(t.text)
            except AttributeError: object.__setattr__(t, "text", fix_signs(t.text))
    if d.id in NUMBERS:
        a, b = NUMBERS[d.id]
        for t in d.tokens:
            if t.kind.value == "numeral" and t.text == str(a):
                try: t.text = str(b)
                except AttributeError: object.__setattr__(t, "text", str(b))
                break
    return d
def load_lineara():
    import aegean
    return [patch_numbers(d) for d in aegean.load("lineara")]
def apply(objs):
    log = {}
    for o in objs:
        if (o.get("scribe") or "").startswith("H Wc "): o["scribe"] = "K" + o["scribe"]   # Khania roundels 2009, 2014-2017: the first letter is missing in the corpus
        new, notes = fix(o)
        if o.get("words") and fix_signs(o["words"]) != o["words"]: o["words"] = fix_signs(o["words"])
        if notes:
            o.setdefault("reading_original", o.get("reading")); o["reading"] = new; o["reading_corrections"] = notes; log[o["id"]] = notes
    return log
if __name__ == "__main__":
    p = ROOT + "/data/objects.json"; objs = json.load(open(p)); log = apply(objs)
    json.dump(objs, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
    json.dump(log, open(ROOT + "/data/corpus_corrections.json", "w"), indent=1, ensure_ascii=False)
    print(len(log), "objects corrected"); [print(" ", k, v) for k, v in list(log.items())[:30]]
