"""Z216: concept-level evidence for the corpus model (owner 12 Dec: 'Yes, add it'). Builds on z215_model (clue prior, 56 concepts).
Three fixed evidence terms (log units, fixed here before any run), each a tilt WITHIN a kind, so the kind-level emissions stay as they are:
  SIGN   per occurrence directly followed by a commodity logogram of family f: goods concept c gets log(P(f|c) / (1/F)), with
         P(f|c) = 0.6 if f is c's own family, else 0.4/(F-1); goods concepts with no own sign family get 0. F = 10 families.
  DOC    the same tilt at weight 0.5, once per occurrence, for the commonest commodity family on the occurrence's document
         (skipped where the document has no commodity logogram).
  OBJECT per occurrence on a stone vessel (libation table, ladle, stone cup): + log 2 to act:pour, offering:liquid, origin:sanctuary;
         on a metal object: + log 2 to offering:figurine/object, symbol:double axe; on a clay vessel: + log 2 to offering:liquid, offering:food.
  SITE   (separate arm) per occurrence: + log 1.5 to each goods concept whose goods are attested in the site's contemporaneous finds
         (site catalogues mesara, east, north, west_crafts); weak because Z213 found finds do not predict tablet goods.
Each term is divided by the word's number of occurrences (mean per use, as Z153d), so frequent words are not driven by counts alone.
The Z148 'goodsign'/'fused' signatures are extended to the new goods concepts so the old ones are not favoured."""
import os, sys, json, re, math, collections, tempfile
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
import z215_model as Z, z147_model as m
FAMS = {"grain": "food:grain", "wine": "food:wine", "oil": "food:oil", "olives": "good:olives", "figs": "food:figs", "cyperus": "aromatic",
        "livestock": "animal", "wool": "cloth/wool", "vessel": "vessel", "people": None}
F = len(FAMS)
P_OWN, SKIP_PEOPLE, NO_OWN_MISMATCH = 0.6, True, False   # Z217 sets 0.9, False (people signs count against goods readings)
def family(t):
    b = re.split(r"[+:;\[\]]", t)[0].strip()
    if re.match(r"^\*(55[6-9]|56[0-3])", b): return "wool"
    if b == "GRA": return "grain"
    if b == "VIN" or b.startswith("*131"): return "wine"
    if b == "OLE": return "oil"
    if b in ("OLIV", "*OLIV"): return "olives"
    if b == "NI": return "figs"
    if b == "CYP": return "cyperus"
    if re.match(r"^\*?(21|22|23|85)[FM]?$|^CAP|^HIDE", b): return "livestock"
    if re.match(r"^\*4\d\d", b): return "vessel"
    if re.match(r"^VIR|^MUL", b): return "people"
    return None
OWN = {c: f for f, c in FAMS.items() if c}
OBJ = {"stone_vessel": ["act:pour", "offering:liquid", "origin:sanctuary"], "metal": ["offering:figurine/object", "symbol:double axe"],
       "clay_vessel": ["offering:liquid", "offering:food"]}
def doc_families():
    import aegean
    out = {}
    for d in aegean.load("lineara"):
        c = collections.Counter(f for t in d.tokens if t.kind.value == "logogram" for f in [family(t.text)] if f and f != "people")
        if c: out[d.id] = c.most_common(1)[0][0]
    return out
def site_goods():
    g2c = {g: c for c, gs in Z.MAP["site_goods"].items() for g in gs}; out = collections.defaultdict(set)
    for f in ("mesara", "east", "north", "west_crafts"):
        for l in open(ROOT + f"/data/lore/clues/frozen/{f}.jsonl"):
            if l.strip():
                c = json.loads(l)
                if c.get("contemporaneous") != "no":
                    out[c["site"]] |= {g2c[g] for g in c.get("goods", []) if g in g2c}
    return out
def tilt(f):
    v = np.zeros(m.C)
    for c, i in m.CI.items():
        if Z.kind2(c) == "goods" and c in OWN: v[i] = math.log((P_OWN if OWN[c] == f else (1 - P_OWN) / (F - 1)) * F)
        elif Z.kind2(c) == "goods" and NO_OWN_MISMATCH: v[i] = math.log((1 - P_OWN) / (F - 1) * F)
    return v
def evidence(sign=True, doc=True, obj=True, site=False):
    X = np.zeros((m.N, m.C)); DF = doc_families() if doc else {}; SG = site_goods() if site else {}
    for o in m.D["occ"]:
        i = m.WI[o["w"]]; n = m.NOCC[i]
        if sign and o["sign"] and family(o["sign"]) not in ((None, "people") if SKIP_PEOPLE else (None,)): X[i] += tilt(family(o["sign"])) / n
        if doc and o["doc"] in DF: X[i] += 0.5 * tilt(DF[o["doc"]]) / n
        if obj and o["cls"] in OBJ:
            for c in OBJ[o["cls"]]:
                if c in m.CI: X[i, m.CI[c]] += math.log(2) / n
        if site:
            for c in SG.get(o["site"], ()):
                if c in m.CI: X[i, m.CI[c]] += math.log(1.5) / n
    return X
def install(X):
    """add X to the lore unary terms; extend the Z148 signatures to the new goods concepts"""
    lore0 = m.lore
    def lore(*a, **k):
        U, P = lore0(*a, **k); return U + X, P
    m.lore = lore
    SG = json.load(open(ROOT + "/data/_scratch/z148_signatures.json")); goods = [c for c in m.CONCEPTS if Z.kind2(c) == "goods"]
    SG["match"]["goodsign"] = goods; SG["match"]["fused"] = sorted(set(SG["match"]["fused"]) | set(goods))
    if os.environ.get("NO_SLOT35") == "1":   # Z224: the assumed dedication slots 3-5 are not supported; default unchanged
        for s_ in ("slot3", "slot4", "slot5"):
            SG["match"].pop(s_, None)
            for w_ in SG["counts"]: SG["counts"][w_].pop(s_, None)
    tmp = tempfile.mkdtemp(); os.makedirs(tmp + "/data/_scratch"); json.dump(SG, open(tmp + "/data/_scratch/z148_signatures.json", "w"))
    m.ROOT = tmp
