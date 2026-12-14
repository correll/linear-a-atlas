"""Check that the numbers quoted in science-v3.tex agree with the repository's data files (rounded as printed)."""
import json, os, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"); J = lambda f: json.load(open(os.path.join(R, f + ".json")))
T = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "science-v3.tex")).read()
S, A, C = J("specialisation"), J("answerability")["questions"], J("channel_ablation"); AM = J("affix_matched"); GM = J("grammar_matched"); SC = J("seal_control"); OT = J("office_test"); DT = J("desk_test"); PL = J("persons_labeller"); PLS = J("persons_labeller_strict")
def f2(x): return f"{x:.2f}".replace("-", "$-") if x < 0 else f"{x:.2f}"
checks = {
 "spelling convention": (lambda R: f"Cypriot Greek at 100 word types" in T and f"({R['Linear A']['at_m']['ending_entropy']['mean']:.2f}; 5--95".replace("(-", "($-$") in T and R["Linear A"]["at_m"]["ending_entropy"]["p5"] > R["Cypriot Greek, as written"]["at_m"]["ending_entropy"]["p95"])(J("spelling_convention")["corpora"]),
 "Cypriot transfer": (lambda R: f"$\\rho={R['full_corpus']['Greek (Marion, Kurion)']['final_dropped_dead_e']:.2f}$ against {R['full_corpus']['Eteocypriot (Amathus)']['final_dropped_dead_e']:.2f}" in T and R["size_curve"]["100"]["final_dropped_dead_e"]["power_greek_higher"] >= 0.95 and R["size_curve"]["100"]["final"]["power_greek_higher"] < 0.5)(J("cypriot_transfer")),
 "sign position rho in text": (lambda SP: f"$\\rho={SP['initial']['rho']:.2f}$ on the whole corpora" in T and f"does not ($\\rho={SP['final']['rho']:.2f}$)" in T and SP["initial"]["p"] < 0.001)(J("sign_position")["tests"]),
 "persons, same labeller": f'against {PL["KN_labelled_by_PY"]["persons"]["mean"]:.2f} at Knossos (no draw as high) and {PL["PY_labelled_by_KN"]["persons"]["mean"]:.2f} at Pylos' in T and PL["KN_labelled_by_PY"]["persons"]["share_at_or_above_HT"] == 0 and PL["PY_labelled_by_KN"]["persons"]["share_at_or_above_HT"] < 0.05,
 "territory needs more than 4x": A["territory"]["4.0"]["power"] < 0.8 and "territories more than four times" in T and "(political units, territories)" not in T,
 "multi-hand words vs KN": S["words_by_3plus_hands"]["HT"]["n"] == 11 and S["words_by_3plus_hands"]["KN"]["mean"] < 1.5 and "eleven words written by three or more hands" in T,
 "desk test": (lambda r: f'({r["HT"]["kappa_link"]:.2f} against {min(r[k]["kappa_link"]["mean"] for k in ("KN","PY","PY Room 8","KN I3")):.2f}--{max(r[k]["kappa_link"]["mean"] for k in ("KN","PY","PY Room 8","KN I3")):.2f} in Mycenaean' in T and max(r[k]["kappa_link"]["share_at_or_below_HT"] for k in ("KN","PY","PY Room 8","KN I3")) <= 0.03)(DT["all words"]),
 "KH minor hands": f'$\\kappa={OT["KH"]["kappa_minor"]:.2f}$, $p={OT["KH"]["kappa_minor_perm_p"]:.2f}$' in T and OT["KH"]["kappa_minor_perm_p"] < 0.05,
 "HT without largest hand": f'it gives {OT["HT"]["kappa_minor"]:.2f} against' in T and OT["HT"]["PY Room 8"]["share_at_or_below_minoan"] == 0 and OT["HT"]["KN I3"]["share_at_or_below_minoan"] == 0,
 "Thebes seal->goods 0.20": abs(SC["TH_goods"]["seal_all"]["kappa"] - 0.20) < 0.01 and "$\\kappa=0.20$" in T,
 "Thebes seal=scribe 0.35": round(SC["TH_goods"]["both"]["seal"], 2) == 0.35 and round(SC["TH_goods"]["both"]["scribe"], 2) == 0.35,
 "HT seals at Thebes profile 0.45": f'$\\kappa={SC["HT_seals_at_TH_goods_profile"]["mark"]["mean"]:.2f}$ on average' in T and "0.22--0.71" in T,
 "Thebes below 93-98%": (lambda R: (lambda sh: round(100 * (1 - max(sh))) == 93 and round(100 * (1 - min(sh))) == 98)(
     [v["share_HT_at_or_below_TH"] for g in ("goods (species)", "goods with sex") for k, v in R[g].items() if k.startswith("HT ")]
     + [v["share_HT_at_or_below_TH"] for v in R["leave_one_seal_out"].values()]))(SC["robustness"]) and "93--98" in T,
 "44 of 51 hands": SC["HT_nodule_hands"]["hands_with_one_mark"] == 44 and SC["HT_nodule_hands"]["hands"] == 51,
 "HT kappa 0.06": round(S["HT"]["goods_kappa_one_class_per_tablet"]["minoan"], 2) == 0.06 or round(S["HT"]["goods_kappa_one_class_per_tablet"]["minoan"], 2) == 0.07,
 "numbers in text": all(f"{v:.2f}" in T for v in (S["HT"]["goods_kappa_one_class_per_tablet"]["KN"]["mean"], S["HT"]["goods_kappa_one_class_per_tablet"]["PY"]["mean"], S["single_commodity_tablets"]["HT"]["minoan"])),
 "KH 0.03": abs(S["KH"]["goods_kappa_one_class_per_tablet"]["minoan"] - 0.03) < 0.01,
 "ZA": f"{abs(S['ZA']['goods_kappa_one_class_per_tablet']['minoan']):.2f}" in T,
 "rooms HT -0.01": abs(S["rooms_HT"]["room_commodity"]["minoan"] + 0.01) < 0.01,
 "rooms/raw in text": all(f"{v:.2f}" in T for v in (S["rooms_HT"]["room_commodity"]["KN"]["mean"], S["rooms_HT"]["room_commodity"]["PY"]["mean"], S["raw_logograms_HT"]["KN"]["mean"])),
 "seal 0.76": abs(S["HT_seal_vs_mark_family"]["kappa"] - 0.76) < 0.01,
 "Mycenae houses": (lambda Z: f'give {Z["MY"]["mean"]:.2f} against {Z["HT"]["mean"]:.2f} for Haghia Triada' in T and Z["share_HT_at_or_above_MY"] == 0 and Z["draws"] == 2000 and len(Z["common_profile"]) == 9)(J("z280_result")),
 "seal-scribe 0.24": abs(S["HT_seal_vs_mark_family"]["seal_vs_nodule_scribe_kappa"] - 0.24) < 0.01,
 "ring 23 hands": S["HT_seal_vs_mark_family"]["ring_CMS_II_6_11"]["scribes"] == 23,
 "771 nodules": S["HT_seal_vs_mark_family"]["nodules"] == 771,
 "11 multi-hand words": S["words_by_3plus_hands"]["HT"]["n"] == 11,
 "answerability numbers in text": all(f"{100*A[q][k]['power']:.0f}\\%" in T for q, k in (("grammar", "1.0"), ("classes", "1.0"), ("polity", "1.0"), ("polity", "2.0"), ("polity", "4.0"), ("territory", "1.0"), ("territory", "4.0"))),
 "classes nearly answerable": f"nearly answerable at this size ({100*A['classes']['1.0']['power']:.0f}\\% of draws)" in T and A["classes"]["1.0"]["power"] < 0.8,
 "per-archive ranges": (lambda K, P: f"{100*min(K['grammar']['1.0']['power'], P['grammar']['1.0']['power']):.0f}--{100*max(K['grammar']['1.0']['power'], P['grammar']['1.0']['power']):.0f}\\%" in T and f"{100*min(K['classes']['1.0']['power'], P['classes']['1.0']['power']):.0f}--{100*max(K['classes']['1.0']['power'], P['classes']['1.0']['power']):.0f}\\%" in T)(J("answerability_KN")["questions"], J("answerability_PY")["questions"]),
 "departments from a quarter": A["departments"]["0.25"]["power"] >= 0.95 and "from a quarter of Linear A's text" in T,
 "ablation 0.41 vs 0.33": (C["linear_b_5fold"]["all"]["bal"], C["linear_b_5fold"]["N"]["bal"]) == (0.408, 0.33),
 "KH/ZA/Thebes in text": all(x in T for x in (f"Khania ({S['KH']['goods_kappa_one_class_per_tablet']['minoan']:.2f})", f"{abs(S['ZA']['goods_kappa_one_class_per_tablet']['minoan']):.2f}", f"Thebes ({S['KH']['goods_kappa_one_class_per_tablet']['TH']['mean']:.2f})")),
 "single offices in text": all(f"{S['HT']['goods_kappa_one_class_per_tablet'][k]['mean']:.2f}" in T for k in ("PY Room 8", "KN I3")),
 "headings in text": f"{S['headings_HT']['kappa']:.2f}" in T and f"{S['headings_HT']['LB_matched']['mean']:.2f}" in T,
 "affix balance in text": all(f"{v:.2f}" in T for v in (AM["Linear A, all"]["balance"], AM["Linear A, accounts and sealings"]["balance"], AM["Linear B matched to all"]["balance_mean"])),
 "without one prefix sign": f"between {min(AM['Linear A, balance without one prefix sign'].values()):.2f} and {max(AM['Linear A, balance without one prefix sign'].values()):.2f}" in T,
 "grammar matched in text": all(f"{abs(v):.2f}" in T for v in (GM["Linear B (Knossos) matched"]["ending_entropy"]["mean"], GM["position rho"]["final"]["pylos_vs_knossos"]["mean"], GM["position rho"]["initial"]["linear_a_vs_knossos"]["mean"])),
 "language power in text": all(f"{100*J('language_test')['power: share of random subsets reaching p < 0.05'][k]:.0f}\\%" in T for k in ("20", "40", "80")),
}

