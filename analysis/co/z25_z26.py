"""P31 Z25 (coverage of the layout parse) and Z26 (literature glosses under cross-reference). Pre-registered 13:58Z.
Known roles fixed: Lexicon green / light green words: person -> PERSON, place -> PLACE, KU-RO / PO-TO-KU-RO -> TOTAL,
KI-RO -> DEFICIT, other transaction words -> TRANSACTION, religious -> OCCASION, other (logogram-like) -> GOODS.
Z26: each literature gloss is turned into a role and fixed; every other word UNKNOWN unless known; a gloss is
compatible if none of its word's tablets breaks a rule. Each target is also tried with every other role, so one can see
whether the test discriminates. Writes data/z25_z26.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, collections
sys.path.insert(0, ROOT + "/analysis/co"); from sentences import tablets, violations, render, ROLES
D, rec = tablets(1); D2 = [t for t in D if len({w for p in t["phrases"] for w in p["words"]} & rec) >= 2]
LEX = {e["word"]: e for e in json.load(open(ROOT + "/data/lexicon.json"))}
def known_role(w, k):
    if w in ("KU-RO", "PO-TO-KU-RO"): return "TOTAL"
    if w == "KI-RO": return "DEFICIT"
    return {"person": "PERSON", "place": "PLACE", "transaction": "TRANSACTION", "religious": "OCCASION", "other": "GOODS"}.get(k)
KR = {w: known_role(w, e["kind"]) for w, e in LEX.items() if e["colour"] in ("green", "lightgreen") and e.get("kind") and w in rec}
KR = {w: r for w, r in KR.items() if r}
if _os.environ.get("KNOWN") == "strict":
    # owner 08:57 local: no Linear B usage patterns. Keep only knowns that do not rest on Linear B usage calibration:
    # arithmetic totals, KI-RO (literature 'deficit'), crib persons (Linear B NAME matches by spelling), place names,
    # the libation-formula words, logogram-like words (Lexicon 'other' with logogram / vessel-name evidence).
    CR = set(json.load(open(ROOT + "/data/w15_crib_defaults.json"))["contexts"])
    PLACES = {"PA-I-TO", "SU-KI-RI-TA", "TU-RU-SA", "A-DI-KI-TE", "A-DI-KI-TE-TE", "I-DA", "SE-TO-I-JA", "PA-SE-JA", "KU-PA-RI", "RI-RU-MA"}
    FORM = {"A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "U-NA-KA-NA-SI", "I-PI-NA-MA", "I-PI-NA-MI-NA", "SI-RU-TE"}
    S = {"KU-RO": "TOTAL", "PO-TO-KU-RO": "TOTAL", "KI-RO": "DEFICIT"}
    for w in rec:
        if w in CR: S[w] = "PERSON"
        elif w in PLACES: S[w] = "PLACE"
        elif w in FORM: S[w] = "OCCASION"
        elif LEX.get(w, {}).get("kind") == "other" and set(LEX[w].get("evidence") or []) & {"logogram", "vessel name"}: S[w] = "GOODS"
    KR = S
out = {"tablets with 1+ recurring word": len(D), "with 2+": len(D2)}
# Z25: slots of each recurring word
slot = collections.defaultdict(lambda: collections.Counter())
for t in D:
    for p in t["phrases"]:
        if p["entry"]: slot[p["entry"]]["entry"] += 1
        for w in p["heads"]: slot[w]["heading slot" if p["numbered"] else "heading phrase"] += 1
V0 = collections.Counter(v[0] for t in D for v in violations(t, KR))
out["Z25 known roles only: violations by rule"] = dict(V0)
out["Z25 known-role violations"] = [(t["id"], v) for t in D for v in violations(t, KR)][:40]
TG = json.load(open(ROOT + "/data/recurring_unknown_targets.json"))
out["Z25 target slots"] = {w: dict(slot[w]) for w in TG}
GL = {"*21F-TU-NE": "HEADING", "A-KA-RU": "HEADING", "A-SI-JA-KA": "HEADING", "DA-ME": "GOODS", "DI-NA-U": ["PLACE", "GROUP"], "JA-*21F": "PERSON",
      "JE-DI": "HEADING", "KA-PA": "TOTAL", "KI-RI-TA₂": "HEADING", "KU-MI-NA-QE": "GOODS", "KU-NI-SU": "GOODS", "KU-ZU-NI": ["PERSON", "GROUP"],
      "MA-KA-RI-TE": "HEADING", "MU-RU": "TRANSACTION", "PA₃-NI": ["PERSON", "GROUP"], "PU-RA₂": "PERSON", "QE-DE-MI-NU": "TRANSACTION",
      "QE-RA₂-U": "GOODS", "SA-RA₂": "GROUP", "TI-TI-KU": "HEADING", "U-*34-SI": "HEADING"}
z26 = {}
for w, g in GL.items():
    tabs = [t for t in D if any(w in p["words"] for p in t["phrases"])]
    res = {}
    for r in ROLES[:-1]:
        role = dict(KR); role[w] = r
        bad = [(t["id"], [v for v in violations(t, role) if w in v[1]]) for t in tabs]
        bad = [(i, v) for i, v in bad if v]
        res[r] = dict(compatible=not bad, breaking=bad[:4])
    gl = g if isinstance(g, list) else [g]
    z26[w] = dict(literature_role=gl, tablets=len(tabs), literature_compatible={r: res[r]["compatible"] for r in gl},
                  compatible_roles=[r for r in res if res[r]["compatible"]], why_not={r: res[r]["breaking"] for r in gl if not res[r]["compatible"]})
out["Z26"] = z26
json.dump(out, open(ROOT + "/data/z25_z26" + ("_strict" if _os.environ.get("KNOWN") == "strict" else "") + ".json", "w"), indent=1, ensure_ascii=False)
print(out["tablets with 1+ recurring word"], out["with 2+"], out["Z25 known roles only: violations by rule"])
for x in out["Z25 known-role violations"][:8]: print("  ", x)
for w, z in z26.items(): print(w, z["literature_role"], z["literature_compatible"], "| compatible:", z["compatible_roles"], "| why not:", str(z["why_not"])[:200])
