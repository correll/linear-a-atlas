"""Fig. 2 of paper/paper.tex: (A) share of draws in which a known answer is recovered on Linear B cut to multiples of Linear A's text
(data/answerability.json; word classes on the hand-made key: data/z372_result.json); (B) word classes on Linear B from each channel of evidence and from several together
(data/channel_ablation.json). Writes paper/fig_power.pdf."""
import json, os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT = os.environ.get("ATLAS_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = json.load(open(ROOT + "/data/answerability.json"))["questions"]; C = json.load(open(ROOT + "/data/channel_ablation.json"))["linear_b_5fold"]
INK, MUTED, ACC = "#1f2933", "#8a949e", "#2a5b8a"
Q = [("departments", "scribes keep to their goods", "#a33a2b", "s"), ("grammar", "suffixing or prefixing language", "#7b4a7a", "D"), ("classes", "word classes from usage", "#2a5b8a", "o"),
     ("polity", "one state or two", "#c8892f", "^"), ("territory", "provinces of a kingdom", "#6b7738", "v")]
fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.2, 3.5), gridspec_kw=dict(width_ratios=[1.45, 1]))
for q, lab, col, mk in Q:
    xs = sorted(A[q], key=float); ax.plot([float(x) for x in xs], [A[q][x]["power"] for x in xs], marker=mk, ms=4.5, lw=1.5, color=col, label=lab)
H = json.load(open(ROOT + "/data/z372_result.json"))["cells"]; ax.plot([1, 2, 4], [H[f"hand-made key | {k}"]["told_from_chance"] for k in (1, 2, 4)], marker="o", mfc="white", ms=4.5, lw=1.5, ls="--", color="#2a5b8a", label="word classes, hand-made key")
ax.axvline(1, color=INK, lw=.9, ls="--", zorder=0); ax.text(1, 1.075, "Linear A today", color=INK, fontsize=8, ha="center")
ax.axhline(.8, color=MUTED, lw=.8, ls=":", zorder=0); ax.text(.118, .755, "80%", color=INK, fontsize=8, va="top")
ax.set_xscale("log", base=2); ax.set_xticks([.125, .25, .5, 1, 2, 4]); ax.set_xticklabels(["1/8", "1/4", "1/2", "1", "2", "4"]); ax.set_ylim(-.03, 1.05)
ax.set_xlabel("text, in multiples of Linear A's"); ax.set_ylabel("share of draws recovered"); ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(.47, -.2), ncol=2, columnspacing=1.2)
B = [("S", "text statistics"), ("N", "network"), ("G", "findspots"), ("C", "object context"), ("P", "hands"), ("all", "first four together"), ("all+P", "all five together")]
v = [C[k]["bal"] for k, _l in B]; y = list(range(len(B)))[::-1]
bx.barh(y, v, color=[ACC if k.startswith("all") else MUTED for k, _l in B], height=.68); [bx.text(a + .008, b, f"{int(a * 100 + .5 + 1e-9) / 100:.2f}", va="center", fontsize=8, color=INK) for a, b in zip(v, y)]
bx.axvline(.2, color=INK, lw=.9, ls=":"); bx.text(.2, len(B) - .28, "chance", fontsize=8, ha="center", color=INK); bx.set_yticks(y); bx.set_yticklabels([l for _k, l in B]); bx.set_xlim(0, .52); bx.set_ylim(-.6, len(B) - .35); bx.set_xlabel("balanced accuracy")
for a, t in ((ax, "A"), (bx, "B")):
    a.set_title(t, loc="left", fontsize=10, fontweight="bold"); [a.spines[s].set_visible(False) for s in ("top", "right")]; a.tick_params(labelsize=8, colors=INK); a.xaxis.label.set_size(8.5); a.yaxis.label.set_size(8.5)
fig.tight_layout(); fig.savefig(ROOT + "/paper/fig_power.pdf"); print("paper/fig_power.pdf")
