"""Fig. 1: (A) Linear A findspots on Crete and in the Aegean, circle area = inscribed objects; (B) the control-first
workflow. Reads data/sites.json and data/coastline.json (Natural Earth)."""
import json, os, math, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(os.path.join(H, "..", "data", f + ".json")))
plt.rcParams.update({"font.size": 8})
fig = plt.figure(figsize=(7.2, 5.4))
a = fig.add_axes([0.03, 0.42, 0.94, 0.56]); a.set_aspect(1 / math.cos(math.radians(35.5)))
C = J("coastline"); g = C["geometry"]
polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
for P in polys:
    for ring in P[:1]:
        xs, ys = zip(*ring); a.fill(xs, ys, color="#efe4cc", ec="#b9a47c", lw=.5)
S = [s for s in J("sites") if s.get("on_map") and s.get("n") and 23.3 < s["lon"] < 26.5 and 34.8 < s["lat"] < 35.8]
COL = {"Administrative clay": "#a33a2b", "Sealing devices": "#2a5b8a", "Religious / votive": "#c8892f", "Pottery & graffiti": "#6b7738"}
for s in sorted(S, key=lambda s: -s["n"]):
    dom = max(COL, key=lambda k: s.get(k, 0))
    a.scatter(s["lon"], s["lat"], s=8 + 3.2 * s["n"] ** .85, color=COL[dom], alpha=.75, ec="white", lw=.5, zorder=3)
    OFF = {"Haghia Triada": (-.32, -.13), "Phaistos": (.22, -.08), "Khania": (0, .13), "Iouktas": (.02, -.07), "Arkhalkhori": (.05, -.07)}
    if s["n"] >= 15:
        dx, dy = OFF.get(s["site"], (0, .05)); a.text(s["lon"] + dx, s["lat"] + dy, s["site"], ha="center", fontsize=6.5, zorder=4)
for k, c in COL.items(): a.scatter([], [], color=c, s=25, label=k)
a.legend(frameon=False, fontsize=6.5, loc="lower left", title="most of a site's objects are", title_fontsize=6.5)
a.set_xlim(23.4, 26.4); a.set_ylim(34.85, 35.75); a.axis("off")
a.text(23.42, 35.72, f"A  Linear A findspots on Crete ({sum(s['n'] for s in S):,} objects at {len(S)} sites shown; circle area = objects)", fontsize=8)
b = fig.add_axes([0.02, 0.02, 0.96, 0.36]); b.axis("off"); b.set_xlim(0, 10); b.set_ylim(0, 3.2)
b.text(0.05, 3.0, "B  every claim follows the same path", fontsize=8)
steps = [("hypothesis\n(director or agent)", "#ebdfc6"), ("test on Linear B,\ncut to Linear A's size", "#d9e4e3"), ("transfer gate on\nLinear A's\nknown words", "#d9e4e3"),
         ("Linear A run with\npermutation null", "#f3d6cf"), ("robustness and\nliterature check", "#e7d6b5"), ("public record:\nfinding, data, site", "#ebdfc6")]
w = 1.45
for i, (t, c) in enumerate(steps):
    x = 0.1 + i * 1.65
    b.add_patch(FancyBboxPatch((x, 1.2), w, 1.2, boxstyle="round,pad=0.04", fc=c, ec="#8b7f6e", lw=.6))
    b.text(x + w / 2, 1.8, t, ha="center", va="center", fontsize=7)
    if i < len(steps) - 1: b.annotate("", xy=(x + w + .2, 1.8), xytext=(x + w + .02, 1.8), arrowprops=dict(arrowstyle="->", lw=.8))
b.text(0.1, 0.65, "fails on Linear B → dropped · fails the gate → not used · weakens → downgraded · published → credited", fontsize=6.8, color="#6e6253")
b.text(0.1, 0.25, "controls: sound values shuffled among signs · documents shuffled among sites · words moved to random slots · labels shuffled · 10,000 draws", fontsize=6.8, color="#6e6253")
fig.savefig(os.path.join(H, "fig1.pdf")); print("ok", len(S))
