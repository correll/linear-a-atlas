"""Corrections to the transliteration field ('reading', from lineara.xyz) of data/objects.json, each backed by the
object's own sign string and by Younger's edition (after GORILA). Applied by analysis/build_site_data.py and by running
this file (idempotent). The original value is kept in 'reading_original'. Writes data/corpus_corrections.json.
1. Commodity labels: the transliteration renders the undeciphered commodity signs *304 and *308 as 'olive oil'.
   GORILA and Younger keep them as *304 and *308 (Salgarella 2024: an unidentified commodity, perhaps a cereal).
2. Numbers where the transliteration disagrees with the sign string and Younger's edition agrees with the sign string
   (analysis/co/numeral_check.py, analysis/co/edition_check.py)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re
NUMBERS = {"HT107": (84, 86), "HT127b": (291, 292), "HT131b": (451, 452), "TY2": (82, 84)}
LABELS = ["olive oil", "olives", "grain", "figs", "wine", "cyperus", "men", "women", "sheep", "goats", "pigs", "cattle", "cloth", "wool", "spice"]
LAB = re.compile("|".join(sorted(LABELS, key=len, reverse=True)))
def commodity_logos(lg): return [x for x in lg.split() if not (re.fullmatch(r"[A-Z]{1,2}", x) and x != "NI")]
def fix(o):
    notes = []
    r = o.get("reading_original") or o.get("reading") or ""; new = r
    lg = commodity_logos(o.get("logograms") or ""); labs = list(LAB.finditer(r))
    if labs and len(labs) == len(lg):
        parts = []; last = 0
        for m, x in zip(labs, lg):
            base = x.split("+")[0]
            if base in ("*304", "*308") and m.group(0) == "olive oil":
                parts.append(r[last:m.start()] + base); notes.append(f"{base} was rendered 'olive oil'")
            else: parts.append(r[last:m.end()])
            last = m.end()
        new = "".join(parts) + r[last:]
    if o["id"] in NUMBERS:
        a, b = NUMBERS[o["id"]]
        new2 = re.sub(rf"(?<![\d.]){a}(?![\d])", str(b), new, count=1)
        if new2 != new: notes.append(f"number {a} corrected to {b} (sign string and Younger's edition)"); new = new2
    return new, notes
def apply(objs):
    log = {}
    for o in objs:
        new, notes = fix(o)
        if notes:
            o.setdefault("reading_original", o.get("reading")); o["reading"] = new; o["reading_corrections"] = notes; log[o["id"]] = notes
    return log
if __name__ == "__main__":
    p = ROOT + "/data/objects.json"; objs = json.load(open(p)); log = apply(objs)
    json.dump(objs, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
    json.dump(log, open(ROOT + "/data/corpus_corrections.json", "w"), indent=1, ensure_ascii=False)
    print(len(log), "objects corrected"); [print(" ", k, v) for k, v in list(log.items())[:30]]
