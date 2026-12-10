"""Plan P27 W13 (pre-registered 10:20Z): in data/evidence.json, rows whose kind is 'place': count by evidence factor and by
the object type the word mostly stands on (offering objects vs account documents, data/objects.json); and the words that
reach 'place' at posterior 0.8+ in the ledger, by object type. Report only. Writes data/w13_place_sources.json."""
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
E = json.load(open(ROOT + "/data/evidence.json"))
obj = lambda w: "offering" if c[w][1] > c[w][0] else "accounts" if c[w][0] else "unknown"
rows = [r for r in E["rows"] if r.get("kind") == "place"]
tab = collections.Counter((r["factor"], obj(r["word"])) for r in rows)
L = E["ledger"]; led = L
p80 = [w for w, x in L.items() if x.get("kind") == "place" and (x.get("posterior") or 0) >= 0.8]
out = dict(place_rows=len(rows), by_factor_and_object={f"{f} | {o}": n for (f, o), n in tab.most_common()},
           ledger_entries=len(led), place_at_80=len(p80), place_at_80_by_object=dict(collections.Counter(obj(w) for w in p80)), place_at_80_words=p80[:40])
print(json.dumps(out, ensure_ascii=False, indent=1)[:2500]); json.dump(out, open(ROOT + "/data/w13_place_sources.json", "w"), indent=1, ensure_ascii=False)
