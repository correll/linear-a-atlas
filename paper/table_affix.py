"""Table S2 of v3: prefix/suffix balance with the matched design, from data/affix_matched.json."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); A = json.load(open(os.path.join(H, "..", "data", "affix_matched.json")))
r = lambda x: f"{x:.2f}"
rows = [("Linear A, all", A["Linear A, all"]), ("Linear A, accounts and sealings", A["Linear A, accounts and sealings"])]
L = ["\\begin{tabular}{lrrrl}", "\\toprule", "Corpus & word types & prefix pairs & suffix pairs & balance (prefix / suffix enrichment) \\\\", "\\midrule"]
for n, v in rows: L.append(f"{n} & {v['vocab']} & {v['prefix_pairs']} & {v['suffix_pairs']} & {r(v['balance'])} \\\\")
for n in ("Linear B matched to all", "Linear B matched to accounts"):
    v = A[n]; L.append(f"{n} (200 draws) & -- & -- & -- & {r(v['balance_mean'])} ({r(v['balance_5_95'][0])}--{r(v['balance_5_95'][1])}); none $\\geq$ Linear A \\\\")
d = A["Linear A, balance without one prefix sign"]; L.append(f"Linear A without one prefix sign ({', '.join(d)}) & & & & {r(min(d.values()))}--{r(max(d.values()))} \\\\")
for n in ("Cypriot Greek (Marion, Kurion)", "Eteocypriot (Amathus)"):
    v = A[n]; ci = v.get("balance_80pct_subsamples_5_95"); L.append(f"{n} & {v['vocab']} & {v['prefix_pairs']} & {v['suffix_pairs']} & {r(v['balance'])}" + (f" ({r(ci[0])}--{r(ci[1])})" if ci else "") + " \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
open(os.path.join(H, "table_affix.tex"), "w").write("\n".join(L)); print(len(L) - 6, "rows")
