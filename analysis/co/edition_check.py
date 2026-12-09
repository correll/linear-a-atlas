"""Compare every object of our corpus with Younger's online edition of the Linear A texts (after GORILA; 2024 version,
academia.edu). The edition's text is read from a local copy outside the repository (../linear-a-papers/txt/
Younger_2024_LA_texts_*.txt); only derived facts are written: the GORILA reference, Schoep's document type, the
scribe, and which words and numbers differ between the two. Writes data/edition_check.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, glob
SRC = _os.path.join(_os.path.dirname(ROOT), "linear-a-papers", "txt")
HEAD = re.compile(r"\b([A-Z]{2,4}(?:\(\?\))?(?: [A-Z][a-z]{1,2})? <?\d+[a-z]?>?(?:\+\d+)*),? (?:(?![A-Z]{2,4}(?:\(\?\))?(?: [A-Z][a-z]{1,2})? <?\d)[^\n]){0,60}?\([^()\n]{1,60}\) ?\(?(?:GORILA|CMS|Kar|[A-Z][a-z]+ \d{4})")
SUB = str.maketrans("₂₃", "23")
SYL = r"(?:\*\d{2,3}[a-z]?|[A-Z]{1,3}\d?[fm]?)"
WORD = re.compile(rf"(?<![\w*\-\]\[]){SYL}(?:-{SYL})+(?![\w\-\[])")
def norm_id(s): return re.sub(r"[<>\s]", "", s)
def norm_w(w): return w.translate(SUB).upper().replace("QIF", "*21F").replace("QIM", "*21M")
def entries():
    E = {}
    for fn in sorted(glob.glob(SRC + "/Younger_2024_LA_texts_*.txt")):
        T = open(fn).read(); H = list(HEAD.finditer(T))
        for a, b in zip(H, H[1:] + [None]):
            seg = T[a.start(): b.start() if b else a.start() + 6000]
            k = norm_id(a.group(1))
            if len(seg) > len(E.get(k, "")): E[k] = seg
    return E
def facts(seg):
    g = re.search(r"GORILA ([IVX]+): ?([\d\-]+)", seg); s = re.search(r"Schoep 2002, type ([IVab]+)", seg); sc = re.search(r"([A-Z]{2}) Scribe (\d+)", seg)
    words = {norm_w(w) for w in WORD.findall(seg)}
    nums = [int(x) for x in re.findall(r"(?<![\w.*+\-/])(\d{1,4})(?![\w.\-/:])", seg.split("side.line")[-1])]
    kuro = [int(x) for x in re.findall(r"KU-RO[^0-9\n]{0,40}?(\d{1,4})", seg)]
    seal = re.search(r"seal impression: (AT \d+[a-z]?)(?: \(= (CMS [IVX]+,? ?\d* no\. \d+))?", seg)
    return dict(seal=(seal.group(1) + (" = " + seal.group(2) if seal.group(2) else "")) if seal else None, gorila=f"GORILA {g.group(1)}: {g.group(2)}" if g else None, schoep_type=s.group(1) if s else None, scribe=f"{sc.group(1)} Scribe {sc.group(2)}" if sc else None), words, nums
if __name__ == "__main__":
    NUMC = json.load(open(ROOT + "/data/numeral_check.json")); E = entries(); O = json.load(open(ROOT + "/data/objects.json")); out = {}; C = collections.Counter()
    for o in O:
        base = re.sub(r"(?<=\d)[a-z]$", "", o["id"]); base = re.sub(r"[a-z]$", "", base) if base not in E else base
        nk = lambda i: re.sub(r"[<>?.]|\(\?\)", "", i); EK = {nk(x): x for x in E}
        k = next((x for x in (o["id"], base) if x in E), None) or EK.get(nk(o["id"])) or EK.get(nk(base))
        if not k: C["not in edition"] += 1; continue
        f, yw, yn = facts(E[k]); C["matched"] += 1
        ours = {norm_w(w) for w in (o.get("words") or "").split() if "-" in w and "[" not in w and "?" not in w}
        flat = re.sub(r"[\s\-•·\[\]]", "", E[k].translate(SUB).upper().replace("QIF", "*21F"))
        missing = sorted(w for w in ours if w not in yw and w.replace("-", "") not in flat)   # our words the edition does not have (for this whole document)
        f.update(edition_id=k, our_words_not_in_edition=missing, n_our_words=len(ours))
        nc = NUMC.get(o["id"])
        if nc:
            has = lambda n: re.search(rf"(?<![\d*]){n}(?!\d)", E[k]) is not None
            f["numbers_edition"] = dict(glyph_values_in_edition=[n for n in nc["glyphs_only"] if has(n)], reading_values_in_edition=[n for n in nc["reading_only"] if has(n)])
        out[o["id"]] = f; C["all words found" if not missing else "some words differ"] += 1
    # sealings (HT Wa ...), often listed as ranges with the seal impression
    WA = re.compile(r"(HT|KH|ZA|PH|KN|MA|CR|AR|TY) (W[abc]) (\d+)(?:-(\d+))? \([^)]*\) \(GORILA ([IVX]+): ?(\d+)[^)]*\)((?:(?! W[abc] \d)(?!GORILA).){0,160}?)seal impression: (AT \d+[a-z]?)(?: \(= (CMS [IVX]+,? ?\d* no\. \d+))?")
    for fn in sorted(glob.glob(SRC + "/Younger_2024_LA_texts_*.txt")):
        for m in WA.finditer(open(fn).read()):
            a = int(m.group(3)); b = int(m.group(4) or a); sc = re.search(r"Scribe (\d+)", m.group(7))
            for n in range(a, b + 1):
                oid = f"{m.group(1)}{m.group(2)}{n}"
                if oid in out and out[oid].get("seal"): continue
                rec = out.setdefault(oid, dict(edition_id=oid, our_words_not_in_edition=[], n_our_words=0, schoep_type=None))
                rec.update(gorila=f"GORILA {m.group(5)}: {m.group(6)}", scribe=f"{m.group(1)} Wa Scribe {sc.group(1)}" if sc else rec.get("scribe"),
                           seal=m.group(8) + (" = " + m.group(9) if m.group(9) else ""))
    ids = {o["id"] for o in O}; out = {k: v for k, v in out.items() if k in ids}
    C["sealings with seal"] = sum(1 for v in out.values() if v.get("seal"))
    json.dump(out, open(ROOT + "/data/edition_check.json", "w"), indent=1, ensure_ascii=False)
    print(dict(C), len(E), "edition entries;", len(out), "objects with an edition record")
    for k, v in out.items():
        if v["our_words_not_in_edition"]: print(" ", k, v["edition_id"], v["our_words_not_in_edition"][:6])
