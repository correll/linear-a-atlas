"""Table of paper/paper.tex, Section 4.1: the labels at 80% or better of the whole-ledger check (Z331, rates of the ledger) by the clues a word has. Writes paper/table_combos.tex."""
import json, os
ROOT = os.environ.get("ATLAS_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = json.load(open(ROOT + "/data/z331_result.json"))["arms"]["stored"]["by_clues"]; f = lambda x: f"{int(x * 100 + .5 + 1e-9) / 100:.2f}"
LA = {k: len(v) for k, v in json.load(open(ROOT + "/data/clue_mix.json"))["words"].items()}
out = ["\\begin{tabular}{lrrlllr}", "\\toprule", "Clues of the word & Words & Cases & Stated & Right & 95\\% interval & Linear A \\\\", "\\midrule"]
for k, v in sorted(((k, v) for k, v in B.items() if v["words"] >= 10), key=lambda t: -t[1]["right"]): out.append(f"{k} & {v['words']} & {v['cases']} & {f(v['stated'])} & {f(v['right'])} & {f(v['ci95'][0])}--{f(v['ci95'][1])} & {LA.get(k, 0)} \\\\")
open(ROOT + "/paper/table_combos.tex", "w").write("\n".join(out + ["\\bottomrule", "\\end{tabular}"]) + "\n")
