"""Fig. 4: calibration of word kinds. Reads data/gate_blind_lb*.json and data/factors.json."""
import json, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(os.path.join(H, "..", "data", f + ".json")))
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.0))
a = ax[0]; a.plot([0, 1], [0, 1], ls=":", color="#999", lw=.8)
for f, c, lab in (("gate_blind_lb", "#2a5b8a", "Linear B, Knossos + Pylos"), ("gate_blind_lb_kn", "#a33a2b", "Linear B, Knossos only (name-heavy)")):
    B = J(f)["bins"]; xs = [b["mean_probability"] for b in B.values()]; ys = [b["accuracy"] for b in B.values()]; ss = [b["share"] for b in B.values()]
    a.plot(xs, ys, color=c, lw=1); a.scatter(xs, ys, s=[300 * v + 8 for v in ss], color=c, alpha=.8, label=lab)
a.set_xlabel("probability given to the winning kind"); a.set_ylabel("share right"); a.set_xlim(0, 1); a.set_ylim(0, 1)
a.legend(frameon=False, fontsize=6.5, loc="lower right", markerscale=0.5); a.set_title("A  blind run on Linear B at Linear A's size\n(dot size = share of words)", loc="left", fontsize=8)
F = J("factors"); g = F["G5"]
bars = [("Linear A corpus", g["by_m"]["m=10"]["accuracy"], "#a33a2b"), ("scrambled corpus", F["G4_scrambled_corpus_accuracy"], "#d98b7f"),
        ("Linear B tables only", g["by_m"]["LB only"]["accuracy"], "#6b8fb3"), ("commonest kind", g["majority_baseline"], "#bbb"),
        ("kinds shuffled", F["G4_shuffled_anchor_kinds_accuracy"], "#ddd")]
a = ax[1]; a.barh(range(len(bars))[::-1], [b[1] for b in bars], color=[b[2] for b in bars])
a.set_yticks(range(len(bars))[::-1]); a.set_yticklabels([b[0] for b in bars])
for i, b in enumerate(bars): a.text(b[1] + .01, len(bars) - 1 - i, f"{b[1]:.0%}", va="center", fontsize=7)
a.set_xlim(0, 1); a.set_xlabel("leave-one-out accuracy on Linear A's 55 known words")
a.set_title("B  usage model on Linear A, with controls", loc="left", fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(H, "fig4.pdf")); print("ok")
