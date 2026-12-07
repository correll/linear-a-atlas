"""Parse John Younger's per-inscription commentary (from lineara.xyz/commentary) into fields."""
import re, html, json, glob, os, collections
SRC = "/home/claude/dl/lineara/repo/commentary"
SITECODES = "HT KH ZA PH KN MA PK AR ARKH IO TY GO PE PL SY TL KO AP CR KE KY KT MI MY PO PR PS PYR TH THE TI TN VRY SK SKO PA NE LACH KANZ INZ ANZ KKH DRA MO ARG ARM TEL PORZ PYL".split()
CODE_RE = "|".join(sorted(SITECODES, key=len, reverse=True))
XREF = re.compile(rf"\b({CODE_RE})\s?((?:W[a-g]|Z[a-g]|[A-Z][a-g])?\s?\d+[a-d]?)(?:\.\d+(?:-\d+)?)?")
SHAPES = ["page tablet","leaf tablet","libation table","roundel","nodule","noduli","sealing","label","bar","ladle","cup","jug","pithos","vessel","ring","pin","figurine","bowl","lamp","conical cup","stone vase","ewer","tablet"]
MATS = ["serpentine","steatite","limestone","marble","gold","silver","bronze","clay","ivory","stone","schist","chlorite"]
def text(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    t = re.sub(r"<table.*?</table>", " [TABLE] ", t, flags=re.S)
    s = html.unescape(re.sub("<[^>]+>", " ", t))
    s = re.sub(r"\s+", " ", s).replace("Commentary © John Younger", "").strip()
    return s
def norm_id(code, num): return (code + num.replace(" ", "")).strip()
out = {}
for p in glob.glob(SRC + "/*.html"):
    key = os.path.basename(p)[:-5]
    s = text(p)
    head, _, notes = s.partition("[TABLE]")
    r = {"id": key, "text": s[:4000]}
    m = re.search(r"\((HMs?|KH MUS\.?|SM|ANM|Ashm\w*|AN|CM|Chania|Rethymno|[A-Z]{1,4}M)\s?([\d,\- ]+)?", head)
    if m: r["museum"] = (m.group(1) + " " + (m.group(2) or "")).strip(" ,")
    g = re.search(r"GORILA\s*([IV]+)\s*:\s*([\d\-, ]+)", s)
    if g: r["gorila"] = f"{g.group(1)}:{g.group(2).strip(' ,')}"
    sc = re.search(r"Schoep 2002, type ([IVX]+[a-z]?)\s*\(([^)]*)\)", s)
    if sc: r["schoep_type"], r["schoep_label"] = sc.group(1), sc.group(2)
    sh = [x for x in SHAPES if x in head.lower()]
    if sh: r["shape"] = sh[0]
    ma = [x for x in MATS if x in head.lower()]
    if ma: r["material"] = ma[0]
    ctx = re.search(r"\(([^()]*?(?:LM|MM)\s?[IVAB/ -]+[^()]*?context[^()]*)\)", head)
    if ctx: r["context_note"] = ctx.group(1).strip()
    dt = re.findall(r"\b((?:MM|LM)\s?I{1,3}[AB]?(?:[-/](?:MM|LM)?\s?I{1,3}[AB]?)?)", s)
    if dt: r["dates_mentioned"] = sorted(set(d.replace(" ", "") for d in dt))
    cms = re.findall(r"CMS\s*([IVX]+(?:\s?Suppl\.?\s?\w+)?)[ ,.]*(\d+[A-Z]?)?[ ,.]*(?:no\.?\s*)?(\d+)", s)
    if cms: r["cms"] = sorted(set(" ".join(x for x in c if x) for c in cms))
    seals = []
    for m in re.finditer(r"\bAT\s?(\d+)\s*\(=\s*CMS\s*([IVX]+(?:\s?Suppl\.?\s?\w+)?)[ ,]*(\d+)?[ ,]*no\.?\s*(\d+)\s*:?\s*([^)]*)\)", s):
        seals.append({"seal": "AT " + m.group(1), "cms": f"CMS {m.group(2)}{('.' + m.group(3)) if m.group(3) else ''} {m.group(4)}", "motif": m.group(5).strip()})
    if not seals:
        for m in re.finditer(r"CMS\s*([IVX]+(?:\s?Suppl\.?\s?\w+)?)[ ,]*(\d+)?[ ,]*(?:no\.?\s*)?(\d+)\s*:?\s*([^);]{0,80})", s):
            seals.append({"seal": f"CMS {m.group(1)}{('.' + m.group(2)) if m.group(2) else ''} {m.group(3)}", "cms": f"CMS {m.group(1)}{('.' + m.group(2)) if m.group(2) else ''} {m.group(3)}", "motif": m.group(4).strip()})
    if seals: r["seals"] = seals
    faces = re.findall(r"\b(RO|ROa|ROb|AR|PR|AL|PL|face [a-z])\b", head)
    xr = set()
    for code, num in XREF.findall(notes + " " + head[200:]):
        i = norm_id(code, num)
        if i.replace(" ", "") != key: xr.add(i)
    r["xrefs"] = sorted(xr)
    sch = re.findall(r"\(([A-Z][a-z]+ [A-Z][a-zé]+)\)|thanks to ([A-Z][a-z]+ [A-Z][a-zé]+)|([A-Z][a-z]+) (?:19|20)\d\d", s)
    r["scholars"] = sorted(set(a or b or c for a, b, c in sch) - {"Commentary", "Schoep", "Linear"})
    r["has_notes"] = len(notes.strip()) > 20
    r["note_len"] = len(notes.strip())
    r["mentions_kuro_mismatch"] = bool(re.search(r"KU-RO[^.]{0,80}(?:but|total|should)", notes))
    out[key] = r
json.dump(out, open("/home/claude/work/enrich/younger.json", "w"), ensure_ascii=False)
c = collections.Counter()
for r in out.values():
    for k in ["museum","gorila","schoep_type","shape","material","context_note","cms","seals"]:
        if k in r: c[k] += 1
print(len(out), dict(c)); print(sum(len(r["xrefs"]) for r in out.values()), "xrefs")
print(collections.Counter(r.get("shape") for r in out.values()).most_common(15))
print(collections.Counter(r.get("schoep_type") for r in out.values()).most_common())
print(collections.Counter(s for r in out.values() for s in r["scholars"]).most_common(25))
