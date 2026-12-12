"""Z156 corpus: Early Dynastic IIIb Sumerian administrative tablets (ORACC epsd2/admin/ed3b, CC0; downloaded 11 Dec
2026 to ~/Downloads/linear-a-corpora/oracc/, not in this repo) turned into occurrence records with the fields of the
Z153 Linear B port (w, doc, series, slot, v, nb, fam, goods, flags) plus bfam and archive (provenience).
Word = written form (spelling), as a Linear A/B sign group. Numerals are amounts; measure units are skipped like
Linear B measure signs; a fixed list of commodity nouns plays the role of logograms (LOGO, pre-registered in
data/z156_key.json). Sumerian writes 'amount commodity' and then the words of the entry on the same or following
lines, so an entry is a line with a numeral plus the numeral-free lines after it (see slot())."""
import os, json, re, collections
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
SRC = os.path.expanduser("~/Downloads/linear-a-corpora/oracc/ed3b/epsd2/admin/ed3b")
# commodity nouns written as goods signs (citation form -> family); pictographic in proto-cuneiform
LOGO = {"še": "grain", "ziz": "grain", "zid": "grain", "dabin": "grain", "ninda": "food", "kaš": "food", "i": "food", "zulum": "food", "kud": "food", "gaʾar": "food",
        "udu": "livestock", "maš": "livestock", "gud": "livestock", "anše": "livestock", "šah": "livestock", "sila": "livestock", "u": "livestock", "ab": "livestock", "uzud": "livestock",
        "lu": "people", "munus": "people", "nita": "people", "saŋ": "people", "geme": "people", "guruš": "people",
        "siki": "wool", "tug": "cloth", "kug": "metal", "urudu": "metal", "dug": "vessel", "ŋeš": "wood", "gi": "reed"}
LOGO_GW = {("sila", "lamb"), ("u", "ewe")}   # cf collisions: only these senses of sila / u are goods signs
MULT = {"aš": 1, "diš": 1, "u": 10, "geš₂": 60, "gešʾu": 600, "šar₂": 3600, "šarʾu": 36000}
def numval(form):
    m = re.match(r"([\d/]+)\(([^)]+)\)", form or "")
    if not m: return None
    r = m.group(1); r = eval(r) if "/" in r else int(r)
    return r * MULT.get(m.group(2).split("@")[0], 1)
def nb(v): return "none" if v is None else "1" if v <= 1 else "2-9" if v < 10 else "10-99" if v < 100 else "100+"
WORDPOS = {"PN", "RN", "DN", "MN", "SN", "GN", "FN", "WN", "TN", "AN", "N", "AJ"}
def walk(n, out):
    if isinstance(n, dict):
        if n.get("node") == "l": out.append(n)
        elif n.get("node") == "d" and n.get("type") == "line-start": out.append("LINE")
        for c in n.get("cdl", []): walk(c, out)
    return out
def classify(t):
    x = t["f"]; p = x.get("pos") or ""; cf = x.get("cf"); gw = x.get("gw")
    if p == "n": return ("num", numval(x.get("form")))
    if p == "N" and gw == "unit": return ("unit", None)
    if p == "N" and cf in LOGO and (cf not in ("sila", "u") or (cf, gw) in LOGO_GW): return ("logo", cf)
    if p in WORDPOS or p.startswith("V"): return ("word", x.get("form"))
    return ("skip", None)
def load():
    cat = json.load(open(SRC + "/catalogue.json"))["members"]; docs = {}; lem = collections.defaultdict(collections.Counter)
    for f in sorted(os.listdir(SRC + "/corpusjson")):
        J = json.load(open(SRC + "/corpusjson/" + f)); tid = J["textid"]; m = cat.get(tid, {})
        if m.get("object_type") != "tablet": continue
        lines, cur = [], []
        for t in walk({"cdl": J["cdl"]}, []):
            if t == "LINE":
                if cur: lines.append(cur)
                cur = []; continue
            k, v = classify(t)
            if k == "word":
                x = t["f"]; lem[v][(x.get("pos"), x.get("cf"), x.get("gw"))] += 1
            if k != "skip": cur.append((k, v))
        if cur: lines.append(cur)
        docs[tid] = dict(lines=lines, archive=m.get("provenience") or "uncertain")
    return docs, lem
def records(tid, D):
    lines = D["lines"]; out = []; ent = []   # ent: (line index, amount)
    for li, L in enumerate(lines):
        nums = [v for k, v in L if k == "num" and v is not None]
        if nums: ent.append((li, sum(nums)))
    flags = collections.defaultdict(set); sums = []; amt = dict(ent)
    for n, (li, v) in enumerate(ent):   # the Z153 sum rule over entries
        prev = [a for _, a in ent[:n]]
        isum = v >= 2 and any(abs(sum(prev[-k:]) - v) < 1e-9 for k in range(2, len(prev) + 1))
        if not isum and len(sums) >= 2: isum = any(abs(sum(sums[-k:]) - v) < 1e-9 for k in range(2, len(sums) + 1))
        if isum: flags[li].add("sum")
        elif any(s > v for s in sums): flags[li].add("after_sum")
        if isum: sums.append(v)
    first_num = ent[0][0] if ent else len(lines)
    owner = {}; cur = None   # line -> entry line it belongs to
    for li in range(len(lines)):
        if li in amt: cur = li
        owner[li] = cur
    words = [(li, j) for li, L in enumerate(lines) for j, (k, _) in enumerate(L) if k == "word"]
    for n, (li, j) in enumerate(words):
        L = lines[li]; w = L[j][1]; e = owner[li] if li >= first_num else None
        goods = next((v for k, v in lines[e] if k == "logo"), None) if e is not None else None
        if li < first_num: slot = "heading"
        elif li in amt: slot = "goods_adjacent" if j > 0 and L[j - 1][0] == "logo" else "entry_line"
        elif n == len(words) - 1: slot = "last"
        else: slot = "attached"
        v = amt.get(e) if e is not None else None
        fl = set(flags.get(e, set())) if e is not None else set()
        if n == 0 and li in amt and "sum" not in fl: fl.add("head_nosum")
        out.append(dict(w=w, doc=tid, series="none", archive=D["archive"], slot=slot, v=v, nb=nb(v), goods=goods,
                        fam=LOGO.get(goods, "none") if goods else "none", bfam=LOGO.get(goods, "none") if goods else "none", flags=sorted(fl)))
    return out
if __name__ == "__main__":
    docs, lem = load(); REC = {t: records(t, D) for t, D in docs.items()}
    occ = [r for R in REC.values() for r in R]; tdocs = collections.defaultdict(set)
    for r in occ: tdocs[r["w"]].add(r["doc"])
    rec = [w for w in tdocs if len(tdocs[w]) >= 2]
    print("tablets", len(docs), "word occurrences", len(occ), "types", len(tdocs), "recurring types", len(rec), "recurring occurrences", sum(len([1 for r in occ if r["w"] in set(rec)]) for _ in [0]))
    print(collections.Counter(r["slot"] for r in occ)); print(collections.Counter(D["archive"] for D in docs.values()).most_common(8))
    print(collections.Counter(r["fam"] for r in occ)); print(sum("sum" in r["flags"] for r in occ), "sum-flag uses")
    print(REC["P010055"][:8])
