"""Table 1 of paper/paper.tex: the clues of the evidence store, from data/evidence.json. Writes paper/table_factors.tex."""
import json, os, collections
ROOT = os.environ.get("ATLAS_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = json.load(open(ROOT + "/data/evidence.json"))
INFO = [  # factor, source, what is observed, class it supports, where its rate comes from
 ("list", "text", "classes of the known words in the same lists", "any", "Linear B, by number of votes$^{a}$"),
 ("unit list", "text", "entry in a run of three or more entries of 1 each", "person", "Linear B; rate of person or title of office$^{b}$"),
 ("entry slot", "text", "entry in a list of five or more entries", "name", "Linear B, words with no list or unit-list clue (lists of five: every key word)"),
 ("usage", "text", "place in the text, what follows, sites, final sign", "any", "Linear B at Linear A's size"),
 ("people count", "text", "counted with two or more people", "name", "Linear B; person, title or place"),
 ("arithmetic", "text", "followed by the sum of the entries above it", "transaction", "fixed (definition)"),
 ("derivation", "text", "base of a pair X / X-JA", "place", "Linear B"),
 ("logogram", "script", "a goods or vessel sign written as a word", "other", "fixed (definition)"),
 ("vessel name", "script", "vessel sign with its name written out", "other", "fixed"),
 ("findspot", "find", "only on offering objects: two or more uses, or a close spelling of a formula word", "religious", "Linear A's own known words"),
 ("name match", "outside", "spelled like a word at Knossos, or close to one", "person", "Matches of made-up words with Knossos$^{c}$"),
 ("anchor", "outside", "place on the map or in Linear B, accepted reading", "any", "fixed"),
]
GATE = {'list': 'passes', 'unit list': 'passes in a block', 'entry slot': 'passes in a block', 'usage': 'passes', 'people count': 'passes in a block', 'arithmetic': 'fixed', 'derivation': 'none; 1 row', 'logogram': 'fixed', 'vessel name': 'fixed', 'findspot': 'none: no Linear B counterpart', 'name match': 'rate only', 'anchor': 'fixed'}   # how the clue came into the ledger
assert json.load(open(ROOT + "/data/z336_result.json"))["block_verdict"] == "PASSES" and {k: v["verdict"] for k, v in json.load(open(ROOT + "/data/z335_result.json"))["clues"].items()} == {"usage": "PASSES", "list": "PASSES", "unit list": "LEAVES", "entry slot": "LEAVES", "people count": "LEAVES"}
R = collections.defaultdict(list)
for r in E["rows"]: R[r["factor"]].append(r)
out = ["\\begin{tabular}{llp{3.5cm}lp{2.6cm}rlp{1.8cm}}", "\\toprule", "Clue & Source & Observation & Supports & Rate measured on & Rows & Rate & Gate \\\\", "\\midrule"]
UL = {r["word"] for r in R["unit list"]}; XE = json.load(open(ROOT + "/data/x2e_fine_outside.json"))
def used(r):
    """the rate with which the row enters (evidence.py takes the lower rate for a list vote on a word outside unit lists)"""
    return min(r["hit_rate"], XE.get("outside | round 1 " + r["value"], {}).get("share", r["hit_rate"])) if r["factor"] == "list" and r["word"] not in UL else r["hit_rate"]
for f, src, obs, sup, where in INFO:
    rows = R.get(f, []); h = sorted(used(r) for r in rows if r["hit_rate"] is not None)
    h = [int(x * 100 + .5 + 1e-9) / 100 for x in h]; rate = "--" if not h else (f"{h[0]:.2f}" if h[0] == h[-1] else f"{h[0]:.2f}--{h[-1]:.2f}")
    out.append(f"{ {'findspot': 'object type'}.get(f, f)} & {src} & {obs} & {sup} & {where} & {len(rows)} & {rate} & {GATE[f]} \\\\")
out += ["\\bottomrule", "\\end{tabular}"]
open(ROOT + "/paper/table_factors.tex", "w").write("\n".join(out) + "\n"); print("\n".join(out))

C = collections.defaultdict(list); [C[(r["value"], r["word"] in UL)].append(used(r)) for r in R["list"]]
def cell(k):
    v = C.get(k); assert v is None or max(v) - min(v) < 1e-9; return "--" if not v else f"{int(v[0] * 100 + .5 + 1e-9) / 100:.2f} ({len(v)})"
T = ["\\begin{tabular}{lrr}", "\\toprule", "Votes & Outside a unit list & In a unit list \\\\", "\\midrule"]
for k, name in (("1 vote, unanimous", "one"), ("1 vote, mixed", "one, beside votes for other classes that tie"), ("2 votes, unanimous", "two, agreeing"), ("2 votes, mixed", "two, with others against"), ("3+ votes, unanimous", "three or more, agreeing"), ("3+ votes, mixed", "three or more, with others against")):
    if (k, True) in C or (k, False) in C: T.append(f"{name} & {cell((k, False))} & {cell((k, True))} \\\\")
assert {k for k, _ in C} <= {"1 vote, unanimous", "1 vote, mixed", "2 votes, unanimous", "2 votes, mixed", "3+ votes, unanimous", "3+ votes, mixed"}
open(ROOT + "/paper/table_list.tex", "w").write("\n".join(T + ["\\bottomrule", "\\end{tabular}"]) + "\n"); print("\n".join(T))
