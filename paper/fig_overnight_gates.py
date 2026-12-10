"""Candidate supplementary figure (overnight 9-10 Dec 2026, owner to decide): Linear B gates of the factor-graph work.
(a) document-genre priors: leave-one-out genre recovery from the signature alone, + findspot, + scribe (Pylos, Knossos);
(b) word classes inside one archive vs carried to the other archive (slot evidence, + genre factor), HAND KEY only (W5, 10 Dec:
    the wide key's series-format persons made position results partly circular, see CLAUDE.md W2-W4);
(c) the Linear A anchor model with and without word length: words classed non-name and the cross-site check.
Data: data/scribe_prior_lb.json, data/w4_g11_handkey.json, data/fg_anchor_la.json and the NOLEN run recorded in CLAUDE.md.
Writes paper/fig_overnight_gates.pdf."""
import os, json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "..", "data")
sp = json.load(open(os.path.join(D, "scribe_prior_lb.json"))); tr = json.load(open(os.path.join(D, "w4_g11_handkey.json")))   # W5: hand key only (the wide key's series persons are format-defined)
fig, ax = plt.subplots(1, 3, figsize=(9.6, 3.0))
# (a)
cats = ["signature", "+ findspot", "+ scribe"]; keys = ["signature", "+ findspot", "+ scribe"]; w = 0.36
for j, (site, col) in enumerate((("PY", "#5b7fa6"), ("KN", "#c8892f"))):
    v = [sp[site]["accuracy"][k] for k in keys]
    ax[0].bar([i + (j - 0.5) * w for i in range(3)], v, w, color=col, label={"PY": "Pylos", "KN": "Knossos"}[site])
ax[0].set_xticks(range(3)); ax[0].set_xticklabels(cats, fontsize=7); ax[0].set_ylim(0.5, 0.95); ax[0].set_ylabel("genre recovered (leave-one-out)", fontsize=7)
ax[0].legend(fontsize=6, frameon=False); ax[0].set_title("(a) document priors, Linear B", fontsize=8)
# (b)
labs = ["within\nslot", "within\n+ genre", "across\nslot", "across\n+ genre"]
for j, (k, site, col) in enumerate((("KN -> PY", "Pylos", "#5b7fa6"), ("PY -> KN", "Knossos", "#c8892f"))):
    r = tr[k]; v = [r["within_slot"], r["within_slot_genre"], r["transfer_slot"], r["transfer_slot_genre"]]
    ax[1].bar([i + (j - 0.5) * w for i in range(4)], v, w, color=col, label=f"tested on {site}")
    ax[1].axhline(r["commonest"][1], color=col, lw=0.7, ls="--")
ax[1].set_xticks(range(4)); ax[1].set_xticklabels(labs, fontsize=7); ax[1].set_ylim(0, 1); ax[1].set_ylabel("word class right", fontsize=7)
ax[1].legend(fontsize=6, frameon=False); ax[1].set_title("(b) word classes (hand key): inside vs across", fontsize=8)
# (c) Linear A anchor model (co/fg_anchor_la.py): words classed non-name, with and without the word-length feature
v = [316, 4]; ax[2].bar([0, 1], v, 0.5, color=["#7a4f9a", "#b9a0cc"])
for x, t in ((0, "cross-site check\np 0.0005"), (1, "cross-site check\np 0.53")): ax[2].text(x, v[x] + 8, t, ha="center", fontsize=6.5)
ax[2].set_xticks([0, 1]); ax[2].set_xticklabels(["with word length", "without length"], fontsize=7); ax[2].set_ylim(0, 380)
ax[2].set_ylabel("Linear A words classed non-name (of 766)", fontsize=7); ax[2].set_title("(c) Linear A anchor model: a length artifact", fontsize=8)
for a in ax: a.tick_params(labelsize=7); a.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(H, "fig_overnight_gates.pdf")); fig.savefig(os.path.join(H, "fig_overnight_gates.png"), dpi=160); print("ok")
