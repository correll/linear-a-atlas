"""Fig. 4 of paper/paper.tex: what one tablet is worth (data/z309_result.json). Each point is one document left out
of the corpus and added back. Writes paper/fig_replay.pdf."""
import json, os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT = os.environ.get("ATLAS_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(ROOT + "/data/z309_result.json"))["rows"]
INK, MUTED, ACC = "#1f2933", "#7b8794", "#b4441b"
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.9))
x = [r["word_tokens"] for r in R]; y = [r["bits"] for r in R]; n = [r["newly_at_80"] for r in R]
ax[0].scatter(x, y, s=[18 + 22 * k for k in n], c=[ACC if k else MUTED for k in n], alpha=.8, linewidths=0)
for r in sorted(R, key=lambda r: -r["bits"])[:3]: ax[0].annotate(r["id"], (r["word_tokens"], r["bits"]), xytext=(7, 4), textcoords="offset points", fontsize=8, color=INK)
ax[0].set_xlabel("words on the document"); ax[0].set_ylabel("evidence added to the ledger (bits)"); ax[0].set_title("A", loc="left", fontsize=10, fontweight="bold")
ax[0].scatter([], [], s=18, c=MUTED, label="no word newly at 80%"); ax[0].scatter([], [], s=40, c=ACC, label="one or more (larger: more)"); ax[0].axhline(0, color=MUTED, lw=.6, zorder=0); ax[0].legend(frameon=False, fontsize=8, loc="upper left")
mx = max(n); ax[1].bar(range(mx + 1), [sum(1 for k in n if k == v) for v in range(mx + 1)], color=ACC, width=.75)
ax[1].set_xlabel("words newly at 80% or better"); ax[1].set_ylabel("documents"); ax[1].set_title("B", loc="left", fontsize=10, fontweight="bold")
for a in ax:
    for s in ("top", "right"): a.spines[s].set_visible(False)
    a.tick_params(labelsize=8, colors=INK); a.xaxis.label.set_size(8.5); a.yaxis.label.set_size(8.5)
fig.tight_layout(); fig.savefig(ROOT + "/paper/fig_replay.pdf"); print("paper/fig_replay.pdf")
