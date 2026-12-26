"""Builds the two name lists Z392 adds, from local downloads (not in the repository):
argv[1] = folder with the Perseus TEI files of Homer and Pausanias (canonical-greekLit, CC BY-SA) and the output lists;
argv[2] = `pdftotext -layout` output of OIP 57 (Gelb, Purves and MacRae 1943, open access at ISAC Chicago)."""
import sys, os, re, json, unicodedata, collections
sys.path.insert(0, os.environ["ATLAS_ROOT"] + "/analysis/co"); import z387 as z
L, NPN = sys.argv[1], sys.argv[2]
G = collections.Counter()
for f in ("tlg0525.tlg001.perseus-grc2.xml", "tlg0012.tlg001.perseus-grc2.xml", "tlg0012.tlg002.perseus-grc2.xml"):
    t = unicodedata.normalize("NFC", re.sub(r"<note.*?</note>|<[^>]+>", " ", open(f"{L}/{f}", encoding="utf-8").read()))
    for m in re.finditer(r"(?<=[\w,] )(\w+)", t):      # capitalised inside a sentence
        if m.group(1)[0].isupper() and len(m.group(1)) > 3: G[m.group(1)] += 1
gr = sorted({x for x in map(z.grk, G) if re.search(r"(os|es|as|eus|on|or|er|is|us|a|e)$", x) and len(x) > 4})
s = set()
for l in open(NPN, encoding="utf-8").read().split("\n")[:16000]:      # name lists, before the element lists
    for c in re.split(r"\s{3,}", l.strip()):
        c = c.strip().rstrip("?").strip()
        if re.fullmatch(r"[A-Z]{2,}(-[A-Z]{2,}){0,3}", c) and len(c) >= 4 and not re.fullmatch(r"(JEN|HSS|AASOR|RA|JAOS|NUZI|PERSONAL|NAMES|LIST|TCL|HMN|XVI+|XIII|XXX?V?I*|ERL|PMP|COPY|JENU).*", c): s.add(c.lower())
for f, v in (("greek_names_homer_pausanias.json", gr), ("nuzi_names.json", sorted(s))):
    p = f"{L}/{f}"; same = os.path.exists(p) and json.load(open(p)) == v; print(f, len(v), "same as stored" if same else "differs or new")
    if not os.path.exists(p): json.dump(v, open(p, "w"))
