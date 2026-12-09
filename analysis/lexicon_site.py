"""One record per Linear A word for the site's lexicon (Words tab): the word in Linear A signs, what is known about it
(the annotation colour and gloss, as on the text pages), kind and probability from the evidence store, class,
published readings, where and how often it occurs. Writes data/lexicon.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import json, sys, collections
sys.path.insert(0, ROOT + "/analysis/co")
from glyphs import glyphs
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
W = J("words"); A = J("annotations"); L = J("evidence")["ledger"]; LIT = J("literature_readings"); CLS = J("classes")
RANK = {"green": 4, "lightgreen": 3, "yellow": 2, "orange": 1, "red": 0, "grey": -1}
best = {}
for oid, a in A.items():
    for t in a["tokens"]:
        if "lv" not in t or "-" not in t["t"]: continue
        b = best.get(t["t"])
        if b is None or RANK.get(t["c"], 0) > RANK.get(b["c"], 0): best[t["t"]] = t
out = []
for w in W:
    x = w["word"]; t = best.get(x, {}); e = L.get(x)
    out.append(dict(word=x, glyphs=glyphs(x), colour=t.get("c", "red"), gloss=t.get("g") or "unknown word",
                    kind=e["label"] if e else None, p=round(float(e["label_p"]), 2) if e else None, bits=e.get("bits") if e else None,
                    evidence=[f for f in e["factors"]] if e else [], cls=CLS.get(x, {}).get("cls"),
                    published=[dict(reading=r["reading"], strength=r["strength"], source=r["source"]) for r in LIT.get(x, [])],
                    n_docs=w["n_docs"], n_sites=w["n_sites"], sites=w["sites"], groups=w["groups"], docs=w["docs"].split()))
out.sort(key=lambda r: (-RANK.get(r["colour"], 0), -r["n_docs"], r["word"]))
json.dump(out, open(ROOT + "/data/lexicon.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(out), "words;", collections.Counter(r["colour"] for r in out))
