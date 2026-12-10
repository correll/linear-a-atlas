"""P31 Z34 (pre-registered 14:30Z; descriptive): guessed readings of the tablets with 2+ recurring words, written as
sentences for the owner to read and correct. Only supported annotations: TOTAL (KU-RO, PO-TO-KU-RO), DEFICIT (KI-RO,
literature), crib PERSON (Linear B name match by spelling), PLACE names, libation-formula words, HEADING where forced
by slot (Z30), commodity domain (Z33), literature readings (our paraphrases in the edition notes) with their Z26 verdict.
Writes notes/readings-2026-12-10.md."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, collections
import aegean
sys.path.insert(0, ROOT + "/analysis/co"); sys.path.insert(0, ROOT + "/analysis")
from sentences import tablets
from support import support
D, rec = tablets(2)
META = {d.id: d for d in aegean.load("lineara")}
CR = set(json.load(open(ROOT + "/data/w15_crib_defaults.json"))["contexts"])
PLACES = {"PA-I-TO", "SU-KI-RI-TA", "TU-RU-SA", "A-DI-KI-TE", "A-DI-KI-TE-TE", "I-DA", "SE-TO-I-JA", "PA-SE-JA", "KU-PA-RI", "RI-RU-MA"}
FORM = {"A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "U-NA-KA-NA-SI", "I-PI-NA-MA", "I-PI-NA-MI-NA", "SI-RU-TE"}
Z30 = json.load(open(ROOT + "/data/z30_fill.json"))["forced"]; HEAD = {w for w, m in Z30.items() if m["role"] == "HEADING"}
Z26 = json.load(open(ROOT + "/data/z25_z26_strict.json"))["Z26"]
A = json.load(open(ROOT + "/data/annotations.json")); LIT = collections.defaultdict(set)
for d, x in A.items():
    for t in x.get("tokens", []):
        for l in t.get("lit") or []: LIT[t["t"]].add(f"{l.get('gloss','')} ({l.get('source') or l.get('by') or ''})")
Z32 = json.load(open(ROOT + "/data/z32_commodity_spread_merged.json"))
FAM = [("grain", r"^(GRA|HORD)"), ("wine", r"^VIN"), ("oil", r"^OLE"), ("olives", r"^OLIV"), ("figs", r"^(NI|FIC)\b"), ("CYP", r"^CYP"),
       ("cloth", r"^TELA"), ("livestock", r"^(\*21|\*22|\*23|\*85|CAP)"), ("people", r"^(VIR|MUL)")]
dom = collections.defaultdict(set)
for t in D:
    fams = {n for p in t["phrases"] for l in p["logs"] for n, rx in FAM if re.match(rx, l)}
    for p in t["phrases"]:
        for w in p["words"]: dom[w] |= fams
def tag(w0):
    w = w0.replace("*", "\\*")
    if w0 not in rec: return w
    if w0 in ("KU-RO", "PO-TO-KU-RO"): return f"**{w}** 'total'"
    if w0 == "KI-RO": return f"**{w}** 'deficit?' (lit.)"
    if w0 in CR: return f"**{w}** (person: Linear B name match)"
    if w0 in PLACES: return f"**{w}** (place)"
    if w0 in FORM: return f"**{w}** (offering formula)"
    bits = []
    if w0 in HEAD: bits.append("heading word by position")
    if w0 in Z26:
        v = Z26[w0]; lc = v["literature_compatible"]
        for g in LIT.get(w0, []):
            bits.append(f"lit.: {g[:90]}; {'fits the tablets' if all(lc.values()) else 'CLASHES with the tablets (Z26)'}")
    elif LIT.get(w0): bits.append("lit.: " + "; ".join(sorted(LIT[w0]))[:120])
    return f"_{w}_" + (f" [{' | '.join(bits)}]" if bits else "")
lines = ["# Guessed readings, 10 Dec 2026 (P31 Z34)", "",
         "Tablets with two or more recurring words. Bold = fixed by evidence that does not rest on Linear B usage (arithmetic, Linear B name matches by spelling, place names, the offering formula); underlined/italic = recurring word with no supported role yet; plain = word used once. 'lit.' = a reading proposed in the literature (paraphrased from our edition notes, credited, not adopted) and whether it survives the Z26 cross-reference. Commodities come from the goods signs. Nothing here is a finding; it is a worksheet for guessing.", ""]
for t in sorted(D, key=lambda t: (t["id"][:2], int(re.sub(r"\D", "", t["id"]) or 0), t["id"])):
    d = META[t["id"]]; fams = sorted({n for p in t["phrases"] for l in p["logs"] for n, rx in FAM if re.match(rx, l)})
    head = f"## {t['id']} ({d.meta.site}; {support(d)}; {d.meta.scribe or 'scribe unknown'})" + (f"; goods: {', '.join(fams)}" if fams else "")
    parts = []
    for p in t["phrases"]:
        s = " ".join(tag(w) for w in p["words"])
        if p["logs"]: s += " " + " ".join(p["logs"])
        if p["numbered"]: s += " " + (str(p["value"]).rstrip("0").rstrip(".") if p["value"] is not None else "?")
        parts.append(s)
    lines += [head, "", "; ".join(parts) + ".", ""]
open(ROOT + "/notes/readings-2026-12-10.md", "w").write("\n".join(lines))
print(len(D), "tablets written")
