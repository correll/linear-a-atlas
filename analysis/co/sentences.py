"""Plan P31: whole-tablet readings from Linear A's own layout (no Linear B usage). Library + Z25/Z26.
Parse: a phrase = words up to and including the number(s) that follow them; a numbered phrase's LAST word is its entry
word, its other words stand in heading slots; an unnumbered phrase is a heading. A list = a run of numbered phrases.
Roles: PERSON, PLACE, GROUP, GOODS, TRANSACTION, HEADING, TOTAL, DEFICIT, OCCASION, UNKNOWN.
Rules (assumptions written down 10 Dec 14:0xZ, leaps of faith, not rates):
  R1 entry words of one list share one role (TOTAL / DEFICIT / UNKNOWN exempt);
  R2 a GOODS entry does not take the people sign (VIR / MUL);
  R3 a TOTAL is not the first entry of its tablet and its number is at least the largest earlier entry on the tablet;
  R4 a HEADING word stands in a heading slot (never as an entry word);
  R5 one role per word on every tablet (the crossword).
AMENDED 14:1xZ after Z25 v1 (KU-RO itself broke R3 14 times: total at the start of side b, in a heading slot, or below an
entry of an earlier section; A-DU broke R1 heading a list of persons): R1 also exempts TRANSACTION and HEADING; R3 drops
'not the first entry' and compares a TOTAL only with the entries of its own section (since the previous TOTAL / heading)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections
import aegean
ROLES = ["PERSON", "PLACE", "GROUP", "GOODS", "TRANSACTION", "HEADING", "TOTAL", "DEFICIT", "OCCASION", "UNKNOWN"]
FR = {"¹⁄₂": .5, "¹⁄₄": .25, "¹⁄₈": .125, "¹⁄₃": 1/3, "²⁄₃": 2/3, "³⁄₄": .75, "¹⁄₅": .2, "¹⁄₆": 1/6, "⅝": .625, "¹⁄₁₀": .1, "¹⁄₁₆": 1/16, "³⁄₈": .375}
clean = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
def val(tx):
    tx = tx.replace("≈", "").strip()
    return float(tx) if re.fullmatch(r"\d+", tx) else FR.get(tx)
def parse(d):
    T = list(d.tokens); ph = []; cur = dict(words=[], logs=[], nums=[])
    for t in T:
        k = t.kind.value
        if k == "word":
            if cur["nums"]: ph.append(cur); cur = dict(words=[], logs=[], nums=[])
            cur["words"].append(t.text)
        elif k == "numeral": cur["nums"].append(t.text)
        elif k == "logogram": cur["logs"].append(t.text)
    ph.append(cur); ph = [p for p in ph if p["words"]]
    out = []
    for i, p in enumerate(ph):
        v = [val(x) for x in p["nums"]]; value = sum(v) if p["nums"] and None not in v else None
        out.append(dict(i=i, words=p["words"], entry=p["words"][-1] if p["nums"] else None, heads=p["words"][:-1] if p["nums"] else p["words"],
                        value=value, numbered=bool(p["nums"]), vir=any(re.match(r"(VIR|MUL)", l) for l in p["logs"]), logs=p["logs"]))
    lists, cur = [], []
    for p in out:
        if p["numbered"]: cur.append(p["i"])
        else:
            if cur: lists.append(cur)
            cur = []
    if cur: lists.append(cur)
    return dict(id=d.id, phrases=out, lists=lists)
def tablets(min_rec=1):
    D = [parse(d) for d in aegean.load("lineara")]
    nd = collections.Counter(w for t in D for w in {w for p in t["phrases"] for w in p["words"] if clean(w)})
    rec = {w for w, n in nd.items() if n >= 2}
    D = [t for t in D if len({w for p in t["phrases"] for w in p["words"]} & rec) >= min_rec]
    return D, rec
def violations(t, role):
    """role: dict word -> role (missing = UNKNOWN). Returns list of (rule, detail)."""
    V = []; P = t["phrases"]; r = lambda w: role.get(w, "UNKNOWN")
    V3 = _os.environ.get("RULES") == "v3"   # Z31 (pre-registered 14:21Z): position-bound exemptions + R6
    for L in t["lists"]:
        if V3:
            rs = set()
            for k, i in enumerate(L):
                x = r(P[i]["entry"])
                if x == "UNKNOWN" or (x in ("TOTAL", "DEFICIT") and k == len(L) - 1) or (x in ("TRANSACTION", "HEADING") and k == 0): continue
                rs.add(x)
            tots = [k for k, i in enumerate(L) if r(P[i]["entry"]) == "TOTAL"]
            if len(tots) > 1 or (tots and tots[-1] != len(L) - 1): V.append(("R6", f"TOTAL not single / not last in {[P[i]['entry'] for i in L]}"))
        else:
            rs = {r(P[i]["entry"]) for i in L} - {"TOTAL", "DEFICIT", "UNKNOWN", "TRANSACTION", "HEADING"}
        if len(rs) > 1: V.append(("R1", f"list {[P[i]['entry'] for i in L]} mixes {sorted(rs)}"))
    for p in P:
        if p["entry"] and r(p["entry"]) == "GOODS" and p["vir"]: V.append(("R2", f"{p['entry']} GOODS with people sign"))
        for w in p["heads"]:
            if r(w) in ("TOTAL",): V.append(("R3", f"{w} TOTAL in a heading slot"))
        if p["entry"] and r(p["entry"]) == "HEADING": V.append(("R4", f"{p['entry']} HEADING as an entry word"))
    sec = []
    for p in P:
        if not p["numbered"]: sec = []; continue
        if p["entry"] and r(p["entry"]) == "TOTAL":
            prev = [q["value"] for q in sec if q["value"] is not None and r(q["entry"]) not in ("TRANSACTION", "HEADING")]
            if p["value"] is not None and prev and p["value"] < max(prev): V.append(("R3", f"{p['entry']} TOTAL {p['value']} below an entry of its section {max(prev)}"))
            sec = []; continue
        sec.append(p)
    return V
def render(t, role):
    out = []
    for p in t["phrases"]:
        h = " ".join(f"{w}[{role.get(w,'?')[:4]}]" for w in p["heads"]); e = f"{p['entry']}[{role.get(p['entry'],'?')[:4]}]" if p["entry"] else ""
        out.append((h + " " + e).strip() + (f" {'+'.join(p['logs'])}" if p["logs"] else "") + (f" {p['value'] if p['value'] is not None else '?'}" if p["numbered"] else ""))
    return " | ".join(out)
