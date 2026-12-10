"""Plan P26 V6 (pre-registered 09:12Z): for the Linear A words at 3+ sites (data/v5_crib_sites_la.json all_3plus_site_words,
first 15), the share of occurrences on administrative objects (data/objects.json object: Tablet, Nodule, Roundel,
Sealing, Lames, 3-/4-sided bar, Label) vs others. Prediction: a clean split, each word >= 90% one way or the other.
Writes data/v6_object_split_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
ADM = ("Tablet", "Nodule", "Roundel", "Sealing", "Lames", "3-sided bar", "4-sided bar", "Label")
W = json.load(open(ROOT + "/data/v5_crib_sites_la.json"))["all_3plus_site_words"][:15]
c = collections.defaultdict(lambda: [0, 0]); kinds = collections.defaultdict(collections.Counter)
for d in load_lineara():
    ob = str(O.get(d.id, {}).get("object", "")); adm = ob.startswith(ADM)
    for t in d.tokens:
        if t.kind.value == "word" and t.text in W: c[t.text][0 if adm else 1] += 1; kinds[t.text][ob or "?"] += 1
out = {w: dict(admin=c[w][0], non_admin=c[w][1], admin_share=round(c[w][0] / max(1, sum(c[w])), 3), objects=dict(kinds[w].most_common(4))) for w in W}
clean_split = all(r["admin_share"] >= 0.9 or r["admin_share"] <= 0.1 for r in out.values())
for w, r in out.items(): print(w, r)
print("clean split:", clean_split, "words split:", sum(r["admin_share"] >= 0.9 or r["admin_share"] <= 0.1 for r in out.values()), "of", len(out))
json.dump(dict(words=out, clean_split=clean_split), open(ROOT + "/data/v6_object_split_la.json", "w"), indent=1, ensure_ascii=False)
