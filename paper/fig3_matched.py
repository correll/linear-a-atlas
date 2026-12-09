"""Fig. 3 of v3: grammar measures, Linear A against Linear B drawn to Linear A's vocabulary size (mean and 5-95%).
Reads data/affix_matched.json and data/grammar_matched.json; writes paper/fig3_matched.pdf."""
import json, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(os.path.join(H, "..", "data", f + ".json")))
A, G = J("affix_matched"), J("grammar_matched")
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
LA, LB = "#a33a2b", "#2a5b8a"
P = [("A  prefixes vs suffixes", "prefix / suffix enrichment", A["Linear A, all"]["balance"], (A["Linear B matched to all"]["balance_mean"], *A["Linear B matched to all"]["balance_5_95"]), "Linear B"),
     ("B  ending variety", "last − middle sign entropy (bits)", G["Linear A"]["ending_entropy"], tuple(G["Linear B (Knossos) matched"]["ending_entropy"][k] for k in ("mean", "p5", "p95")), "Knossos"),
     ("C  e/o at the word end", "e/o syllables, last ÷ first", G["Linear A"]["eo_last_first"], tuple(G["Linear B (Knossos) matched"]["eo_last_first"][k] for k in ("mean", "p5", "p95")), "Knossos"),
     ("D  word endings like Greek?", "ρ with Knossos, sign's share of uses that end a word", G["position rho"]["final"]["linear_a_vs_knossos"]["mean"], tuple(G["position rho"]["final"]["pylos_vs_knossos"][k] for k in ("mean", "p5", "p95")), "Pylos"),
     ("E  word beginnings like Greek?", "ρ with Knossos, sign's share of uses that begin a word", G["position rho"]["initial"]["linear_a_vs_knossos"]["mean"], tuple(G["position rho"]["initial"]["pylos_vs_knossos"][k] for k in ("mean", "p5", "p95")), "Pylos")]
fig, ax = plt.subplots(1, 5, figsize=(7.2, 2.4))
for a, (t, yl, la, (m, lo, hi), lbn) in zip(ax, P):
    a.errorbar([1], [m], yerr=[[m - lo], [hi - m]], fmt="o", color=LB, capsize=3, ms=4); a.scatter([0], [la], color=LA, s=28, zorder=3)
    a.set_xticks([0, 1]); a.set_xticklabels(["Linear A", lbn + "\nmatched"], fontsize=6.5); a.set_xlim(-.6, 1.6)
    a.set_title(t, loc="left", fontsize=7); a.set_ylabel(yl, fontsize=6)
fig.tight_layout(); fig.savefig(os.path.join(H, "fig3_matched.pdf")); print("ok")
