"""Table S3 of v3: the grammar tests on a third script with a known answer (Cypriot syllabary: Greek vs Eteocypriot),
with Linear B and Linear A for reference. Reads data/cypriot_transfer.json and data/spelling_convention.json;
writes paper/table_transfer.tex."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); D = lambda f: json.load(open(os.path.join(H, "..", "data", f + ".json")))
CT, SC = D("cypriot_transfer"), D("spelling_convention")
F, CV, S = CT["full_corpus"], CT["size_curve"], SC["corpora"]
def r(x): return "--" if x is None else (f"{x:.2f}".replace("-", "$-$"))
def rng(d): return f"{r(d['mean'])} ({r(d['p5'])} to {r(d['p95'])})"
GR, ET, PY, LA = "Greek (Marion, Kurion)", "Eteocypriot (Amathus)", "Linear B Pylos (reference)", "Linear A (reference)"
cols = ["Cypriot Greek", "Eteocypriot", "Linear B", "Linear A"]
rows = [
    ("Word types", str(CT["word_types"][GR]), str(CT["word_types"][ET]), f"{CT['word_types'][PY]} (Pylos)", str(CT["word_types"][LA])),
    ("Word-final $\\rho$ with Knossos, as written", r(F[GR]["final"]), r(F[ET]["final"]), r(F[PY]["final"]), r(F[LA]["final"])),
    ("Word-final $\\rho$, final dead \\emph{-e} dropped", r(F[GR]["final_dropped_dead_e"]), r(F[ET]["final_dropped_dead_e"]), "--", "--"),
    ("Word-initial $\\rho$ with Knossos", r(F[GR]["initial"]), r(F[ET]["initial"]), r(F[PY]["initial"]), r(F[LA]["initial"])),
    ("Prefix/suffix balance", r(F[GR]["balance"]), r(F[ET]["balance"]), r(F[PY]["balance"]), r(F[LA]["balance"])),
    ("Ending entropy at 100 types (bits)", rng(S["Cypriot Greek, as written"]["at_m"]["ending_entropy"]), rng(S["Eteocypriot"]["at_m"]["ending_entropy"]),
     rng(S["Linear B PY"]["at_m"]["ending_entropy"]), rng(S["Linear A"]["at_m"]["ending_entropy"])),
    ("\\quad the same, dead \\emph{-e} dropped", rng(S["Cypriot Greek, dead -e dropped"]["at_m"]["ending_entropy"]), "--", "--", "--"),
    ("Consonant+\\emph{e} at word end / elsewhere", rng(S["Cypriot Greek, as written"]["at_m"]["ce_final_over_other"]), rng(S["Eteocypriot"]["at_m"]["ce_final_over_other"]),
     rng(S["Linear B PY"]["at_m"]["ce_final_over_other"]), rng(S["Linear A"]["at_m"]["ce_final_over_other"])),
    ("\\quad the same, dead \\emph{-e} dropped", rng(S["Cypriot Greek, dead -e dropped"]["at_m"]["ce_final_over_other"]), "--", "--", "--"),
]
power = [("Power to tell Greek from Eteocypriot at " + ", ".join(CV) + " word types", "", "", "", "")]
for lab, key, cmp in (("\\quad word-final $\\rho$, as written", "final", "power_greek_higher"),
                      ("\\quad word-final $\\rho$, dead \\emph{-e} dropped", "final_dropped_dead_e", "power_greek_higher"),
                      ("\\quad prefix/suffix balance", "balance", "power_greek_lower")):
    power.append((lab, " / ".join(r(CV[m][key][cmp]) for m in CV), "", "", ""))
out = ["\\begin{tabular}{p{4.0cm}p{2.2cm}p{2.0cm}p{2.0cm}p{2.0cm}}", "\\toprule", "Measure & " + " & ".join(cols) + " \\\\", "\\midrule"]
out += [" & ".join(x) + " \\\\" for x in rows] + ["\\midrule"]
out += [f"\\multicolumn{{5}}{{l}}{{{power[0][0]}}} \\\\"] + [f"{a} & \\multicolumn{{4}}{{l}}{{{b}}} \\\\" for a, b, *_ in power[1:]]
out += ["\\bottomrule", "\\end{tabular}"]
open(os.path.join(H, "table_transfer.tex"), "w").write("\n".join(out)); print(len(rows) + len(power), "rows")
