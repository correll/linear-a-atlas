"""Fig. S1 of v3: the method — an archive graph and the matched known-answer design. Writes paper/fig_method.pdf."""
import os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
H = os.path.dirname(os.path.abspath(__file__))
fig, ax = plt.subplots(figsize=(7.2, 2.9)); ax.set_xlim(0, 10); ax.set_ylim(0, 4); ax.axis("off")
def box(x, y, w, h, t, c):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=c, ec="#555", lw=.6)); ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=7)
def arr(x1, y1, x2, y2): ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=8, color="#555", lw=.7))
nodes = {"document": (1.5, 2.0), "word": (0.5, 3.2), "sign": (0.3, 1.9), "hand": (2.6, 3.2), "seal": (2.8, 1.9), "findspot": (0.7, 0.8), "goods": (2.4, 0.8)}
for k, (x, y) in nodes.items():
    if k != "document": ax.plot([1.5, x], [2.0, y], color="#bbb", lw=.8, zorder=1)
for k, (x, y) in nodes.items():
    ax.scatter([x], [y], s=380 if k == "document" else 260, color="#f2e6d8" if k == "document" else "#e8eef5", ec="#555", lw=.6, zorder=2); ax.text(x, y, k, ha="center", va="center", fontsize=6.5, zorder=3)
ax.text(1.5, 3.85, "an archive as a graph", ha="center", fontsize=8, weight="bold")
box(3.9, 2.4, 2.4, 1.1, "deciphered sister archive\n(Linear B) cut to the\nsame size / hand profile", "#e8eef5")
box(3.9, 0.6, 2.4, 1.1, "undeciphered archive\n(Linear A)", "#f6e3e0")
box(7.0, 2.4, 2.7, 1.1, "known answer recovered?\npower at 1×, 2×, 4× …\n→ answerability map", "#eef3e6")
box(7.0, 0.6, 2.7, 1.1, "only if yes: the same test\non Linear A, judged against\nthe matched distribution", "#eef3e6")
arr(3.3, 2.3, 3.9, 2.9); arr(3.3, 1.7, 3.9, 1.2); arr(6.3, 2.95, 7.0, 2.95); arr(6.3, 1.15, 7.0, 1.15); arr(8.35, 2.4, 8.35, 1.7)
fig.tight_layout(); fig.savefig(os.path.join(H, "fig_method.pdf")); print("ok")
