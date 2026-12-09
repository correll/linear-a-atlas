"""Fig. 3: Minoan names in Knossos Linear B with a Greek ending. Reads data/greek_adaptation_3plus.json."""
import json, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(os.path.join(H, "..", "data", "greek_adaptation_3plus.json")))
NEW = {"A-TI-RU", "KA-TA-RE", "TA-NA-TE", "A-KA-TA", "A-TA-NA", "QA-TI-JU"}   # not found in the earlier literature (notes/2026-12-08-literature-check.md)
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
fig = plt.figure(figsize=(7.2, 3.2)); a = fig.add_axes([0.08, 0.15, 0.4, 0.72])
keys = ["KN -o", "KN -a", "KN -e", "PY -o", "PY -a", "PY -e"]; x = range(len(keys))
a.bar([i - .2 for i in x], [D[k]["observed"] for k in keys], .4, color=["#a33a2b"] * 3 + ["#c8892f"] * 3, label="observed")
a.bar([i + .2 for i in x], [D[k]["shuffled_mean"] for k in keys], .4, color="#bbb", label="shuffled sound values (mean)")
for i, k in enumerate(keys):
    p = D[k]["p"]; a.text(i - .2, D[k]["observed"] + .3, "p<0.001" if p < .001 else f"p {p:.2g}", ha="center", fontsize=6.5)
a.set_xticks(list(x)); a.set_xticklabels(["Knossos\n-o", "Knossos\n-a", "Knossos\n-e", "Pylos\n-o", "Pylos\n-a", "Pylos\n-e"])
a.set_ylabel("Linear A words (3+ signs) found\nwith the final vowel changed"); a.legend(frameon=False, fontsize=7)
a.set_title("A  Greek endings on Minoan words, Knossos vs Pylos", loc="left", fontsize=8)
t = fig.add_axes([0.55, 0.05, 0.43, 0.85]); t.axis("off")
t.set_title("B  the 13 Knossos pairs (Linear A → Linear B)", loc="left", fontsize=8)
pairs = D["KN -o"]["pairs"]
for i, (la, lb) in enumerate(pairs):
    t.text(0.02, 0.95 - i * 0.072, la + (" *" if la in NEW else ""), family="monospace", fontsize=7.5, transform=t.transAxes)
    t.text(0.48, 0.95 - i * 0.072, "→  " + lb.lower(), family="monospace", fontsize=7.5, transform=t.transAxes)
t.text(0.02, -0.02, "* not found in the earlier literature", fontsize=6.5, transform=t.transAxes)
fig.savefig(os.path.join(H, "fig3.pdf")); print("ok")
