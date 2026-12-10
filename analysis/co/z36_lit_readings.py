"""P31 Z36 (pre-registered 14:21Z): every recurring word with a literature reading in our edition notes (known words
included). Each reading -> a role by keywords written here before the run; then (a) the Z25 rules (v2) on all the word's
tablets, strict knowns fixed except the word itself; (b) for readings naming a good, the good must be in the word's
commodity domain (families on its tablets, Z33) where that domain is not empty. Writes data/z36_lit_readings.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, collections
sys.path.insert(0, ROOT + "/analysis/co"); from sentences import tablets, violations
D, rec = tablets(1)
A = json.load(open(ROOT + "/data/annotations.json")); LIT = collections.defaultdict(set)
for d, x in A.items():
    for t in x.get("tokens", []):
        for l in t.get("lit") or []: LIT[t["t"]].add((l.get("gloss", ""), l.get("source") or l.get("by") or ""))
KEYS = [("TOTAL", r"\btotal\b|\ball\b"), ("DEFICIT", r"deficit|owed|owing|balance|missing"), ("HEADING", r"heads? a record|heading"),
        ("GOODS", r"grain|emmer|barley|wheat|wine|oil|cumin|fig|olive|spice|cloth|wool|honey"), ("PLACE", r"place|toponym|town|village|site"),
        ("PERSON", r"personal name|woman's name|man's name|female .*name|male .*name|\bname\b"), ("OCCASION", r"god|goddess|deity|offering|libation|festival|sanctuary"),
        ("GROUP", r"rank|class of people|bakers|workers|group|official|team|guild|supervisor|decurion"),
        ("TRANSACTION", r"transaction|issued|assessment|given|delivery|contribution|allocation|payment|received|ration")]
GOODWORD = {"grain": r"grain|emmer|barley|wheat", "wine": r"wine", "oil": r"\boil\b", "figs": r"\bfig", "olives": r"olive", "cloth": r"cloth|wool"}
def roles_of(g):
    rs = [r for r, rx in KEYS if re.search(rx, g, re.I)]
    if "entity" in g.lower(): rs = ["PERSON", "GROUP"]
    return rs[:1] if rs and rs[0] in ("TOTAL", "DEFICIT", "HEADING") else rs[:2]
FAM = [("grain", r"^(GRA|HORD)"), ("wine", r"^VIN"), ("oil", r"^OLE"), ("olives", r"^OLIV"), ("figs", r"^(NI|FIC)\b"), ("CYP", r"^CYP"),
       ("cloth", r"^TELA"), ("livestock", r"^(\*21|\*22|\*23|\*85|CAP)"), ("people", r"^(VIR|MUL)")]
dom = collections.defaultdict(set); tabs = collections.defaultdict(list)
for t in D:
    f = {n for p in t["phrases"] for l in p["logs"] for n, rx in FAM if re.match(rx, l)}
    for w in {w for p in t["phrases"] for w in p["words"]}: dom[w] |= f; tabs[w].append(t)
CR = set(json.load(open(ROOT + "/data/w15_crib_defaults.json"))["contexts"])
PLACES = {"PA-I-TO", "SU-KI-RI-TA", "TU-RU-SA", "A-DI-KI-TE", "A-DI-KI-TE-TE", "I-DA", "SE-TO-I-JA", "PA-SE-JA", "KU-PA-RI", "RI-RU-MA"}
FORM = {"A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "U-NA-KA-NA-SI", "I-PI-NA-MA", "I-PI-NA-MI-NA", "SI-RU-TE"}
K = {"KU-RO": "TOTAL", "PO-TO-KU-RO": "TOTAL", "KI-RO": "DEFICIT"}
K.update({w: "PERSON" for w in CR if w in rec}); K.update({w: "PLACE" for w in PLACES if w in rec}); K.update({w: "OCCASION" for w in FORM if w in rec})
out = {}
for w in sorted(w for w in LIT if w in rec):
    res = []
    for g, src in sorted(LIT[w]):
        rs = roles_of(g)
        if not rs: res.append(dict(gloss=g, source=src, roles=[], verdict="no role (not tested)")); continue
        ok_any, why = False, []
        for r in rs:
            role = dict(K); role[w] = r
            bad = [(t["id"], v[1]) for t in tabs[w] for v in violations(t, role) if w in v[1]]
            dbad = None
            if r == "GOODS" and dom[w]:
                named = [k for k, rx in GOODWORD.items() if re.search(rx, g, re.I)]
                if named and not set(named) & dom[w]: dbad = f"names {named} but the word's tablets carry {sorted(dom[w])}"
            if not bad and not dbad: ok_any = True
            else: why.append(dict(role=r, rule_breaks=bad[:3], domain=dbad))
        res.append(dict(gloss=g, source=src, roles=rs, verdict="fits" if ok_any else "clashes", why=why if not ok_any else []))
    out[w] = dict(known=K.get(w), tablets=len(tabs[w]), domain=sorted(dom[w]), readings=res)
json.dump(out, open(ROOT + "/data/z36_lit_readings.json", "w"), indent=1, ensure_ascii=False)
c = collections.Counter(r["verdict"] for v in out.values() for r in v["readings"]); print(len(out), "words;", c)
for w, v in out.items():
    for r in v["readings"]:
        if r["verdict"] == "clashes" or v["known"]: print(f"{w} [{v['known'] or '-'}] {r['verdict']}: {r['gloss'][:60]} ({r['source'][:28]}) {str(r.get('why'))[:160]}")

# amendment 14:27Z (KU-RO 'total' itself broke the zero-breaks criterion): report the share of the word's tablets on which
# the reading breaks a rule, next to KU-RO's own share (the known-answer break rate). A reading 'clashes' only if its share
# is above KU-RO's.
def share(w, r):
    role = dict(K); role[w] = r
    return sum(1 for t in tabs[w] if any(w in v[1] for v in violations(t, role))) / len(tabs[w])
base = share("KU-RO", "TOTAL")
for w, v in out.items():
    for rd in v["readings"]:
        if rd["roles"]:
            sh = min(share(w, r) for r in rd["roles"]); rd["break_share"] = round(sh, 3)
            rd["verdict2"] = "clashes" if sh > base else "fits"
out["_known_answer_break_share_KU-RO"] = round(base, 3)
json.dump(out, open(ROOT + "/data/z36_lit_readings.json", "w"), indent=1, ensure_ascii=False)
print("KU-RO break share", round(base, 3))
for w, v in out.items():
    if w.startswith("_"): continue
    for rd in v["readings"]:
        if rd.get("verdict2") == "clashes" or (rd.get("verdict") == "clashes"): print(f"  {w}: {rd['gloss'][:50]} ({rd['source'][:25]}) share {rd.get('break_share')} of {v['tablets']} -> {rd.get('verdict2')}")
