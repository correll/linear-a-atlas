"""Figure: answerability map — power to recover the known answer on Linear B cut to multiples of Linear A's text.
Reads data/answerability.json; writes paper/fig_answer.pdf."""
import json, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
A = json.load(open(os.path.join(R, "answerability.json")))["questions"]
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
lab = {"grammar": "grammar type (suffixing vs prefixing)", "classes": "word classes from usage", "polity": "same state vs different state",
       "territory": "provinces of a state", "departments": "scribes keep to their goods", "polity_integrated": None}
col = {"grammar": "#7b4a7a", "classes": "#2a5b8a", "polity": "#c8892f", "territory": "#6b7738", "departments": "#a33a2b"}
fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.2, 3.1), gridspec_kw=dict(width_ratios=[1.6, 1]))
for q, L in lab.items():
    if not L or q not in A: continue
    xs = sorted(float(s) for s in A[q]); ys = [A[q][str(x) if str(x) in A[q] else str(int(x))]["power"] for x in xs]
    ax.plot(xs, ys, marker="o", ms=3, color=col[q], label=L)
ax.axvline(1, color="#a33a2b", lw=1, ls="--"); ax.text(1.05, 0.22, "Linear A\ntoday", color="#a33a2b", fontsize=7)
ax.axhline(.8, color="#999", lw=.6, ls=":")
ax.set_xscale("log", base=2); ax.set_xticks([.125, .25, .5, 1, 2, 4]); ax.set_xticklabels(["⅛×", "¼×", "½×", "1×", "2×", "4×"])
ax.set_xlabel("text available (multiples of Linear A's 1,381 words)"); ax.set_ylabel("power (known answer recovered)")
ax.set_ylim(-.02, 1.05); ax.legend(frameon=False, fontsize=6, loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=2)
C = json.load(open(os.path.join(R, "channel_ablation.json")))["linear_b_5fold"]
names = [("S", "text\nstatistics"), ("N", "network"), ("G", "geography"), ("C", "context"), ("P", "scribal\nhands"), ("all", "combined"), ("all+P", "combined\n+ hands")]
vals = [C[k]["bal"] for k, _ in names if k in C]; labs = [l for k, l in names if k in C]
bx.bar(range(len(vals)), vals, color=["#999"] * (len(vals) - 2) + ["#2a5b8a", "#2a5b8a"]); bx.axhline(.2, color="#a33a2b", lw=.6, ls=":"); bx.text(0, .205, "chance", color="#a33a2b", fontsize=6)
bx.set_xticks(range(len(vals))); bx.set_xticklabels(labs, fontsize=6, rotation=45, ha="right"); bx.set_ylabel("balanced accuracy, blind Linear B"); bx.set_title("B  word kinds by channel", loc="left", fontsize=8)
ax.set_title("A  power vs text available", loc="left", fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig_answer.pdf")); print("ok")
