"""P30 Z12 data: per-use context features (the 12 Z5 features) for every clean word use in Linear B (Knossos, Pylos)
and Linear A, with document ids. Cached to data/_scratch/crossword_uses.json (rebuilt on demand)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys as _sys; _sys.path.insert(0, ROOT + "/analysis"); from support import support as _support   # Zakros tablets fix (pyaegean calls them stone vessels)
import json, re, collections
import aegean
FEATS = ["next_number", "next_commodity", "number_1", "number_10plus", "subunit", "people_sign", "livestock_sign",
         "prev_word", "prev_number", "first_word", "total_after", "on_tablet"]
UNITS = {"T", "V", "Z", "S", "M", "N", "P", "Q"}
PEOPLE = {"VIR", "MUL"}; LIV = {"OVIS", "CAP", "SUS", "BOS", "EQU", "*21", "*22", "*23", "*85"}
def fam(x):
    m = re.match(r"\*\d+|[A-Z]+", x); return m.group(0) if m else x
clean = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
def uses(docs, totals, isfrac, isunit):
    U = []
    for d in docs:
        T = list(d.tokens); W = [i for i, t in enumerate(T) if t.kind.value == "word"]
        tot = [i for i in W if T[i].text in totals]
        for i in W:
            w = T[i].text
            if not clean(w): continue
            f = dict.fromkeys(FEATS, 0); nx = T[i + 1] if i + 1 < len(T) else None
            f["next_number"] = int(nx is not None and nx.kind.value == "numeral")
            f["next_commodity"] = int(nx is not None and nx.kind.value == "logogram" and not isunit(nx.text))
            for u in T[i + 1:]:
                if u.kind.value == "word": break
                if u.kind.value == "numeral":
                    v = re.sub(r"[^0-9]", "", u.text)
                    if isfrac(u.text): f["subunit"] = 1
                    elif v: f["number_1"] |= int(v) == 1; f["number_10plus"] |= int(v) >= 10
                if u.kind.value == "logogram":
                    if isunit(u.text): f["subunit"] = 1
                    g = fam(u.text); f["people_sign"] |= g in PEOPLE; f["livestock_sign"] |= g in LIV
            pv = [t for t in T[:i] if t.kind.value in ("word", "numeral", "logogram")]
            f["prev_word"] = int(bool(pv) and pv[-1].kind.value == "word"); f["prev_number"] = int(bool(pv) and pv[-1].kind.value == "numeral")
            f["first_word"] = int(i == W[0]); f["total_after"] = int(any(j > i for j in tot))
            f["on_tablet"] = int("tablet" in (_support(d) or "").lower())
            U.append([w, d.id, [f[k] for k in FEATS]])
    return U
FEATS_INV = ["num_in_entry", "number_1", "number_10plus", "subunit", "commodity_in_entry", "people_sign", "livestock_sign",
             "prev_word", "prev_number", "first_word", "last_word", "total_after", "on_tablet"]
def uses_inv(docs, totals, isfrac, isunit):
    """Z14 (pre-registered 13:14Z): layout-invariant features. An entry runs from the word to the next word."""
    U = []
    for d in docs:
        T = list(d.tokens); W = [i for i, t in enumerate(T) if t.kind.value == "word"]
        tot = [i for i in W if T[i].text in totals]
        for n, i in enumerate(W):
            w = T[i].text
            if not clean(w): continue
            f = dict.fromkeys(FEATS_INV, 0)
            for u in T[i + 1:]:
                if u.kind.value == "word": break
                if u.kind.value == "numeral":
                    f["num_in_entry"] = 1; v = re.sub(r"[^0-9]", "", u.text)
                    if isfrac(u.text): f["subunit"] = 1
                    elif v: f["number_1"] |= int(v) == 1; f["number_10plus"] |= int(v) >= 10
                if u.kind.value == "logogram":
                    if isunit(u.text): f["subunit"] = 1
                    else: f["commodity_in_entry"] = 1
                    g = fam(u.text); f["people_sign"] |= g in PEOPLE; f["livestock_sign"] |= g in LIV
            pv = [t for t in T[:i] if t.kind.value in ("word", "numeral", "logogram")]
            f["prev_word"] = int(bool(pv) and pv[-1].kind.value == "word"); f["prev_number"] = int(bool(pv) and pv[-1].kind.value == "numeral")
            f["first_word"] = int(n == 0); f["last_word"] = int(n == len(W) - 1); f["total_after"] = int(any(j > i for j in tot))
            f["on_tablet"] = int("tablet" in (_support(d) or "").lower())
            U.append([w, d.id, [f[k] for k in FEATS_INV]])
    return U
FEATS_PH = ["ph_number", "ph_number_1", "ph_number_10plus", "ph_subunit", "ph_commodity", "ph_people", "ph_livestock",
            "ph_first_on_doc", "ph_last_on_doc", "total_later", "on_tablet", "pos_initial", "pos_final", "pos_alone"]
def uses_ph(docs, totals, isfrac, isunit):
    """Z15 (pre-registered 13:31Z): phrase-level features; a phrase = the words up to and including the next number(s)."""
    U = []
    for d in docs:
        T = list(d.tokens); phrases = []; cur = dict(words=[], num=0, n1=0, n10=0, sub=0, com=0, peo=0, liv=0); seen_num = False
        for t in T:
            k = t.kind.value
            if k == "word":
                if seen_num:
                    phrases.append(cur); cur = dict(words=[], num=0, n1=0, n10=0, sub=0, com=0, peo=0, liv=0); seen_num = False
                cur["words"].append(t.text)
            elif k == "numeral":
                cur["num"] = 1; seen_num = True; v = re.sub(r"[^0-9]", "", t.text)
                if isfrac(t.text): cur["sub"] = 1
                elif v: cur["n1"] |= int(v) == 1; cur["n10"] |= int(v) >= 10
            elif k == "logogram":
                if isunit(t.text): cur["sub"] = 1
                else: cur["com"] = 1
                g = fam(t.text); cur["peo"] |= g in PEOPLE; cur["liv"] |= g in LIV
        phrases.append(cur); phrases = [p for p in phrases if p["words"]]
        tot_idx = [n for n, p in enumerate(phrases) if any(w in totals for w in p["words"])]
        tab = int("tablet" in (_support(d) or "").lower())
        for n, p in enumerate(phrases):
            for j, w in enumerate(p["words"]):
                if not clean(w): continue
                f = [p["num"], p["n1"], p["n10"], p["sub"], p["com"], p["peo"], p["liv"], int(n == 0), int(n == len(phrases) - 1),
                     int(any(m > n for m in tot_idx)), tab, int(j == 0), int(j == len(p["words"]) - 1), int(len(p["words"]) == 1)]
                U.append([w, d.id, f])
    return U
def load(rebuild=False):
    global uses
    if _os.environ.get("FEATSET") == "ph":
        uses = uses_ph; p = ROOT + "/data/_scratch/crossword_uses_ph.json"
        if _os.path.exists(p) and not rebuild: return json.load(open(p))
        return _build(p)
    INV = _os.environ.get("FEATSET") == "inv"
    p = ROOT + "/data/_scratch/crossword_uses" + ("_inv" if INV else "") + ".json"
    if INV: uses = uses_inv
    if _os.path.exists(p) and not rebuild: return json.load(open(p))
    return _build(p)
def _build(p):
    B = list(aegean.load("damos")); out = {}
    for site in ("Knossos", "Pylos"):
        out[site] = uses([d for d in B if d.meta.site == site], {"to-so", "to-so-de", "to-sa", "to-so-pa"}, lambda x: False, lambda x: x in UNITS)
    out["Linear A"] = uses(list(aegean.load("lineara")), {"KU-RO", "PO-TO-KU-RO"}, lambda x: "⁄" in x or "≈" in x, lambda x: False)
    json.dump(out, open(p, "w")); return out
if __name__ == "__main__":
    U = load(True)
    for k, v in U.items(): print(k, len(v), "uses", len({u[0] for u in v}), "types")
    dc = collections.Counter()
    for k in ("Knossos", "Pylos"):
        for w, docs in collections.defaultdict(set, {}).items(): pass
    docs = collections.defaultdict(set)
    for k in ("Knossos", "Pylos"):
        for w, d, _ in U[k]: docs[w].add(d)
    top = sorted(docs, key=lambda w: -len(docs[w]))[:70]
    print([(w, len(docs[w])) for w in top])
