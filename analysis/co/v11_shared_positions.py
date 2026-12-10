"""Plan P26 V11 (pre-registered 09:26Z): the 7 stone-vessel words also found on tablets (data/v10_clay_stone.json): on each
stone vessel where they stand, is the word a fixed formula word (data/formula.json canon forms), the slot-2 word
(data/formula_slot2.json), or outside the formula? Descriptive; prediction: mostly slot 2 or outside.
Writes data/v11_shared_positions.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
W = set(json.load(open(ROOT + "/data/v10_clay_stone.json"))["stone vessel"]["shared_words"])
F = json.load(open(ROOT + "/data/formula.json")); formw = {r["form"] for r in F} | {r["canon"] for r in F}
S2 = set(json.load(open(ROOT + "/data/formula_slot2.json"))["slot2"])
rows = []
for d in load_lineara():
    if str(O.get(d.id, {}).get("object", "")).lower() != "stone vessel": continue
    T = [t.text for t in d.tokens if t.kind.value != "separator"]
    for i, t in enumerate(T):
        if t in W:
            pos = "fixed formula word" if t in formw else "slot 2" if t in S2 else "outside the formula"
            rows.append(dict(word=t, doc=d.id, position=pos, context=" ".join(T[max(0, i - 2):i + 3])))
c = collections.Counter(r["position"] for r in rows)
out = dict(uses=len(rows), by_position=dict(c), rows=rows); print(json.dumps(out, ensure_ascii=False, indent=0)[:2500])
json.dump(out, open(ROOT + "/data/v11_shared_positions.json", "w"), indent=1, ensure_ascii=False)
