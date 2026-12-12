"""Z147 Q5 (pre-registered in CLAUDE.md; T1 units fixed in data/z147_bindings.json before this code): data assembly
for the lore-prior corpus model. No model is fitted here.
Occurrences of word types on Linear A documents with their observables (document class, slot, number bin, goods family
of the next sign, register, site, scribe); recurring types (2+ documents); for each T1 unit the bound recurring words.
Fused goods signs written on a word (U-NA-KA-NA-SI-OLE) are split into the word and the sign.
Writes data/_scratch/z147_data.json."""
import os, re, json, collections
import aegean
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
OBJ = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
CLASS = {"Wa": "hanging", "Wb": "other_sealing", "Wc": "roundel", "We": "nodulus", "Za": "stone_vessel", "Zb": "clay_vessel",
         "Zc": "ink", "Zd": "plaster", "Ze": "architecture", "Zf": "metal", "Zg": "other_object"}
def doc_class(i):
    m = re.match(r"^[A-Z]+(W[a-e]|Z[a-g])\d", i)
    return CLASS.get(m.group(1), "other_sealing") if m else "tablet"
def register(d):
    o = OBJ.get(d.id) or {}; obj = (o.get("object") or "").lower()
    return "relig" if o.get("group") == "Religious / votive" or re.search(r"libation|stone vessel|ladle|figurine", obj) else "admin"
WOOL = re.compile(r"^\*(55[6-9]|56[0-3])")
def fam(t):
    b = re.split(r"[+:;\[\]]", t)[0].strip()
    if WOOL.match(b): return "wool"
    if re.match(r"^(GRA|VIN|OLE|\*?OLIV|NI)$", b): return "food"
    if re.match(r"^\*?(21|22|23|85)[FM]?$|^CAP$", b): return "livestock"
    if re.match(r"^VIR|^MUL", b): return "people"
    return "commodities"
FUSE = re.compile(r"^(.+)-(OLE|OLIV|VIN|GRA|CYP)$")      # only sign names that are not also syllables
ok = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
def nb(v): return "none" if v is None else "1" if v <= 1 else "2-9" if v < 10 else "10-99" if v < 100 else "100+"

class Tok:
    def __init__(s, kind, text): s.kind, s.text = kind, text
docs = list(aegean.load("lineara"))
occ = []; tdocs, tsites, tscr = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set)
pairs = collections.Counter(); fused = []
for d in docs:
    T = []
    for t in d.tokens:
        k = t.kind.value
        if k not in ("word", "numeral", "logogram"): continue
        m = FUSE.match(t.text) if k == "word" else None
        if m: T += [Tok("word", m.group(1)), Tok("logogram", m.group(2))]; fused.append((d.id, t.text))
        else: T.append(Tok(k, t.text))
    WI = [i for i, t in enumerate(T) if t.kind == "word" and ok(t.text)]
    if not WI: continue
    reg, dc = register(d), doc_class(d.id); prev_entry = None
    for n, i in enumerate(WI):
        w = T[i].text; nx = T[i + 1] if i + 1 < len(T) else None
        lg = fam(nx.text) if nx is not None and nx.kind == "logogram" else "none"
        sign = nx.text if lg != "none" else None
        j = i + 1 + (lg != "none"); v = None
        while j < len(T) and T[j].kind == "numeral":
            mm = re.match(r"\d+", T[j].text)
            if mm: v = (v or 0) + int(mm.group())
            j += 1
        entry = v is not None
        slot = "entry" if entry else "heading" if n == 0 else "beforelogo" if lg != "none" else "last" if n == len(WI) - 1 else "other"
        occ.append(dict(w=w, doc=d.id, cls=dc, slot=slot, nb=nb(v), fam=lg, sign=sign, reg=reg, site=d.meta.site,
                        scribe=d.meta.scribe, pos=n, nwords=len(WI)))
        if entry and prev_entry is not None and prev_entry != w: pairs[tuple(sorted((prev_entry, w)))] += 1
        prev_entry = w if entry else None
        tdocs[w].add(d.id); tsites[w].add(d.meta.site); (tscr[w].add(d.meta.scribe) if d.meta.scribe else None)
REC = sorted(w for w in tdocs if len(tdocs[w]) >= int(os.environ.get("MINDOCS", 2)))   # Z217: MINDOCS=1 for the whole vocabulary
B = json.load(open(ROOT + "/data/z147_bindings.json"))
byw = collections.defaultdict(list)
for o in occ: byw[o["w"]].append(o)
units = []
for u in B["units"]:
    c = u["condition"]; bound = {}
    if "words" in c:
        SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"); RN = {w.translate(SUB): w for w in REC}
        bound = {RN[w]: s for w, s in c["words"].items() if w in RN}
        absent = [w for w in c["words"] if w not in RN]
    else:
        for w in REC:
            O = byw[w]
            if "doc_class" in c:
                share = sum(o["cls"] in c["doc_class"] for o in O) / len(O)
                if share < c["share"]: continue
                if "slot" in c and sum(o["slot"] == c["slot"] for o in O) / len(O) < c["slot_share"]: continue
            if "next_sign_family" in c and sum(o["fam"] == c["next_sign_family"] for o in O) / len(O) < c["share"]: continue
            bound[w] = u["satisfied_by"]
        absent = []
    units.append(dict(unit=u["unit"], grade=u["grade"], statements=u["statements"], n_bound=len(bound),
                      bound=bound, not_recurring=absent, testable=len(bound) > 0))
# clarification fixed before any model run: specific (word-list) units take precedence; class-based units
# (by document class or next sign) do not bind words that a word-list unit binds, so no word is bound twice
SPECIFIC = set().union(*[set(u["bound"]) for u, b in zip(units, B["units"]) if "words" in b["condition"]])
for u, b in zip(units, B["units"]):
    if "words" not in b["condition"]:
        u["overridden"] = sorted(w for w in u["bound"] if w in SPECIFIC)
        u["bound"] = {w: s for w, s in u["bound"].items() if w not in SPECIFIC}; u["n_bound"] = len(u["bound"])
    u["scored"] = sorted(u["bound"]); u["testable"] = len(u["scored"]) > 0
out = dict(documents=len(docs), occurrences=len(occ), types=len(tdocs), recurring=len(REC),
           recurring_occurrences=sum(len(byw[w]) for w in REC), fused_split=fused,
           class_counts=collections.Counter(o["cls"] for o in occ),
           types_info={w: dict(docs=sorted(tdocs[w]), sites=sorted(tsites[w]), scribes=sorted(tscr[w])) for w in REC},
           occ=[o for o in occ if o["w"] in set(REC)],
           list_mate_pairs=[[a, b, c] for (a, b), c in pairs.items() if a in tdocs and b in tdocs and len(tdocs[a]) >= int(os.environ.get("MINDOCS", 2)) and len(tdocs[b]) >= int(os.environ.get("MINDOCS", 2))],
           units=units)
os.makedirs(ROOT + "/data/_scratch", exist_ok=True)
json.dump(out, open(ROOT + os.environ.get("Z147_DATA", "/data/_scratch/z147_data.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: out[k] for k in ("documents", "occurrences", "types", "recurring", "recurring_occurrences", "class_counts")}))
print("fused:", fused)
for u in units: print(u["unit"], u["grade"], "bound", u["n_bound"], "scored", len(u["scored"]), u["scored"][:10], "absent", u["not_recurring"])