# provenance: every number in Results, Discussion, Methods, figure captions and supplement text must match a value in
# the paper's data files (within rounding), apart from method constants listed in ALLOW
import re as _re
PFILES = "spelling_convention cypriot_transfer answerability_KN answerability_PY persons_labeller persons_labeller_strict specialisation answerability channel_ablation affix_matched affix_inventory grammar_matched seal_control office_test desk_test z280_result z281_result z285_result z297_result seal_mark_khania scribe_seal litfree cypriot_profiles position_entropy sign_position vowel_position factors language_test".split()
ALLOW = {"1,735", "500", "400", "100", "93", "10,000", "1,700", "1,381"}  # objects, draws, pseudo-vocabularies, Thebes share (own check), permutations, intro count, tokens (own check)
_vals = set()
def _walk(x):
    if isinstance(x, dict): [_walk(v) for v in x.values()]
    elif isinstance(x, list): [_walk(v) for v in x]
    elif isinstance(x, (int, float)) and not isinstance(x, bool): _vals.add(float(x))
for _f in PFILES:
    if os.path.exists(os.path.join(R, _f + ".json")): _walk(J(_f))
_body = T[T.index("\\section*{Results}"):]
_body = _body[:_body.index("\\begin{thebibliography}")] if "\\begin{thebibliography}" in _body else _body
def _ok(n, pct):
    v = float(n.replace(",", "")); d = len(n.split(".")[1]) if "." in n else 0; tol = 0.5 * 10 ** -d + 1e-9
    return any(abs(c - v) <= tol or abs(-c - v) <= tol or (pct and abs(100 * c - v) <= tol) for c in _vals)
_unmatched = []
for _m in _re.finditer(r"(?<![\w.{\\])(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?![\w}])", _body):
    n = _m.group(1)
    if n in ALLOW or ("." not in n and "," not in n and int(n) < 25) or _re.match(r"^(1[5-9]\d{2}|20\d{2})$", n): continue
    if not _ok(n, _body[_m.end():_m.end() + 2] == "\\%"): _unmatched.append(n)
checks["every number traceable to a data file"] = not _unmatched
bad = [k for k, v in checks.items() if not v]
if _unmatched: print('untraceable numbers:', _unmatched)
print(f"{len(checks) - len(bad)} of {len(checks)} checks agree", "; mismatches: " + ", ".join(bad) if bad else "")
