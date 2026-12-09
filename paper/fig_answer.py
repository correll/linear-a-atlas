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
fig, ax = plt.subplots(figsize=(3.6, 2.6))
for q, L in lab.items():
    if not L or q not in A: continue
    xs = sorted(float(s) for s in A[q]); ys = [A[q][str(x) if str(x) in A[q] else str(int(x))]["power"] for x in xs]
    ax.plot(xs, ys, marker="o", ms=3, color=col[q], label=L)
ax.axvline(1, color="#a33a2b", lw=1, ls="--"); ax.text(1.05, 0.5, "Linear A\ntoday", color="#a33a2b", fontsize=7)
ax.axhline(.8, color="#999", lw=.6, ls=":")
ax.set_xscale("log", base=2); ax.set_xticks([.125, .25, .5, 1, 2, 4]); ax.set_xticklabels(["⅛×", "¼×", "½×", "1×", "2×", "4×"])
ax.set_xlabel("text available (multiples of Linear A's 1,381 words)"); ax.set_ylabel("power (known answer recovered)")
ax.set_ylim(-.02, 1.05); ax.legend(frameon=False, fontsize=6, loc="lower right", bbox_to_anchor=(1.0, 0.08))
fig.tight_layout(); fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig_answer.pdf")); print("ok")
