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
R = collections.defaultdict(list)
for r in E["rows"]: R[r["factor"]].append(r)
out = ["\\begin{tabular}{llp{4.8cm}lp{3.1cm}rl}", "\\toprule", "Clue & Source & Observation & Supports & Rate measured on & Rows & Rate \\\\", "\\midrule"]
for f, src, obs, sup, where in INFO:
    rows = R.get(f, []); h = sorted(r["hit_rate"] for r in rows if r["hit_rate"] is not None)
    h = [int(x * 100 + .5 + 1e-9) / 100 for x in h]; rate = "--" if not h else (f"{h[0]:.2f}" if h[0] == h[-1] else f"{h[0]:.2f}--{h[-1]:.2f}")
    out.append(f"{ {'findspot': 'object type'}.get(f, f)} & {src} & {obs} & {sup} & {where} & {len(rows)} & {rate} \\\\")
out += ["\\bottomrule", "\\end{tabular}"]
open(ROOT + "/paper/table_factors.tex", "w").write("\n".join(out) + "\n"); print("\n".join(out))
