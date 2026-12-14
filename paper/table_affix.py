"""Table S2 of v3: prefix/suffix balance with the matched design, from data/affix_matched.json."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); A = json.load(open(os.path.join(H, "..", "data", "affix_matched.json")))
r = lambda x: f"{x:.2f}"
rows = [("Linear A, all (balance = prefix / suffix enrichment)", A["Linear A, all"]), ("Linear A, accounts and sealings", A["Linear A, accounts and sealings"])]
L = ["\\begin{tabular}{p{4.6cm}rrrp{5.6cm}}", "\\toprule", "Corpus or measure & types & prefix pairs & suffix pairs & value (Linear B matched: mean, 5--95\\%) \\\\", "\\midrule"]
for n, v in rows: L.append(f"{n} & {v['vocab']} & {v['prefix_pairs']} & {v['suffix_pairs']} & {r(v['balance'])} \\\\")
for n in ("Linear B matched to all", "Linear B matched to accounts"):
    v = A[n]; L.append(f"{n} (200 draws) & -- & -- & -- & {r(v['balance_mean'])} ({r(v['balance_5_95'][0])}--{r(v['balance_5_95'][1])}); none $\\geq$ Linear A \\\\")
d = A["Linear A, balance without one prefix sign"]; L.append(f"Linear A without one prefix sign ({', '.join(d)}) & & & & {r(min(d.values()))}--{r(max(d.values()))} \\\\")
for n in ("Cypriot Greek (Marion, Kurion)", "Eteocypriot (Amathus)"):
    v = A[n]; ci = v.get("balance_80pct_subsamples_5_95"); L.append(f"{n} & {v['vocab']} & {v['prefix_pairs']} & {v['suffix_pairs']} & {r(v['balance'])}" + (f" ({r(ci[0])}--{r(ci[1])})" if ci else "") + " \\\\")
rm = lambda x: r(x).replace('-', '$-$')
G = json.load(open(os.path.join(H, "..", "data", "grammar_matched.json"))); la = G["Linear A"]; kb = G["Linear B (Knossos) matched"]; pr = G["position rho"]
L.append("\\midrule")
L.append(f"Ending entropy, last minus middle sign (bits) & {la['vocab']} & & & Linear A {rm(la['ending_entropy'])}; Knossos matched {rm(kb['ending_entropy']['mean'])} ({rm(kb['ending_entropy']['p5'])} to {rm(kb['ending_entropy']['p95'])}) \\\\")
L.append(f"\\emph{{e}}/\\emph{{o}} syllables, last vs first & & & & Linear A {la['eo_last_first']:.1f}$\\times$; Knossos matched {kb['eo_last_first']['mean']:.1f}$\\times$ ({kb['eo_last_first']['p5']:.1f}--{kb['eo_last_first']['p95']:.1f}) \\\\")
L.append(f"Share of a sign's uses that end a word, $\\rho$ with Knossos & & & & Linear A {r(pr['final']['linear_a_vs_knossos']['mean'])}; Pylos {r(pr['final']['pylos_vs_knossos']['mean'])} ({r(pr['final']['pylos_vs_knossos']['p5'])}--{r(pr['final']['pylos_vs_knossos']['p95'])}) \\\\")
L.append(f"Share of a sign's uses that begin a word, $\\rho$ with Knossos & & & & Linear A {r(pr['initial']['linear_a_vs_knossos']['mean'])}; Pylos {r(pr['initial']['pylos_vs_knossos']['mean'])} ({r(pr['initial']['pylos_vs_knossos']['p5'])}--{r(pr['initial']['pylos_vs_knossos']['p95'])}) \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
open(os.path.join(H, "table_affix.tex"), "w").write("\n".join(L)); print(len(L) - 6, "rows")
