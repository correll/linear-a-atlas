"""Plan P12 W3: the Linear B gate for the genre signatures of story_genres.py. The same kind of signature (commodity
signs, list of one-each entries, people signs, religious words) is read off every Knossos and Pylos document and the
document is put in the first genre it fits; the true genre comes from its series (standard classification: A personnel,
C/D livestock, E grain and land, F oil and figs and rations, Fp/Fr/Tn offerings, G spices and aromatics, J metal,
K vessels, L textiles; others 'other'). Reported: accuracy against the commonest genre, the confusion between people
lists and offering lists (the distinction the story cares about), and per-genre recall. Writes data/story_genres_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, sys
import aegean
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
REL = {w for w, k in GOLD.items() if k == "religious"} if not _os.environ.get("NORELIG") else set()   # NORELIG=1 (Z338): no word of the answer key enters the rule
fam = lambda t: re.split(r"[+:;]", t.upper())[0]
def truth(i):
    m = re.match(r"(KN|PY) ([A-Z][a-z]?)", i)
    if not m: return None
    s = m.group(2)
    if s in ("Fp", "Fr", "Tn"): return "offerings"
    return {"A": "people", "C": "livestock", "D": "livestock", "E": "grain and land", "F": "oil, figs, rations", "G": "aromatics", "J": "metal",
            "K": "vessels", "L": "cloth", "V": "people"}.get(s[0], "other")
def guess(d):
    T = [t for t in d.tokens if t.kind.value != "separator"]
    L = {fam(t.text) for t in T if t.kind.value == "logogram"}; W = [t.text for t in T if t.kind.value == "word"]
    run = best = 0
    for i, t in enumerate(T[:-1]):
        run = run + 1 if t.kind.value == "word" and T[i + 1].kind.value == "numeral" and T[i + 1].text == "1" else (0 if t.kind.value == "word" else run); best = max(best, run)
    if set(W) & REL: return "offerings"
    if L & {"AES", "AUR"}: return "metal"
    if L & {"TELA", "LANA", "*146"}: return "cloth"
    if any(re.match(r"^\*2\d\d", l) or l.endswith("VAS") for l in L): return "vessels"
    if L & {"OVIS", "CAP", "SUS", "BOS"}: return "livestock"
    if L & {"AROM", "CYP", "PYC", "KO", "SA", "ME"}: return "aromatics"
    if L & {"OLE", "NI", "VIN", "OLIV", "FAR"}: return "oil, figs, rations"
    if L & {"GRA", "HORD"}: return "grain and land"
    if L & {"VIR", "MUL"} or best >= 3: return "people"
    return "other"
rows = [(truth(d.id), guess(d)) for d in aegean.load("damos") if d.id[:2] in ("KN", "PY") and truth(d.id) and any(t.kind.value in ("logogram", "word") for t in d.tokens)]
acc = sum(a == b for a, b in rows) / len(rows); maj = collections.Counter(a for a, _ in rows).most_common(1)[0]
rec = {g: round(sum(1 for a, b in rows if a == g and b == g) / n, 3) for g, n in collections.Counter(a for a, _ in rows).items()}
conf = collections.Counter((a, b) for a, b in rows if {a, b} <= {"people", "offerings"})
out = dict(documents=len(rows), accuracy=round(acc, 3), commonest=dict(genre=maj[0], share=round(maj[1] / len(rows), 3)), recall=rec,
           people_vs_offerings={f"{a} -> {b}": n for (a, b), n in conf.items()},
           confusion={f"{b} | {a}": n for (a, b), n in collections.Counter(rows).items()})  # key: guessed | true
print(json.dumps(out, indent=0)); json.dump(out, open(ROOT + "/data/story_genres_lb.json", "w"), indent=1)
