"""Plan P24 S11: are the 5 lowest-ranked crib persons of S10 written off the account documents more than the other 22
cribs? Occurrences of each crib word in the Linear A corpus, split by object type (data/objects.json 'object'):
administrative = Tablet, Nodule, Roundel, Sealing, Lames, 3-/4-sided bar, Label; everything else (vessels, stone and
metal objects, architecture, graffiti...) = non-administrative. Fisher exact, one-sided (bottom 5 more non-admin), on
occurrences and on word types. Writes data/crib_objects_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
from scipy.stats import fisher_exact
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
ADM = ("Tablet", "Nodule", "Roundel", "Sealing", "Lames", "3-sided bar", "4-sided bar", "Label")
L = json.load(open(ROOT + "/data/pu_persons.json"))["S5"]["loo_by_crib"]; B5 = list(L)[:5]; REST = list(L)[5:]
occ = collections.defaultdict(lambda: [0, 0])
for d in load_lineara():
    adm = str(O.get(d.id, {}).get("object", "")).startswith(ADM)
    for t in d.tokens:
        if t.kind.value == "word" and t.text in L: occ[t.text][0 if adm else 1] += 1
def tab(ws): return [sum(occ[w][1] for w in ws), sum(occ[w][0] for w in ws)]
a, b = tab(B5), tab(REST)
p_occ = fisher_exact([a, b], alternative="greater").pvalue
ta = [sum(occ[w][1] > 0 for w in B5), sum(occ[w][1] == 0 for w in B5)]; tb = [sum(occ[w][1] > 0 for w in REST), sum(occ[w][1] == 0 for w in REST)]
p_typ = fisher_exact([ta, tb], alternative="greater").pvalue
out = dict(bottom5=B5, occurrences={w: dict(admin=occ[w][0], non_admin=occ[w][1]) for w in L}, bottom5_nonadmin_admin=a, rest_nonadmin_admin=b,
           p_occurrences=round(p_occ, 4), types_with_nonadmin_bottom5=ta, types_with_nonadmin_rest=tb, p_types=round(p_typ, 4))
print(json.dumps({k: v for k, v in out.items() if k != "occurrences"})); print({w: occ[w] for w in L if occ[w][1]})
json.dump(out, open(ROOT + "/data/crib_objects_la.json", "w"), indent=1, ensure_ascii=False)
