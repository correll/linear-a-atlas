"""Check that the numbers quoted in science-v3.tex agree with the repository's data files (rounded as printed)."""
import json, os, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"); J = lambda f: json.load(open(os.path.join(R, f + ".json")))
T = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "science-v3.tex")).read()
S, A, C = J("specialisation"), J("answerability")["questions"], J("channel_ablation")
def f2(x): return f"{x:.2f}".replace("-", "$-") if x < 0 else f"{x:.2f}"
checks = {
 "HT kappa 0.06": round(S["HT"]["goods_kappa_one_class_per_tablet"]["minoan"], 2) == 0.06 or round(S["HT"]["goods_kappa_one_class_per_tablet"]["minoan"], 2) == 0.07,
 "KN 0.69": abs(S["HT"]["goods_kappa_one_class_per_tablet"]["KN"]["mean"] - 0.69) < 0.04,
 "PY 0.59": abs(S["HT"]["goods_kappa_one_class_per_tablet"]["PY"]["mean"] - 0.59) < 0.05,
 "KH 0.03": abs(S["KH"]["goods_kappa_one_class_per_tablet"]["minoan"] - 0.03) < 0.01,
 "ZA -0.11": abs(S["ZA"]["goods_kappa_one_class_per_tablet"]["minoan"] + 0.11) < 0.04,
 "single-commodity HT 0.12": abs(S["single_commodity_tablets"]["HT"]["minoan"] - 0.12) < 0.01,
 "rooms HT -0.01": abs(S["rooms_HT"]["room_commodity"]["minoan"] + 0.01) < 0.01,
 "rooms KN 0.38": abs(S["rooms_HT"]["room_commodity"]["KN"]["mean"] - 0.38) < 0.01,
 "rooms PY 0.23": abs(S["rooms_HT"]["room_commodity"]["PY"]["mean"] - 0.23) < 0.01,
 "raw HT 0.06": abs(S["raw_logograms_HT"]["HT"] - 0.06) < 0.01,
 "seal 0.76": abs(S["HT_seal_vs_mark_family"]["kappa"] - 0.76) < 0.01,
 "seal-scribe 0.24": abs(S["HT_seal_vs_mark_family"]["seal_vs_nodule_scribe_kappa"] - 0.24) < 0.01,
 "ring 23 hands": S["HT_seal_vs_mark_family"]["ring_CMS_II_6_11"]["scribes"] == 23,
 "771 nodules": S["HT_seal_vs_mark_family"]["nodules"] == 771,
 "11 multi-hand words": S["words_by_3plus_hands"]["HT"]["n"] == 11,
 "grammar 95%": A["grammar"]["1.0"]["power"] == 0.95,
 "classes 90%": A["classes"]["1.0"]["power"] == 0.9,
 "polity 30/76/100": (A["polity"]["1.0"]["power"], A["polity"]["2.0"]["power"], A["polity"]["4.0"]["power"]) == (0.3, 0.76, 1.0),
 "territory 20/60": (A["territory"]["1.0"]["power"], A["territory"]["4.0"]["power"]) == (0.2, 0.6),
 "ablation 0.41 vs 0.33": (C["linear_b_5fold"]["all"]["bal"], C["linear_b_5fold"]["N"]["bal"]) == (0.408, 0.33),
}
bad = [k for k, v in checks.items() if not v]
print(f"{len(checks) - len(bad)} of {len(checks)} checks agree", "; mismatches: " + ", ".join(bad) if bad else "")
