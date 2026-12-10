"""Plan P27 W10 (pre-registered 10:08Z): the Linear A words that reach 'place at 0.8+' only on the hand key
(data/w9_lexicon_changes.json, 'below 0.8 -> place'): share whose uses stand mostly (> 50%) on non-administrative objects
(data/objects.json: not Tablet / Nodule / Roundel / Sealing / Lames / bars / Label), vs the same share among all lexicon
words. Prediction: more than half. Writes data/w10_new_places_objects.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
ADM = ("Tablet", "Nodule", "Roundel", "Sealing", "Lames", "3-sided bar", "4-sided bar", "Label")
c = collections.defaultdict(lambda: [0, 0])
for d in load_lineara():
    adm = str(O.get(d.id, {}).get("object", "")).startswith(ADM)
    for t in d.tokens:
        if t.kind.value == "word": c[t.text][0 if adm else 1] += 1
W = json.load(open(ROOT + "/data/w9_lexicon_changes.json"))["examples"]
new = json.load(open(ROOT + "/data/w9_lexicon_changes.json"))
# the examples list is capped at 12; recompute the full set from the two lexicons
a = json.load(open(ROOT + "/data/factors.json"))["lexicon"]; b = json.load(open(ROOT + "/data/factors_handkey.json"))["lexicon"]
k80 = lambda e: e["kind"] if e["p"] >= 0.8 else "below"
NP = [w for w in a if w in b and k80(a[w]) == "below" and k80(b[w]) == "place"]
off = lambda w: c[w][1] > c[w][0]
allw = [w for w in b]
out = dict(new_places=len(NP), mostly_offering=sum(map(off, NP)), share=round(sum(map(off, NP)) / max(1, len(NP)), 3),
           all_lexicon_share=round(sum(map(off, allw)) / len(allw), 3), words={w: dict(admin=c[w][0], offering=c[w][1]) for w in NP})
out["prediction_met"] = out["share"] > 0.5; print({k: v for k, v in out.items() if k != "words"}); print([w for w in NP if off(w)])
json.dump(out, open(ROOT + "/data/w10_new_places_objects.json", "w"), indent=1, ensure_ascii=False)
