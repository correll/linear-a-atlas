"""Words at 80% that hold in every form of the product tried in the paper (Section 3.7).

Joins the four arms of Z382 (data/z382_result.json, 'in_all_arms') with the form that divides
each rate by the share of its class and multiplies the Linear B class mix in once
(data/z328b_result.json, 'mix_form'). A word holds if it stays at 80% or better with a class that
does not contradict the ledger's (person or place against 'name' is no contradiction, as in Z382).
In the mix form the only relabelling is person -> name (asserted), so a word holds there unless it
is in that form's 'lost' list. Derived from stored results; no new test. Writes data/forms_all.json.
"""
import json, os
R = os.environ.get("ATLAS_ROOT", os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
J = lambda n: json.load(open(f"{R}/data/{n}.json"))
z, m = J("z382_result"), J("z328b_result")["mix_form"]
assert set(m["relabelled"]) <= {"person -> name"}
four = sorted(z["in_all_arms"]); five = sorted(set(four) - set(m["lost"]))
out = {"note": "words at 80% that keep a non-contradicting class in the four arms of Z382 and in the mix form of Z328b; derived, no new test",
       "sources": ["data/z382_result.json", "data/z328b_result.json"], "four_forms": len(four), "five_forms": len(five),
       "dropped_by_mix_form": sorted(set(four) & set(m["lost"])), "words": five}
json.dump(out, open(f"{R}/data/forms_all.json", "w"), ensure_ascii=False, indent=1)
print(len(four), len(five), out["dropped_by_mix_form"])
