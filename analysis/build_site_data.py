"""Build the public data files for the site from the working outputs.
Leaves out copyrighted material: no commentary text, no images (the site links to lineara.xyz for those)."""
import json, os, shutil, re, sys
import aegean
W = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work"
OUT = sys.argv[2] if len(sys.argv) > 2 else "data"
os.makedirs(OUT, exist_ok=True)
INS = dict((n, r) for n, r in json.load(open("/home/claude/dl/lineara/repo/items_analysis/inscriptions.json")))
base = {r["id"]: r for r in json.load(open(f"{W}/out/inscriptions.json"))}
glyphs = {d.id: d.glyphs for d in aegean.load("lineara")}
ab = {r["word"] for r in json.load(open(f"{W}/out/ab_matches.json"))}
keep = ["id", "site", "region", "object", "group", "period", "scribe", "findspot", "words", "logograms", "reading", "cluster",
        "museum", "gorila", "shape", "material", "schoep_type", "seal", "seal_motif", "seal_source", "seal_note", "context_note",
        "h_cm", "w_cm", "t_cm", "sigla_reading", "reading_differs", "n_signs", "kuro", "edition_link"]
Y = json.load(open(f"{W}/enrich/younger.json"))
NOT_NAMES = {"Wc", "Wb", "Eph", "Stockholm", "August", "West Magazines", "Kadmos", "Mp", "Khron", "Oxford", "Auro", "Paris", "Nov", "January", "Fall", "London", "Melos", "Aug", "July", "Davis", "Younger", "Freo"}
objs = []
for o in json.load(open(f"{W}/out/objects.json")):
    r = {k: o.get(k) for k in keep}
    r = {k: v for k, v in r.items() if v not in (None, "", False)}
    b = base.get(o["id"], {})
    if b.get("x") is not None: r["x"], r["y"] = round(b["x"], 4), round(b["y"], 4)
    ins = INS.get(o["id"], {})
    if ins.get("facsimileImages"): r["drawing"] = "https://lineara.xyz/" + ins["facsimileImages"][0]
    if ins.get("images"): r["photo"] = "https://lineara.xyz/" + ins["images"][0]
    if ins.get("imageRights"): r["image_credit"] = ins["imageRights"]
    g = glyphs.get(o["id"])
    if g: r["glyphs"] = g
    lb = [w for w in (o.get("words") or "").split() if w.replace("₂", "2").replace("₃", "3") in ab]
    if lb: r["in_linear_b"] = lb
    fams = []
    for t in (o.get("logograms") or "").split():
        f = ("grain" if t.startswith("GRA") else "wine" if t.startswith("VIN") else "oil" if t.startswith("OLE") else "olives" if t.startswith("OLIV")
             else "figs" if t == "NI" else "cyperus" if t.startswith("CYP") else "people" if t.startswith("VIR") or t.startswith("MUL")
             else "livestock" if re.match(r"(\*21|\*22|\*85|OVI|CAP|SUS|BOS)", t) else "cloth" if t.startswith("TELA") or t.startswith("*164") else None)
        if f and f not in fams: fams.append(f)
    if fams: r["commodities"] = fams
    if o["id"].startswith(("HTWa", "HTWb", "HTWc", "KHWa", "ZAWa")) or o.get("object") in ("Nodule", "Roundel", "Sealing"):
        m = (o.get("words") or o.get("logograms") or "").strip()
        r["mark"] = "*301 / ZE" if m in ("*301", "ZE") else "KA / KU / SI / RO / TE / I" if m in ("KA", "KU", "SI", "RO", "TE", "I") else ("other mark" if m else None)
        if not r["mark"]: r.pop("mark")
    if os.path.exists(f"/home/claude/dl/lineara/repo/papers/{o['id']}.pdf"): r["publication"] = f"https://lineara.xyz/papers/{o['id']}.pdf"
    sch = [x for x in Y.get(o["id"], {}).get("scholars", []) if x not in NOT_NAMES]
    if sch: r["discussed_by"] = sch
    objs.append(r)
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "co"))
from sigla_additions import apply as _sigla_add; _sigla_add(objs)   # SigLA documents our corpus lacks (analysis/co/sigla_additions.py)
from corpus_corrections import apply as _fix_readings; _fix_readings(objs)   # see analysis/co/corpus_corrections.py
json.dump(objs, open(f"{OUT}/objects.json", "w"), ensure_ascii=False, separators=(",", ":"))
copy = ["object_links", "sites", "links", "coastline", "words", "clusters", "word_context", "toponym_hits", "toponym_summary",
        "locality", "seal_marks", "seal_tests", "seal_practice", "seal_practice_test", "ht_roundels", "deposit_tests", "linb_control",
        "ab_matches", "ab_summary", "phonotactics", "size_tests", "papers", "seals", "seal_links", "formula", "morph", "kober3",
        "roles", "keftiu", "genre", "audit", "reading_diffs"]
for f in copy:
    src = f"{W}/out/{f}.json"
    if os.path.exists(src): shutil.copy(src, f"{OUT}/{f}.json")
    else: print("missing", f)
# word_context: the shown version
if os.path.exists(f"{W}/out/assoc_show.json"): shutil.copy(f"{W}/out/assoc_show.json", f"{OUT}/word_context.json")
print(len(objs), "objects;", sum(os.path.getsize(f"{OUT}/{f}") for f in os.listdir(OUT)) / 1e6, "MB")
