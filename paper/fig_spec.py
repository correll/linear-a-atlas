"""Figure: Minoan scribes were not departmentalised by commodity. Reads data/specialisation.json; writes paper/fig_spec.pdf."""
import json, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
S = json.load(open(os.path.join(R, "specialisation.json"))); SC = json.load(open(os.path.join(R, "seal_control.json"))); NT = json.load(open(os.path.join(R, "persons_labeller_strict.json")))["names_vs_terms_same_labeller"]
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
LA, KN, PY, TH = "#a33a2b", "#2a5b8a", "#6b8fb3", "#8aa6c8"
fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.6))
# A: hand-commodity kappa, Minoan vs matched Mycenaean
a = ax[0]; rows = [("HT", "Haghia\nTriada"), ("KH", "Khania"), ("ZA", "Zakros")]
for i, (k, lab) in enumerate(rows):
    g = S[k]["goods_kappa_one_class_per_tablet"]
    a.scatter([i], [g["minoan"]], color=LA, s=30, zorder=3, label="Minoan archive" if i == 0 else None)
    for j, (lb, c) in enumerate((("KN", KN), ("PY", PY), ("TH", TH))):
        if lb in g:
            x = i + .15 + .1 * j; a.plot([x, x], [g[lb]["p5"], g[lb]["p95"]], color=c, lw=1.2); a.scatter([x], [g[lb]["mean"]], color=c, s=12, label={"KN": "Knossos", "PY": "Pylos", "TH": "Thebes"}[lb] + " (matched)" if i == 1 else None)
a.axhline(0, color="#999", lw=.6, ls=":"); a.set_xticks(range(3)); a.set_xticklabels([l for _, l in rows]); a.set_ylabel("same-hand goods agreement (kappa)")
a.set_title("A  scribes and their goods", loc="left"); a.legend(frameon=False, fontsize=5.5, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2)
# B: attribution noise needed at Knossos
a = ax[1]; n = S["knossos_attribution_noise_vs_HT"]["knossos_goods_kappa_by_share_reassigned"]
xs = sorted(float(k) for k in n); a.plot([100 * x for x in xs], [n[str(x) if str(x) in n else str(int(x))] if (str(x) in n or str(int(x)) in n) else None for x in xs], color=KN, marker="o", ms=3)
a.axhline(S["knossos_attribution_noise_vs_HT"]["HT_goods_kappa"], color=LA, lw=1, ls="--"); a.text(2, S["knossos_attribution_noise_vs_HT"]["HT_goods_kappa"] + .02, "Haghia Triada", color=LA, fontsize=6)
a.set_xlabel("Knossos hand labels reassigned at random (%)"); a.set_ylabel("kappa"); a.set_title("B  misattribution cannot explain it", loc="left")
# C: where specialisation lives at HT
a = ax[2]; r = S["rooms_HT"]; nt = S["names_vs_terms_HT"]
labs = ["hand–\ngoods", "room–\ngoods", "hand–\nnames", "hand–\nterms", "seal–\nwriting"]
sm = SC["HT_seals_at_TH_goods_profile"]["mark"]
ht = [S["HT"]["goods_kappa_one_class_per_tablet"]["minoan"], r["room_commodity"]["minoan"], NT["names"]["HT_labelled_by_PY"], NT["terms"]["HT_labelled_by_PY"], sm["mean"]]
kn = [S["HT"]["goods_kappa_one_class_per_tablet"]["KN"]["mean"], r["room_commodity"]["KN"]["mean"], NT["names"]["KN_labelled_by_PY"]["mean"], NT["terms"]["KN_labelled_by_PY"]["mean"], None]
x = range(len(labs)); a.bar([i - .2 for i in x], ht, .4, color=LA, label="Haghia Triada")
a.errorbar([4 - .2], [sm["mean"]], yerr=[[sm["mean"] - sm["p5"]], [sm["p95"] - sm["mean"]]], color="#333", lw=.8, capsize=2)
a.bar([i + .2 for i in x if kn[i] is not None], [v for v in kn if v is not None], .4, color=KN, label="Knossos (matched)")
a.bar([4 + .2], [SC["TH_goods"]["seal_all"]["kappa"]], .4, color=TH, label="Thebes sealings")
a.set_xticks(list(x)); a.set_xticklabels(labs, fontsize=5.6); a.set_ylabel("agreement / excess"); a.legend(frameon=False, fontsize=5.5, loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=2)
a.set_title("C  people and seals", loc="left")
fig.tight_layout(); fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig_spec.pdf")); print("ok")
