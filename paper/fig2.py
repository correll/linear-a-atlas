"""Fig. 2 of the paper: a grammar unlike Greek. Reads the repository's data files; writes paper/fig2.pdf."""
import json, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
J = lambda f: json.load(open(os.path.join(R, f + ".json")))
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
LA, KN, PY, CY, ET = "#a33a2b", "#2a5b8a", "#6b8fb3", "#c8892f", "#6b7738"
fig, ax = plt.subplots(2, 3, figsize=(7.2, 4.8)); ax = ax.ravel()
# A, B: word-initial and word-final rates of shared signs, Linear A vs Linear B (Knossos)
S = J("sign_position"); rows = S["rows"]; T = S["tests"]
for i, (k, lab) in enumerate((("initial", "word-initial"), ("final", "word-final"))):
    a = ax[i]; a.scatter([r["b_" + k] for r in rows], [r["a_" + k] for r in rows], s=10, color=LA, alpha=.75)
    a.set_xlabel(f"share {lab}, Linear B (Knossos)"); a.set_ylabel(f"share {lab}, Linear A")
    a.set_title(f"{'AB'[i]}  {lab} use of shared signs\nρ = {T[k]['rho']:.2f} (p {T[k]['p']:.4f})" if T[k]['p'] < .001 else f"{'AB'[i]}  {lab} use of shared signs\nρ = {T[k]['rho']:.2f} (p {T[k]['p']:.2f})", loc="left", fontsize=8)
    m = max(max(r["b_" + k] for r in rows), max(r["a_" + k] for r in rows)); a.plot([0, m], [0, m], color="#999", lw=.6, ls=":")
# C: signs that stand out as prefixes vs suffixes (corrected q < 0.05)
A = J("affix_inventory"); names = {"Linear A": "Linear A", "Linear B Knossos": "Knossos", "Linear B Pylos": "Pylos"}
x = range(len(A)); pre = [sum(r["q"] < .05 for r in c["prefix"]) for c in A]; suf = [sum(r["q"] < .05 for r in c["suffix"]) for c in A]
a = ax[2]; w = .38
a.bar([i - w / 2 for i in x], pre, w, color="#7b4a7a", label="prefix signs"); a.bar([i + w / 2 for i in x], suf, w, color="#999", label="suffix signs")
a.set_xticks(list(x)); a.set_xticklabels([names.get(c["corpus"], c["corpus"]) for c in A]); a.set_ylabel("signs standing out (q < 0.05)")
a.legend(frameon=False); a.set_title("C  affix signs above chance", loc="left", fontsize=8)
# D: entropy of last minus middle sign
E = J("position_entropy")["results"]; keys = [("Linear A", LA), ("Linear B Knossos", KN), ("Linear B Pylos", PY), ("Cypriot (Greek)", CY)]
a = ax[3]; vals = [E[k]["last"] - E[k]["middle"] for k, _ in keys]
a.bar(range(4), vals, color=[c for _, c in keys]); a.axhline(0, color="#333", lw=.6)
a.set_xticks(range(4)); a.set_xticklabels(["Linear A", "Knossos", "Pylos", "Cypriot\nGreek"]); a.set_ylabel("entropy last − middle sign (bits)")
a.set_title("D  no favourite endings in Linear A", loc="left", fontsize=8)
# E: e/o share by syllable position
V = [x for x in J("vowel_position") if x.get("corpus")]; pos = ["first", "middle", "penult", "last"]
a = ax[4]
for x_, c in zip(V, [LA, "#d98b7f", KN, PY]):
    a.plot(range(4), [x_["e_o_share_by_position"][p] for p in pos], marker="o", ms=3, color=c, label=x_["corpus"].replace("Linear B ", ""))
a.set_xticks(range(4)); a.set_xticklabels(["first", "middle", "next to\nlast", "last"]); a.set_ylabel("share of e/o syllables")
a.legend(frameon=False, fontsize=7); a.set_title("E  e and o by position in the word", loc="left", fontsize=8)
# F: vowel profile, Greek / Eteocypriot control
C = J("cypriot_profiles")["profiles"]; ks = [("Linear A", LA), ("Linear B", KN), ("Greek Cypriot", CY), ("Eteocypriot", ET)]
a = ax[5]; w = .2
for j, (k, c) in enumerate(ks):
    a.bar([i + (j - 1.5) * w for i in range(5)], C[k]["all"], w, color=c, label=k)
a.set_xticks(range(5)); a.set_xticklabels(list("aeiou")); a.set_ylabel("share of syllables")
B = J("cypriot_profiles")["bootstrap_linear_a_closer_to_eteocypriot"]
a.legend(frameon=False, fontsize=6.5); a.set_title(f"F  vowels, Greek vs Eteocypriot\nLinear A nearer Eteocypriot: {B['all']:.0%}", loc="left", fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig2.pdf")); print("ok")
