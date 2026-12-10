"""Plan P12 W2/W4 (owner, 9 Dec 20:15 local): candidate document genres suggested by world building (the owner's novel set
at Knossos at the end of the Linear A period is used only as a source of occasions for writing; no text from it is kept
here) and the published picture of Minoan administration. Each genre is defined by a SIGNATURE that can be read off the
record without knowing any word's meaning (commodity signs, numbers, list shape, object type, findspot group, formula
words). Every Linear A document is placed in the genres whose signature it fits (it may fit several or none).
This is a sorting of the record into testable bins, not a finding; the Linear B gate (W3) comes next.
Writes data/story_genres.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
FORMULA = {"A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE", "I-DA-MA-TE"}
fam = lambda t: re.split(r"[+:;]", t)[0]
def sig(d):
    o = O.get(d.id, {}); T = [t for t in d.tokens if t.kind.value != "separator"]
    logos = collections.Counter(fam(t.text) for t in T if t.kind.value == "logogram")
    words = [t.text for t in T if t.kind.value == "word"]
    ones = 0; run = 0
    for i, t in enumerate(T[:-1]):
        if t.kind.value == "word":
            run = run + 1 if T[i + 1].kind.value == "numeral" and T[i + 1].text == "1" else 0; ones = max(ones, run)
    nums = [int(t.text) for t in T if t.kind.value == "numeral" and t.text.isdigit()]
    return dict(object=o.get("object"), group=o.get("group"), site=o.get("site"), logos=logos, words=words, unit_run=ones, maxnum=max(nums) if nums else 0,
                formula=bool(set(words) & FORMULA) or any("*301-WA" in w for w in words), totals=any(w in ("KU-RO", "PO-TO-KU-RO") for w in words), deficit="KI-RO" in words)
G = {
 "store accounts (staples in and out)": lambda s: any(l in s["logos"] for l in ("GRA", "OLE", "OLIV", "VIN", "NI", "CYP")) and s["group"] == "Administrative clay",
 "balanced account (total and deficit)": lambda s: s["totals"] and s["deficit"],
 "people lists: one per entry (named individuals - workers, team members, participants)": lambda s: s["unit_run"] >= 3 and not any(l in s["logos"] for l in ("GRA", "OLE", "VIN", "NI", "CYP", "OLIV")),
 "people counts (groups of men, VIR)": lambda s: "VIR" in s["logos"],
 "livestock (sheep, goats, cattle, pigs)": lambda s: any(l in s["logos"] for l in ("*21F", "*21M", "*22F", "*22M", "*23M", "*23F", "CAP", "OVIS", "BOS", "SUS")),
 "cloth and hides": lambda s: any(l in s["logos"] for l in ("*164", "HIDE", "TELA")),
 "vessels and containers": lambda s: any(re.match(r"^\*4\d\d", l) for l in s["logos"]) or any("VS" in w for w in s["words"]),
 "ships and seafaring (*86)": lambda s: "*86" in s["logos"] or any(w.startswith("*86") for w in s["words"]),
 "metal and weights (talent *118)": lambda s: "*118" in s["logos"] or any("*118" in w for w in s["words"]),
 "offerings and festivals (formula, sanctuary objects)": lambda s: s["formula"] or s["group"] == "Religious / votive",
 "receipts and controls (roundels, nodules)": lambda s: s["group"] == "Sealing devices",
 "aromatics and dyes (cyperus, *304, *308)": lambda s: any(l in s["logos"] for l in ("CYP", "*304", "*308")),
}
res = collections.defaultdict(list); none = []
for d in load_lineara():
    s = sig(d); hit = [g for g, f in G.items() if f(s)]
    for g in hit: res[g].append(d.id)
    if not hit: none.append(d.id)
out = {g: dict(documents=len(v), examples=v[:12]) for g, v in res.items()}
out["fits no genre"] = dict(documents=len(none), examples=none[:20])
print(json.dumps({k: v["documents"] for k, v in out.items()}, indent=0))
json.dump(out, open(ROOT + "/data/story_genres.json", "w"), indent=1, ensure_ascii=False)
