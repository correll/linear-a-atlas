"""Every number printed in paper/paper.tex, read from the repository's data files and written as LaTeX macros to
paper/numbers.tex. The paper holds no typed-in result: rerun this after any rebuild (a new artifact, a corrected
reading) and the PDF follows the data. Run: python paper/make_numbers.py [--check]
--check compares with the existing numbers.tex and lists every macro whose value moved, without writing."""
import json, os, sys, collections
ROOT = os.environ.get("ATLAS_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT + "/analysis/co")
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
M = collections.OrderedDict(); SRC = {}
def put(name, value, src):
    assert name.isalpha() and name not in M, name; M[name] = str(value); SRC[name] = src
f2 = lambda x: f"{x:.2f}".replace("-", "$-$"); f1 = lambda x: f"{x:.1f}".replace("-", "$-$"); pc = lambda x: f"{100 * x:.0f}"; pc1 = lambda x: f"{100 * x:.1f}"
num = lambda n: f"{n:,}"
def pv(p): return "<0.0001" if p < 0.0001 else (f"{p:.4f}".rstrip("0") if p < 0.001 else (f"{p:.3f}" if p < 0.01 else f"{p:.2f}"))

# ---- the corpus and the store
E = J("evidence"); S = E["summary"]; L = E["ledger"]; O = J("objects")
import corpus_corrections
docs = corpus_corrections.load_lineara()
toks = [t.text for d in docs for t in d.tokens if t.kind.value == "word" and "-" in t.text]
put("nObjects", num(len(O)), "objects"); put("nDocs", num(len(docs)), "corpus"); put("nTokens", num(len(toks)), "corpus"); put("nTypes", num(S["word_types"]), "evidence")
put("nOnce", pc(sum(1 for c in collections.Counter(toks).values() if c == 1) / S["word_types"]), "corpus")
put("nRows", S["rows"], "evidence"); put("nWithEvidence", S["with_evidence"], "evidence"); put("nAtEighty", S["something_at_80"], "evidence")
put("nBenchRows", sum(1 for r in json.load(open(os.path.join(os.environ.get("ATLAS_ROOT", "."), "data", "evidence.json")))["rows"] if r["factor"] == "bench"), "evidence")
put("nAnchorRows", sum(1 for r in json.load(open(os.path.join(os.environ.get("ATLAS_ROOT", "."), "data", "evidence.json")))["rows"] if r["factor"] == "anchor"), "evidence")
import re as _re, glob as _glob; _T = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paper.tex")).read(); _a = _T.index("\\begin{tabular}", _T.index("\\label{tab:gates}")); _g = [r.split("&")[-1].strip() for r in _T[_a:_T.index("\\end{tabular}", _a)].split("\\\\") if r.count("&") >= 2][1:]; _ps = sum(1 for x in _g if x.startswith("passes") and "not entered" not in x); _fl = sum(1 for x in _g if x.startswith("fails")); put("gatesN", len(_g), "paper.tex Table 2"); put("gatesPass", _ps, "paper.tex Table 2"); put("gatesFail", _fl, "paper.tex Table 2"); put("gatesOther", len(_g) - _ps - _fl, "paper.tex Table 2"); put("regKeys", len(_glob.glob(os.path.join(os.environ.get("ATLAS_ROOT", "."), "data", "z*_key.json"))), "data/z*_key.json")
put("nFineEighty", S["posterior_80"], "evidence"); put("nNameOnly", S["name_class_only_80"], "evidence"); put("nProbable", S["probable_50_80"], "evidence")
put("nTwoClues", S["two_or_more_factors"], "evidence"); put("nConflicts", S["conflicts"], "evidence")
for k, n in (("person", "kPerson"), ("place", "kPlace"), ("transaction", "kTransaction"), ("religious", "kReligious"), ("other", "kOther")): put(n, S["kinds_at_80"].get(k, 0), "evidence")
read = sum(1 for w in toks if w in L and L[w]["label_p"] >= .8); put("shareTokensRead", pc(read / len(toks)), "evidence + corpus")
long_ = [[t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text] for d in docs]; long_ = [w for w in long_ if len(w) >= 4]
put("nLongDocs", len(long_), "corpus"); put("nDarkDocs", sum(1 for w in long_ if not any(x in L and L[x]["label_p"] >= .8 for x in w)), "evidence + corpus")
bf = collections.Counter(r["factor"] for r in E["rows"])
for k, n in (("list", "rList"), ("unit list", "rUnit"), ("entry slot", "rEntry"), ("usage", "rUsage"), ("anchor", "rAnchor"), ("findspot", "rFindspot"), ("people count", "rPeople"), ("arithmetic", "rArithmetic"), ("derivation", "rDerivation")): put(n, bf.get(k, 0), "evidence rows")
put("rSign", bf.get("logogram", 0) + bf.get("vessel name", 0), "evidence rows")
put("bitsTotal", num(round(sum(x["bits"] for x in L.values()))), "evidence")
# ---- calibration of the combination (X2)
X = J("x2_combination"); a = X["list+unit"]
put("xStated", f2(a["stated_mean"]), "x2_combination"); put("xObserved", f2(a["observed"]), "x2_combination"); put("xWords", a["words"], "x2_combination")
put("xLo", f2(a["observed_80_ci95"][0]), "x2_combination"); put("xHi", f2(a["observed_80_ci95"][1]), "x2_combination")
put("xListStated", f2(X["list only"]["stated_mean"]), "x2_combination"); put("xListObserved", f2(X["list only"]["observed"]), "x2_combination")
put("xUnitStated", f2(X["unit only"]["stated_mean"]), "x2_combination"); put("xUnitObserved", f2(X["person_or_title_share_post_hoc"]["unit only"]), "x2_combination")
# ---- document layer on Linear B
F = J("findspot_gate_lb"); K = J("scribe_prior_lb")
for s, n in (("PY", "Py"), ("KN", "Kn")):
    put("find" + n + "Base", pc1(F[s]["baseline_accuracy"]), "findspot_gate_lb"); put("find" + n + "With", pc1(F[s]["findspot_accuracy"]), "findspot_gate_lb")
    put("find" + n + "Lo", pc1(F[s]["gain_ci95"][0]), "findspot_gate_lb"); put("find" + n + "Hi", pc1(F[s]["gain_ci95"][1]), "findspot_gate_lb")
    put("hand" + n + "Base", pc1(K[s]["accuracy"]["signature"]), "scribe_prior_lb"); put("hand" + n + "With", pc1(K[s]["accuracy"]["+ scribe"]), "scribe_prior_lb")
    put("hand" + n + "Lo", pc1(K[s]["scribe_gain_ci95"][0]), "scribe_prior_lb"); put("hand" + n + "Hi", pc1(K[s]["scribe_gain_ci95"][1]), "scribe_prior_lb")
G = J("factor_graph_lb"); t = G["KN -> PY"]["test"]
put("tiePyBase", pc1(t["signature only"]["accuracy"]), "factor_graph_lb"); put("tiePyFull", pc1(t["full (tuned)"]["accuracy"]), "factor_graph_lb")
put("tiePeopleBase", f2(t["signature only"]["recall"]["people"]), "factor_graph_lb"); put("tiePeopleFull", f2(t["full (tuned)"]["recall"]["people"]), "factor_graph_lb")
t = G["PY -> KN"]["test"]; put("tieKnBase", pc1(t["signature only"]["accuracy"]), "factor_graph_lb"); put("tieKnFull", pc1(t["full (tuned)"]["accuracy"]), "factor_graph_lb")
H = J("fg_hub_lb"); put("hubNone", pc1(H["full, hub limit 20"]), "fg_hub_lb"); D = J("fg_degree_lb")["PY"]["21+"]
put("degDocs", D["documents"], "fg_degree_lb"); put("degBase", pc1(D["signature"]), "fg_degree_lb"); put("degFull", pc1(D["full"]), "fg_degree_lb")
# ---- word layer on Linear B
T = J("fg_transfer_lb")
for k, n in (("KN -> PY", "Py"), ("PY -> KN", "Kn")):
    put("within" + n + "Slot", pc1(T[k]["within_slot"]), "fg_transfer_lb"); put("within" + n + "Genre", pc1(T[k]["within_slot_genre"]), "fg_transfer_lb")
    put("transfer" + n, pc1(T[k]["transfer_slot"]), "fg_transfer_lb"); put("transfer" + n + "Genre", pc1(T[k]["transfer_slot_genre"]), "fg_transfer_lb"); put("common" + n, pc1(T[k]["commonest"][1]), "fg_transfer_lb")
C = J("fg_anchor_curve_lb"); c3 = C["curve"]["3"]["no_length"]; c15 = C["curve"]["15"]["no_length"]
put("anchThreePy", f2(c3["PY"]["anchors only"]), "fg_anchor_curve_lb"); put("anchThreeKn", f2(c3["KN"]["anchors only"]), "fg_anchor_curve_lb")
put("anchFifteenPy", f2(c15["PY"]["anchors only"]), "fg_anchor_curve_lb"); put("anchFifteenKn", f2(c15["KN"]["anchors only"]), "fg_anchor_curve_lb")
la = C["linear_a_no_length"]; put("laAnchPerson", la["anchors"]["person"], "fg_anchor_curve_lb"); put("laAnchPlace", la["anchors"]["place"], "fg_anchor_curve_lb"); put("laAnchTrans", la["anchors"]["transaction"], "fg_anchor_curve_lb")
put("laAnchBal", f2(la["loo_balanced"]), "fg_anchor_curve_lb"); put("laAnchAllPerson", la["classes"]["person"], "fg_anchor_curve_lb"); put("laAnchWords", sum(la["classes"].values()), "fg_anchor_curve_lb")
d = J("fg_density_lb")["keep_0.1 (Linear A density), six thinnings"]; put("thinGain", d["pooled_gain_words"], "fg_density_lb"); put("thinWords", d["pooled_test_words"], "fg_density_lb"); put("thinPoints", f1(d["mean_gain_points"]), "fg_density_lb")
A = J("channel_ablation"); b = A["linear_b_5fold"]; best = b["all_vs_best_single"]["best"]
put("chanAll", f2(b["all"]["bal"]), "channel_ablation"); put("chanBest", f2(b[best]["bal"]), "channel_ablation"); put("chanP", pv(b["all_vs_best_single"]["p"]), "channel_ablation"); put("chanWords", b["words"], "channel_ablation")
b = A["linear_a_loo_literature_free"]; put("chanLaAll", f2(b["all"]["bal"]), "channel_ablation"); put("chanLaBest", f2(b[b["all_vs_best_single"]["best"]]["bal"]), "channel_ablation"); put("chanLaP", pv(b["all_vs_best_single"]["p"]), "channel_ablation"); put("chanLaN", b["anchors"], "channel_ablation")
# ---- the join
z = J("z201_tempered_logscore"); put("rhoFit", z["rho"], "z201"); put("joinRhoExact", f2(z["pylos_full"]["rho"][0]), "z201"); put("joinRhoLog", f2(z["pylos_full"]["rho"][1]), "z201")
put("joinSumLog", f"{z['pylos_full']['sum'][1]:.0f}".replace("-", "$-$"), "z201"); put("joinMeanLog", f2(z["pylos_full"]["mean"][1]), "z201"); put("joinMeanExact", f2(z["pylos_full"]["mean"][0]), "z201")
put("joinThRho", f2(z["Thebes"]["rho"][0]), "z201"); put("joinThMean", f2(z["Thebes"]["mean"][0]), "z201")
z = J("z199_knossos_sum_vs_mean")["summary"]; put("sumKn", f2(z["mean"]["sum_WA"]), "z199"); put("meanKn", f2(z["mean"]["mean_WA"]), "z199"); put("sumKnShare", pc(z["sum_gt_mean_WA"]), "z199")
# ---- lore
fm = J("lore/factor_map"); put("loreStatements", len(fm["rows"]), "lore/factor_map"); put("loreFactors", len(fm["merged_factors"]), "lore/factor_map"); put("loreFlags", len(fm["double_count_flags"]), "lore/factor_map")
z = J("z214_result"); put("loreMycWith", z["H1"]["mycenaean_with_word"], "z214"); put("loreMycN", z["H1"]["mycenaean_n"], "z214"); put("loreMinWith", z["H1"]["minoan_only_with_word"], "z214"); put("loreMinN", z["H1"]["minoan_only_n"], "z214"); put("loreP", pv(z["H1"]["p"]), "z214")
put("loreFindWith", z["H2"]["find_with_word"], "z214"); put("loreFindN", z["H2"]["find_n"], "z214"); put("loreImgWith", z["H2"]["image_only_with_word"], "z214"); put("loreImgN", z["H2"]["image_only_n"], "z214")
z = J("z211_la_lore_ladder"); put("ladFlat", f2(z["rung0_flat"]["logscore"]), "z211"); put("ladSex", f2(z["rung2_plus_sex"]["logscore"]), "z211"); put("ladSizes", f2(z["rung3_plus_sizes"]["logscore"]), "z211")
z = J("z168_kind_vs_rule"); put("ruleRight", round(z["rule_acc"] * z["n_known"]), "z168"); put("loreRight", round(z["lore_acc"] * z["n_known"]), "z168"); put("ruleN", z["n_known"], "z168")
z = J("z167_size_robustness"); put("robMedian", round(10 * z["exact_quantiles"]["0.5"]), "z167"); put("robFiles", z["n"], "z167"); put("robBest", round(10 * J("z165_shrinkage")["linear_a"]["exact"]), "z165")
z = J("z207_word_layer"); put("ruleKn", f2(z["KN"]["lore"][0]), "z207"); put("rulePy", f2(z["PY"]["lore"][0]), "z207")
z = J("z197_tree_replication")["pylos_summary"]; put("treeRep", pc(z["W_only"]), "z197")
z = J("z182_sux_kind_controls"); put("suxLore", f2(z["lore"]), "z182"); put("suxRule", f2(z["rule_count_animal"]), "z182"); put("suxShuf", f2(z["shuffled"]["mean"]), "z182"); put("suxP", pv(z["shuffled"]["p"]), "z182")
# ---- Linear A word layer: what fails
z = J("factor_graph_la"); put("fglaEighty", z["at_0_8"]["n"], "factor_graph_la"); put("fglaTitles", z["classes_all"]["title"], "factor_graph_la"); put("fglaTypes", z["word_types"], "factor_graph_la")
u = J("u5_weak_nonperson"); put("puKn", pc(u["gate"]["KN"]["loo_above_median"]), "u5"); put("puPy", pc(u["gate"]["PY"]["loo_above_median"]), "u5"); put("puLa", pc(u["linear_a"]["loo_above_median"]), "u5")
u = J("u7_htlike_lb")["gate"]; put("htlikeKn", pc(u["KN"]["loo_above_median"]), "u7"); put("htlikePy", pc(u["PY"]["loo_above_median"]), "u7")
z = J("z234_result")["pooled"]; put("heldN", z["TF"]["n"], "z234"); put("heldModel", f2(z["TF"]["accuracy"]), "z234"); put("heldRules", f2(z["R2"]["accuracy"]), "z234"); put("heldModelBal", f2(z["TF"]["balanced"]), "z234"); put("heldRulesBal", f2(z["R2"]["balanced"]), "z234")
z = J("meaning_anneal_lb_coarse_doc"); put("annLocal", pc1(z["local"]["mean"]), "meaning_anneal_lb_coarse_doc"); put("annAnneal", pc1(z["annealed"]["mean"]), "meaning_anneal_lb_coarse_doc"); put("annCommon", pc1(z["majority"]["mean"]), "meaning_anneal_lb_coarse_doc")
z = J("language_test")["power: share of random subsets reaching p < 0.05"]; put("langTwenty", pc(z["20"]), "language_test"); put("langForty", pc(z["40"]), "language_test"); put("langEighty", pc(z["80"]), "language_test")
z = J("language_test")["Linear A terms (transaction, religious at 80%+) against Greek"]; put("langLaTerms", z["terms"], "language_test"); put("langLaP", pv(z["p"]), "language_test")
put("gainFindPy", f1(100 * F["PY"]["gain"]), "findspot_gate_lb"); put("gainFindKn", f1(100 * F["KN"]["gain"]), "findspot_gate_lb"); put("gainHandPy", f1(100 * K["PY"]["scribe_gain"]), "scribe_prior_lb"); put("gainHandKn", f1(100 * K["KN"]["scribe_gain"]), "scribe_prior_lb")
put("gainGenrePy", f1(100 * (T["KN -> PY"]["within_slot_genre"] - T["KN -> PY"]["within_slot"])), "fg_transfer_lb"); put("gainGenreKn", f1(100 * (T["PY -> KN"]["within_slot_genre"] - T["PY -> KN"]["within_slot"])), "fg_transfer_lb")
put("ladSigns", J("z211_la_lore_ladder")["rung0_flat"]["n_signs"], "z211"); put("ladGoods", J("z211_la_lore_ladder")["rung0_flat"]["n_goods"], "z211")
pj = R0 = None
# ---- questions asked of the whole graph
Q = J("answerability")["questions"]
for q, n in (("grammar", "ansGrammar"), ("classes", "ansClasses"), ("polity", "ansPolity"), ("territory", "ansTerritory")):
    for s, m in (("1.0", "One"), ("2.0", "Two"), ("4.0", "Four")): put(n + m, pc(Q[q][s]["power"]), "answerability")
put("ansDeptQuarter", pc(Q["departments"]["0.25"]["power"]), "answerability")
_z = J("z235_result"); put("naN", _z["n_nonaccounting"], "z235"); put("naFormula", _z["n_formula"], "z235"); put("naOrderTexts", _z["P1"]["texts"], "z235"); put("naInv", _z["P1"]["inversions"], "z235"); put("naNull", f1(_z["P1"]["null_mean"]), "z235"); assert _z["P1"]["holds"]
_s = J("z255_result"); _k = _s["KN"]; _y = _s["PY"]; put("svSignsKn", _k["signs_scored"], "z255"); put("svExactKn", _k["exact"], "z255"); put("svNullKn", f1(_k["null_exact"]), "z255"); put("svConsKn", _k["consonant"], "z255"); put("svSignsPy", _y["signs_scored"], "z255"); put("svExactPy", _y["exact"], "z255"); put("svPPy", f2(_y["p_exact"]), "z255"); assert _y["p_exact"] > 0.05; _t = J("z262_result"); put("svThin", pc(_t["mean_acc_10_uses"][_t["best"]]), "z262"); put("svThinP", f2(_t["p_null"]), "z262"); assert 0.01 < _t["p_null"]; assert "p < 0.01" in J("z262_key")["predictions"]["P2"]; put("svThinRule", "0.01", "z262_key"); put("svThinNull", pc(_t["null_mean"]), "z262"); assert not _t["P1"]["holds"]
_x = J("z316_all_targets"); assert _x["sites"]["KN"]["unit_person_or_title"] == J("z316_result")["sites"]["KN"]["unit_person_or_title"]; _a = _x["list_transfer"]["KN -> PY"]; _b = _x["list_transfer"]["PY -> KN"]; put("trKnPyStated", f2(_a["mean_stated"]), "z316_all_targets"); put("trKnPyObs", f2(_a["observed"]), "z316_all_targets"); put("trKnPyN", _a["voted"], "z316_all_targets"); put("trPyKnStated", f2(_b["mean_stated"]), "z316_all_targets"); put("trPyKnObs", f2(_b["observed"]), "z316_all_targets"); put("trPyKnN", _b["voted"], "z316_all_targets"); put("trUnitKn", f2(_x["sites"]["KN"]["unit_person_or_title"]), "z316_all_targets"); put("trUnitKnN", _x["sites"]["KN"]["unit_list_words"], "z316_all_targets"); put("trUnitPy", f2(_x["sites"]["PY"]["unit_person_or_title"]), "z316_all_targets"); put("trUnitPyN", _x["sites"]["PY"]["unit_list_words"], "z316_all_targets")
_v = J("z323_result")["sites"]; assert "for _ in range(200):" in open(os.path.join(os.environ.get("ATLAS_ROOT", "."), "analysis", "co", "z323.py")).read(); put("cvShuffles", 200, "analysis/co/z323.py"); _vp = [_v[s][c][k] for s in _v for c in ("hand", "findspot") for k in ("p", "new_p")]; import math as _math; put("cvPmax", f"{_math.ceil(100 * max(_vp)) / 100:.2f}", "z323"); put("cvPall", f"{_math.ceil(100 * max(_v[s][c]['p'] for s in _v for c in ('hand', 'findspot'))) / 100:.2f}", "z323")
_R = collections.defaultdict(set); [_R[r["word"]].add(r["factor"]) for r in E["rows"] if r["factor"] != "bench"]; _FX = {"anchor", "logogram", "vessel name", "arithmetic"}; _at = [w for w, x in E["ledger"].items() if x["label_p"] >= .8]; put("nEightyFixedOnly", sum(1 for w in _at if _R[w] and _R[w] <= _FX), "evidence"); put("nEightyMixed", sum(1 for w in _at if _R[w] & _FX and not _R[w] <= _FX), "evidence"); put("nEightyMeasured", sum(1 for w in _at if not _R[w] & _FX), "evidence")
_u = J("z318_result"); _v = J("z325b_result"); assert _v["linear_a_mix"]["verdict"] == _v["same_mix"]["verdict"] == "TRANSFERS"; _t = _v["linear_a_mix"]["transfer"]; put("trUseKnPyStated", f2(_t["KN->PY"]["stated"]), "z325b"); put("trUseKnPyObs", f2(_t["KN->PY"]["observed"]), "z325b"); put("trUsePyKnStated", f2(_t["PY->KN"]["stated"]), "z325b"); put("trUsePyKnObs", f2(_t["PY->KN"]["observed"]), "z325b"); put("trUseKnPersons", _u["sites"]["KN"]["words_per_class"]["person"], "z318"); put("trUseLaPersons", _u["sites"]["KN"]["linear_a_mix"]["person"], "z318")
_su = J("z327_result"); _sm1, _sh1 = _su["main"], _su["half_the_words"]; assert _su["reproduces_ledger"] and _su["at80"] == sum(1 for x in E["ledger"].values() if x["label_p"] >= .8) and set(_sm1["share_of_draws"]) == {w for w, x in E["ledger"].items() if x["label_p"] >= .8}
_cf = {w: sorted(r["factor"] for r in E["rows"] if r["word"] == w and r["hit_rate"] is not None) for w in E["ledger"]}; _soft = [w for w, v in _sm1["share_of_draws"].items() if v < .95]; _pc = [w for w in _sm1["share_of_draws"] if _cf[w] == ["people count"]]; assert set(_pc) <= set(_soft)
_ul1 = [w for w, x in E["ledger"].items() if _cf[w] == ["unit list"]]; assert len({E["ledger"][w]["label_p"] for w in _ul1}) == 1 and all(E["ledger"][w]["label_p"] < .8 for w in _ul1)
for k_, v_ in (("smpDraws", f"{_su['draws']:,}"), ("smpMedian", int(_sm1["count"]["median"])), ("smpLo", int(_sm1["count"]["q025"])), ("smpHi", int(_sm1["count"]["q975"])), ("smpFirm", _sm1["firm"]), ("smpSoft", _su["at80"] - _sm1["firm"]), ("smpMeasured", _su["with_a_measured_rate"]), ("smpMeasuredFirm", _sm1["firm_with_a_measured_rate"]), ("smpHalfFirm", _sh1["firm"]), ("smpHalfLo", int(_sh1["count"]["q025"])), ("smpHalfHi", int(_sh1["count"]["q975"])),
                ("smpMinWords", min(c["words_behind"] for c in _su["cells"])), ("smpMaxWords", max(c["words_behind"] for c in _su["cells"])), ("smpCells", len(_su["cells"])), ("smpPcOnly", len(_pc)), ("smpPcRate", f2(E["ledger"][_pc[0]]["label_p"])), ("smpUlOnly", len(_ul1)), ("smpUlRate", f2(E["ledger"][_ul1[0]]["label_p"])), ("smpUlWords", next(c["words_behind"] for c in _su["cells"] if c["cell"] == "unit list | alone"))): put(k_, v_, "z327")
_pq = J("z329_result"); _pa = _pq["arms"]; assert _pa["with list vote"]["verdict"] == "FAILS" and _pa["with entry slot"]["verdict"] == "CALIBRATED" and _pa["with unit list"]["verdict"] == "UNDERPOWERED"
_bo = [w for w in E["ledger"] if {"people count", "list"} <= set(_cf[w]) and "unit list" not in _cf[w]]; _a8 = [w for w, x in E["ledger"].items() if x["label_p"] >= .8]; assert all(w in _a8 for w in _bo)
_w = J("z331_result"); _ws, _wx = _w["arms"]["stored"], _w["arms"]["cross-fitted"]; assert _ws["verdict"] == _wx["verdict"] == "FAILS"; _l5 = "log loss, five classes, words with two or more clues"
_wt = list(_ws["wrong_at_80"].items())[:5]; assert {k.split(" ")[0] for k, v in _wt} == {"o-pe-ro", "to-so", "to-sa", "ne-wo", "pa-ra-jo"}; _wn = _ws["at_80"]["cases"] * (1 - _ws["at_80"]["right"]); _sg = lambda v: f"${v:.2f}$"
assert _ws[_l5]["ci95"][1] < 0 < _wx[_l5]["ci95"][1]
for k_, v_ in (("wlDraws", _w["draws"]), ("wlDocs", int(_w["median_size"]["documents"])), ("wlTypes", int(_w["median_size"]["types"])), ("wlKnown", int(_w["median_size"]["known_words"])), ("wlShare", round(100 * _ws["share_of_hidden_words_at_80"])), ("wlCases", f"{_ws['at_80']['cases']:,}"), ("wlWords", _ws["at_80"]["words"]), ("wlStated", f2(_ws["at_80"]["stated"])), ("wlRight", f2(_ws["at_80"]["right"])), ("wlLo", f2(_ws["at_80"]["ci95"][0])), ("wlHi", f2(_ws["at_80"]["ci95"][1])), ("wlNull", f2(_ws["shuffled"])),
                ("wlStatedX", f2(_wx["at_80"]["stated"])), ("wlRightX", f2(_wx["at_80"]["right"])), ("wlLoX", f2(_wx["at_80"]["ci95"][0])), ("wlHiX", f2(_wx["at_80"]["ci95"][1])), ("wlPerson", f2(_ws["by_label"]["person"]["right"])), ("wlPersonStated", f2(_ws["by_label"]["person"]["stated"])), ("wlPersonCases", _ws["by_label"]["person"]["cases"]), ("wlName", f2(_ws["by_label"]["name"]["right"])), ("wlNameStated", f2(_ws["by_label"]["name"]["stated"])), ("wlNameCases", _ws["by_label"]["name"]["cases"]),
                ("wlTopFive", round(100 * sum(v for k, v in _wt) / _wn)), ("wlMid", f2(_ws["between_50_and_80"]["right"])), ("wlMidStated", f2(_ws["between_50_and_80"]["stated"])), ("wlTwoWords", _ws[_l5]["words"]), ("wlAll", f2(_ws[_l5]["all_clues"])), ("wlOne", f2(_ws[_l5]["strongest_clue"])), ("wlDlo", _sg(_ws[_l5]["ci95"][0])), ("wlDhi", _sg(_ws[_l5]["ci95"][1])), ("wlAllX", f2(_wx[_l5]["all_clues"])), ("wlOneX", f2(_wx[_l5]["strongest_clue"])), ("wlDloX", _sg(_wx[_l5]["ci95"][0])), ("wlDhiX", f2(_wx[_l5]["ci95"][1]))): put(k_, v_, "z331")
_t = J("z332_result"); _ts, _tx = _t["arms"]["stored rates"], _t["arms"]["rates from other words"]; _tl = J("z332_la"); _tf = _t["exponent_on_all_key_words"]["all"]["stored rates"]; _tb = _tl["by_exponent"]
assert _t["adopted_form"] is None and _ts["all"]["verdict"] == "HOLDS" and _tx["all"]["verdict"] == "FAILS" and _ts["further"]["verdict"] == _tx["further"]["verdict"] == "FAILS" and _tl["stored"] == E["summary"]["something_at_80"]
_to = _tb[f"{_tf:.2f}"]; assert all(v["lost"] == _to["lost"] and not v["gained"] for v in _tb.values()) and all(E["ledger"][w]["label"] == "name" for w in _to["lost"]) and len(_tb) == 3; _tk = sorted(_tb)
for k_, v_ in (("tpSplits", _t["splits"]), ("tpT", f2(_ts["all"]["exponent_mean"])), ("tpRight", f2(_ts["all"]["right_80"])), ("tpStated", f2(_ts["all"]["stated_80"])), ("tpRightX", f2(_tx["all"]["right_80"])), ("tpStatedX", f2(_tx["all"]["stated_80"])), ("tpRightXo", f2(_tx["untempered"]["right_80"])), ("tpFurther", f2(_ts["further"]["right_80"])), ("tpFurtherX", f2(_tx["further"]["right_80"])), ("tpFinal", f2(_tf)), ("tpMid", _tk[1]), ("tpHigh", _tk[2]), ("tpLa", _to["at_80"]), ("tpLost", len(_to["lost"]))): put(k_, v_, "z332")
_zf = J("z330_result"); _zp, _zq, _zu = _zf["people_count_alone"], _zf["frequency"]["with_titles"], _zf["people_count_with_usage"]; assert _zp["verdict"] == "UNDERPOWERED" and _zf["frequency"]["verdict"] == "LEAVES" and _zu["verdict"] == "CALIBRATED" and not any("frequency" in f for f in _cf.values())
for k_, v_ in (("pcAloneWords", _zp["words"]), ("pcAloneRight", sum(c in ("person", "title", "place") for c in _zp["classes"].values())), ("pcUseObs", f2(_zu["right_80"])), ("pcUseStated", f2(_zu["stated_80"])), ("pcUseWords", _zu["words_80"]), ("freqOld", f2(_zf["frequency"]["bands"]["6-9"]["personal_name"])), ("freqRate", f2(_zq["rate"])), ("freqWords", _zq["words"]), ("freqLoss", f"{_zq['log_loss_with']:.3f}"), ("freqLossNo", f"{_zq['log_loss_without']:.3f}"), ("freqLo", f"${_zq['ci95'][0]:.2f}$"), ("freqHi", f2(_zq["ci95"][1])), ("smpHalfNinety", _sh1["at_least_090"]), ("smpNinety", 90)): put(k_, v_, "z330")
for k_, v_ in (("pcKeyWords", J("people_counts_handkey")["Linear B, word + man/woman sign + number"]["counted 2 or more"]["key_words"]), ("pcDraws", 200), ("pcSlotObs", f2(_pa["with entry slot"]["right_80"])), ("pcSlotStated", f2(_pa["with entry slot"]["stated_80"])), ("pcSlotWords", _pa["with entry slot"]["words_80"]), ("pcListObs", f2(_pa["with list vote"]["right_80"])), ("pcListStated", f2(_pa["with list vote"]["stated_80"])), ("pcListWords", _pa["with list vote"]["words_80"]), ("pcUnitWords", _pa["with unit list"]["words_80"]),
                ("pcLaBoth", len(_bo)), ("pcLaAtRate", sum(E["ledger"][w]["label_p"] == E["ledger"][_pc[0]]["label_p"] for w in _bo))): put(k_, v_, "z329")
put("htObjShare", round(100 * sum(o["site"] == "Haghia Triada" for o in J("objects")) / len(J("objects"))), "objects")
_fa, _fb = J("z328_result"), J("z328b_result"); _fp = _fa["primary"]; _fu = _fa["by_arm"]["usage with others (Z325 B)"]; _fm = _fb["mix_form"]; assert _fa["verdict"] == "UNDECIDED" and _fb["stored"]["at_80"] == _su["at80"] and _fb["stored"]["by_label"] == dict(__import__("collections").Counter(x["label"] for x in E["ledger"].values() if x["label_p"] >= .8)) and set(_fm["relabelled"]) == {"person -> name"} and _fu["ci95"][0] < 0 < _fu["ci95"][1]
_an1 = [w for w in _sm1["share_of_draws"] if _cf[w] == ["anchor"]]; assert all(E["ledger"][w]["label_p"] == .9 for w in _an1) and _fb["anchor"]["0.80"]["lost"] == _fb["anchor"]["0.85"]["lost"] == ["TU-RU-SA"] and not _fb["anchor"]["0.95"]["lost"] and not _fb["anchor"]["0.95"]["gained"]
for k_, v_ in (("mixPerson", str(round(100 * _fa["class_mix"]["person"]))), ("mixCases", _fp["cases"]), ("mixWords", _fp["words"]), ("mixLossFlat", f"{_fp['log_loss']['flat']:.3f}"), ("mixLoss", f"{_fp['log_loss']['mix']:.3f}"), ("mixLo", f"${_fp['ci95'][0]:.2f}$"), ("mixHi", f2(_fp["ci95"][1])), ("mixStatedFlat", f2(_fp["flat"]["stated"])), ("mixRightFlat", f2(_fp["flat"]["right"])), ("mixStated", f2(_fp["mix"]["stated"])), ("mixRight", f2(_fp["mix"]["right"])), ("mixUsageCases", _fu["cases"]),
                ("mixAtEighty", _fm["at_80"]), ("mixStay", _su["at80"] - len(_fm["lost"])), ("mixPersonsToName", _fm["relabelled"]["person -> name"]), ("ancOnly", len(_an1)), ("ancLow", "0.80"), ("ancMid", "0.85"), ("ancHigh", "0.95"), ("ancRate", f2(E["ledger"][_an1[0]]["label_p"])), ("asmAtEighty", _fb["assumed_minus_010"]["at_80"]), ("asmStep", "0.10")): put(k_, v_, "z328")
_ls = J("layout_clue_sensitivity")["runs"]; _d3 = _ls["without unit list and entry slot"]; assert _ls["stored"]["at_80"] == sum(1 for x in E["ledger"].values() if x["label_p"] >= .8) and list(_d3["changes"]) == ["person -> name"]; put("dropAtEighty", _d3["at_80"], "layout_clue_sensitivity"); put("dropLost", _d3["lost"], "layout_clue_sensitivity"); put("dropStay", _ls["stored"]["at_80"] - _d3["lost"], "layout_clue_sensitivity"); assert _d3["at_80"] == _ls["stored"]["at_80"] - _d3["lost"] + _d3["gained"]; assert _d3["gained"] == 1; put("dropGained", _d3["gained"], "layout_clue_sensitivity"); put("dropChanged", _d3["label_changed"], "layout_clue_sensitivity"); put("dropPersons", _d3["labels_at_80"]["person"], "layout_clue_sensitivity")
_ul = {r["word"] for r in E["rows"] if r["factor"] == "unit list"}; _li = [r for r in E["rows"] if r["factor"] == "list"]; _xe = J("x2e_fine_outside")
_app = [r["hit_rate"] if r["word"] in _ul else min(r["hit_rate"], _xe.get(("outside | round 2 raised: " if "second round" in r["value"] else "outside | round 1 ") + r["value"].replace(" (second round)", ""), {}).get("share", r["hit_rate"])) for r in _li]
put("unitNoList", sum(w not in {r["word"] for r in _li} for w in _ul), "evidence"); put("listLowered", sum(a < r["hit_rate"] - 1e-9 for a, r in zip(_app, _li)), "evidence + x2e_fine_outside"); assert not any("second round" in r["value"] for r in _li)
_ob = [r for r in E["rows"] if r["factor"] == "findspot"]; put("objVariants", sum("variant" in r["value"] for r in _ob), "evidence"); put("objUses", sum("uses" in r["value"] for r in _ob), "evidence"); _on = {_re.search(r"\((\d+)\)", r["note"]).group(1) for r in _ob if "uses" in r["value"]}; assert len(_on) == 1; put("objLabelled", int(_on.pop()), "evidence"); put("objRate", f2(_ob[0]["hit_rate"]), "evidence")
_w = J("z325b_result")["same_mix"]; put("trUseMixGapKnPy", f2(_w["transfer"]["KN->PY"]["gap"]), "z325b"); put("trUseMixGapPyKn", f2(_w["transfer"]["PY->KN"]["gap"]), "z325b"); _wb = {s: _w["sites"][s]["bins"] for s in ("KN", "PY")}; put("trBinTopKn", f2(_wb["KN"]["0.9-1.0"]["right"]), "z325b"); put("trBinTopPy", f2(_wb["PY"]["0.9-1.0"]["right"]), "z325b"); put("trBinTwoKn", f2(_wb["KN"]["0.7-0.9"]["right"]), "z325b"); put("trBinTwoPy", f2(_wb["PY"]["0.7-0.9"]["right"]), "z325b"); _ur = sorted((r["hit_rate"] for r in E["rows"] if r["factor"] == "usage"), reverse=True); _uv = sorted(set(_ur), reverse=True); put("useRowsTop", _ur.count(_uv[0]), "evidence"); put("useRowsTwo", _ur.count(_uv[1]), "evidence"); put("useLabelled", sum(_u["sites"]["KN"]["linear_a_mix"].values()), "z318"); put("useRateTop", f2(_uv[0]), "evidence"); put("useRateTwo", f2(_uv[1]), "evidence"); put("useRateThree", f2(_uv[2]), "evidence"); _z0 = J("z320_result"); _z1 = J("z321_result"); assert _z0["verdict"] == _z1["verdict"] == "LOWER"; put("listAllDrop", f2(_z0["drop"]), "z320"); _z5 = {v["incl"]: v["four_class_right"] - v["incl"] for v in J("z325_result")["bins"].values()}; _ud = [_z5[r["hit_rate"]] for r in E["rows"] if r["factor"] == "usage"]; put("useAllDrop", f2(sum(_ud) / len(_ud)), "z325 + evidence"); _z4 = J("z324_result"); assert "100000 if _NL else 2000" in open(os.path.join(os.environ.get("ATLAS_ROOT", "."), "analysis", "kind_ensemble.py")).read(); _sd = _z4["ten_seeds_at_100000_fits"]["runs"]; assert all(set(r["enters_or_leaves"]) <= {"*21F-*118"} and not r["relabelled"] for r in _sd); put("seedFits", "100,000", "analysis/kind_ensemble.py"); put("seedRuns", {10: "ten"}[len(_sd)], "z324"); put("seedShare", f2(J("kind_ensemble_nolen")["lexicon"]["*21F-*118"]["share"]), "kind_ensemble_nolen"); assert J("evidence")["ledger"]["*21F-*118"]["label_p"] < .8; put("trGapMax", f"{max(abs(v['gap']) for q in (_x['list_transfer'], _v['linear_a_mix']['transfer'], _w['transfer']) for v in q.values()):.3f}", "z316_all_targets + z325b")
_y = J("z317_result")["sites"]; put("trSlotKn", f2(_y["KN"]["6+"]["person_title_or_place"]), "z317"); put("trSlotKnN", _y["KN"]["6+"]["key_words"], "z317"); put("trSlotPy", f2(_y["PY"]["6+"]["person_title_or_place"]), "z317"); put("trSlotPyN", _y["PY"]["6+"]["key_words"], "z317")
_s = J("unit_rate_sensitivity")["both_rates"]["runs"]; assert not any(v["fall_below_80"] for v in _s.values()) and all(not v["labels_changed_at_80"] for v in _s.values()); put("sensEightyKn", _s["kn"]["something_at_80"], "unit_rate_sensitivity"); put("sensEightyPy", _s["py"]["something_at_80"], "unit_rate_sensitivity"); put("sensLabelsPy", sum(_s["py"]["labels_changed"].values()), "unit_rate_sensitivity"); put("sensLabelsKn", sum(_s["kn"]["labels_changed"].values()), "unit_rate_sensitivity"); put("sensShift", f2(max(v["largest_shift"] for v in _s.values())), "unit_rate_sensitivity")
P = J("specialisation"); g = P["HT"]["goods_kappa_one_class_per_tablet"]
put("specHtTablets", P["HT"]["tablets"], "specialisation"); put("specHtHands", P["HT"]["hands"], "specialisation"); put("specKnLo", f2(g["KN"]["p5"]), "specialisation"); put("specKnHi", f2(g["KN"]["p95"]), "specialisation"); put("specPyLo", f2(g["PY"]["p5"]), "specialisation"); put("specPyHi", f2(g["PY"]["p95"]), "specialisation"); assert g["KN"]["share_at_or_below_minoan"] == 0 and g["PY"]["share_at_or_below_minoan"] == 0
put("specHt", f2(g["minoan"]), "specialisation"); put("specKn", f2(g["KN"]["mean"]), "specialisation"); put("specPy", f2(g["PY"]["mean"]), "specialisation")
put("specRoomEight", f2(g["PY Room 8"]["mean"]), "specialisation"); put("specKnOffice", f2(g["KN I3"]["mean"]), "specialisation")
s = P["HT_seal_vs_mark_family"]; put("sealNodules", s["nodules_with_scribe"], "specialisation"); put("sealHand", f2(s["seal_vs_nodule_scribe_kappa"]), "specialisation"); put("sealMark", f2(s["kappa"]), "specialisation")
ss = J("scribe_seal"); put("sealThebes", f1(ss["Thebes Wu"]["kappa"]), "scribe_seal"); put("sealKhania", f2(ss["Khania"]["kappa"]), "scribe_seal"); put("sealThebesN", ss["Thebes Wu"]["nodules"], "scribe_seal"); _hp = ss["HT at Thebes profile"]; assert _hp["share_at_or_below_thebes"] == 1.0; put("sealHtAtThLo", f2(_hp["p5"]), "scribe_seal"); put("sealHtAtThHi", f2(_hp["p95"]), "scribe_seal"); put("sealDraws", num(_hp["draws"]), "scribe_seal"); _hk = ss["Khania"]["HT at Khania profile"]; assert float(_hk["p5"]) <= ss["Khania"]["kappa"] <= float(_hk["p95"]); put("sealHtAtKhLo", f2(_hk["p5"]), "scribe_seal"); put("sealHtAtKhHi", f2(_hk["p95"]), "scribe_seal")
put("suxN", J("z181_sux_kind_vs_rule")["all_test"]["n"], "z181")
# ---- what an artifact is worth
V = J("voi_anchors")["Haghia Triada"]; put("voiEntries", V["entry_words"], "voi_anchors"); put("voiNow", V["with_evidence_now"], "voi_anchors"); put("voiKuro", V["words_it_reaches"], "voi_anchors"); put("voiHalf", V["anchors_to_reach_half"], "voi_anchors")
R = J("artifact_updates/HT88"); dd = R["documents"][0]
put("exWords", dd["word_tokens"], "artifact_updates/HT88"); put("exBefore", dd["tokens_read_at_80_before"], "artifact_updates/HT88"); put("exAfter", dd["tokens_read_at_80_after"], "artifact_updates/HT88")
pj = next(w for w in dd["words"] if w["word"] == "PA-JA-RE"); put("exPajareBefore", f2(pj["before"]["p"]), "artifact_updates/HT88"); put("exPajareAfter", f2(pj["after"]["p"]), "artifact_updates/HT88")
_du = next(m for m in R["moved"] if m["word"] == "DU-RE-ZA-SE"); assert R["no_longer_at_80"] == ["DU-RE-ZA-SE"] and len(R["newly_at_80"]) == 5; put("exFallBefore", f2(_du["before"]["p"]), "artifact_updates/HT88"); put("exFallAfter", f2(_du["after"]["p"]), "artifact_updates/HT88"); put("exNew", len(R["newly_at_80"]), "artifact_updates/HT88"); put("exBits", f1(R["bits_after"] - R["bits_before"]), "artifact_updates/HT88"); put("exSeconds", round(R["seconds"]), "artifact_updates/HT88")
if os.path.exists(ROOT + "/data/z310_result.json"):
    z = J("z310_result")["sites"]; import collections as _c
    for s_, n_ in (("KN", "Kn"), ("PY", "Py")):
        t, o = z[s_]["two_plus"], z[s_]["one"]; one = [r for r in z[s_]["rows"] if r["docs"] == 1]
        put("upTwoN" + n_, t["words"], "z310"); put("upTwoBefore" + n_, f"{100 * t['right_before']:.1f}", "z310"); put("upTwoAfter" + n_, f"{100 * t['right_after']:.1f}", "z310")
        put("upTwoDlog" + n_, f"{t['mean_dlog']:.2f}".replace("-", "$-$"), "z310"); put("upTwoLo" + n_, f"{t['ci'][0]:.2f}".replace("-", "$-$"), "z310"); put("upTwoHi" + n_, f"{t['ci'][1]:.2f}".replace("-", "$-$"), "z310")
        put("upOneN" + n_, o["words"], "z310"); put("upOneAfter" + n_, f"{100 * o['right_after']:.1f}", "z310")
        put("upOneCommon" + n_, f"{100 * _c.Counter(r['true'] for r in one).most_common(1)[0][1] / len(one):.1f}", "z310")
        two = [r for r in z[s_]["rows"] if r["docs"] >= 2]; w = [r["dlog"] for r in two if r["after"] != r["true"]]
        put("upWrongDlog" + n_, f"{sum(w) / len(w):.1f}".replace("-", "$-$"), "z310")
if os.path.exists(ROOT + "/data/z311_result.json"):
    z = J("z311_result"); m_ = lambda v, d=2: f"{v:.{d}f}".replace("-", "$-$")
    put("tuRho", f"{z['rho_fitted_at']['KN']:g}", "z311"); put("tuRhoSame", "yes" if z["rho_fitted_at"]["KN"] == z["rho_fitted_at"]["PY"] else "no", "z311")
    for s_, n_ in (("KN", "Kn"), ("PY", "Py")):
        t = z["sites"][s_]; put("tuDlog" + n_, "+" + m_(t["mean_dlog"]), "z311"); put("tuLo" + n_, m_(t["ci"][0]), "z311"); put("tuHi" + n_, m_(t["ci"][1]), "z311")
        put("tuLog" + n_, m_(t["log_true_all"]), "z311"); put("tuLogSum" + n_, m_(t["log_true_all_sum"]), "z311"); put("tuRight" + n_, f"{100 * t['right_all']:.1f}", "z311"); put("tuRightSum" + n_, f"{100 * t['right_all_sum']:.1f}", "z311")
if os.path.exists(ROOT + "/data/z325b_result.json"):
    z = J("z325b_result")["arms"]
    for k_, n_ in (("usage + unit list (no list vote)", "UU"), ("usage + list + unit list", "ULU"), ("usage + list (no unit list)", "UL"), ("all units pooled", "All")):
        t = z[k_]; put("pair" + n_ + "Stated", f2(t["stated_mean_80"]), "z325b"); put("pair" + n_ + "Obs", f2(t["observed_80"]), "z325b"); put("pair" + n_ + "Words", t["words_80"], "z325b"); put("pair" + n_ + "Units", t["units_80"], "z325b")
        put("pair" + n_ + "Lo", f2(t["observed_80_ci95"][0]), "z325b"); put("pair" + n_ + "Hi", f2(t["observed_80_ci95"][1]), "z325b")
    put("pairWordsAll", z["all units pooled"]["words"], "z325b")
if os.path.exists(ROOT + "/data/z314_result.json"):
    z = J("z323_result")["sites"]
    for f_, n_ in (("hand", "Hand"), ("findspot", "Find")):
        for s_, m_ in (("KN", "Kn"), ("PY", "Py")): put("cv" + n_ + m_, f2(z[s_][f_]["share_right"]), "z323"); put("cv" + n_ + "Null" + m_, f2(z[s_][f_]["null_mean"]), "z323")
    a_ = J("z314_result"); la = a_["linear_a"]; e_ = a_["ledger_effect_z323_rates"]
    for f_, n_ in (("hand", "Hand"), ("findspot", "Find")):
        put("cvLa" + n_ + "Right", la[f_]["right"], "z314"); put("cvLa" + n_ + "Of", la[f_]["anchors_voted"], "z314"); put("cvLa" + n_ + "Share", f2(la[f_]["share_right"]), "z314"); put("cvLa" + n_ + "Null", f2(la[f_]["null_mean"]), "z314"); put("cvLa" + n_ + "P", f2(la[f_]["p"]), "z314")
    put("cvRateLo", f2(min(min(la[f_]["bin_rates_used"].values()) for f_ in la)), "z314"); put("cvRateHi", f2(max(max(la[f_]["bin_rates_used"].values()) for f_ in la)), "z314")
    put("cvEightyWith", e_["something_at_80"][1], "z314"); put("cvManyKn", f2(z["KN"]["hand"]["bins"]["3+ votes, mixed"][2]), "z323"); put("cvManyPy", f2(z["PY"]["hand"]["bins"]["3+ votes, mixed"][2]), "z323"); put("cvRowsAdded", e_["rows"][1] - e_["rows"][0], "z314")
    _q = J("z315_result")["sites"]; put("pwHandKn", pc(_q["KN"]["hand"]["power"]), "z315"); put("pwFindKn", pc(_q["KN"]["findspot"]["power"]), "z315"); put("pwHandPy", pc(_q["PY"]["hand"]["power"]), "z315"); put("pwFindPy", pc(_q["PY"]["findspot"]["power"]), "z315")
if os.path.exists(ROOT + "/data/z309_result.json"):
    z = J("z309_result"); put("repDocs", z["documents"], "z309"); put("repPool", z["sample_pool"], "z309"); put("repMedianNew", f"{z['median_newly_at_80']:g}", "z309"); put("repMaxNew", z["max_newly_at_80"], "z309")
    put("repNone", z["documents_bringing_none"], "z309"); put("repMedianBits", f2(z["median_bits"]), "z309"); put("repMeanBits", f1(z["mean_bits"]), "z309"); put("repKept", z["stability"]["kept"], "z309"); put("repOf", z["stability"]["of"], "z309")
    put("repRho", f2(z["rho_bits_vs_tokens"]), "z309"); put("repRhoP", pv(z["rho_p"]), "z309"); put("repRelabelled", z["total_relabelled"], "z309"); put("repLost", z["total_no_longer_at_80"], "z309"); _zp = [json.load(open(p)) for p in sorted(_glob.glob(ROOT + "/data/z309_parts/*.json"))]; _lo = sum(len(set(p["no_longer_at_80"]) & set(p["stability"]["words"])) for p in _zp); assert _lo == 1; _ng = []
    for _p in _zp:
        _m = {m["word"]: m for m in _p["moved"]}; _on = {w["word"] for d in _p["documents"] for w in d["words"]}
        for w in _p["newly_at_80"]:
            _g = set(_m[w]["after"]["factors"]) - set((_m[w]["before"] or {}).get("factors", []))
            _ng.append((w, "off" if w not in _on else "list" if _g & {"list", "unit list"} else "people" if "people count" in _g else "fixed" if _g & {"anchor", "logogram"} else "?"))
    assert all(k != "?" for _, k in _ng); _nc = _c.Counter(k for _, k in _ng)
    put("repNew", len(_ng), "z309_parts"); put("repNewOn", len(_ng) - _nc["off"], "z309_parts"); put("repNewList", _nc["list"], "z309_parts"); put("repNewPeople", _nc["people"], "z309_parts"); put("repNewFixed", _nc["fixed"], "z309_parts"); put("repNewOff", _nc["off"], "z309_parts"); _us = lambda L: next(float(c.split("(")[1].rstrip(")")) for c in L if c.startswith("usage"))
    assert all(_us(m["clues_lost"]) >= .7 > _us(m["clues_gained"]) >= .5 for p in _zp for m in p["moved"] if m["word"] in p["no_longer_at_80"]); put("repStep", "0.70", "z309_parts + z325")
    _mv = [(m, m["word"] in {w["word"] for d in p["documents"] for w in d["words"]}) for p in _zp for m in p["moved"]]; _of = [m for m, on in _mv if not on]
    _st = sum(1 for m in _of if m["step_only"]); _rt = sum(1 for m in _of if not m["clues_gained"] and not m["clues_lost"]); _fs = {r["word"] for r in E["rows"] if r["factor"] == "findspot"}; assert all(m["word"] in _fs for m in _of if not m["clues_gained"] and not m["clues_lost"])
    for k_, v_ in (("repMoves", len(_mv)), ("repMovesOn", len(_mv) - len(_of)), ("repMovesOff", len(_of)), ("repMovesRate", _rt), ("repMovesStep", _st), ("repMovesRest", len(_of) - _st - _rt)): put(k_, v_, "z309_parts")
    _sm = J("z326_result"); assert not _sm["replaces_table"] and _sm["log_loss_no_higher"]; put("smLoss", f"{_sm['log_loss']['smooth']:.3f}", "z326"); put("smLossTable", f"{_sm['log_loss']['table']:.3f}", "z326"); assert "within 0.05 of the share right" in J("z326_key")["rule"]; put("smLimit", "0.05", "z326_key"); put("smTopStated", f2(_sm["ranges"]["0.9-1.0"]["stated"]), "z326"); put("smTopRight", f2(_sm["ranges"]["0.9-1.0"]["right"]), "z326")
    put("repRelBelow", sum(1 for p in _zp for m in p["moved"] if m["word"] in p["relabelled"] and m["before"] and m["before"]["p"] < .8), "z309_parts"); put("repLostOn", _lo, "z309_parts"); put("repLostWords", len({w for p in _zp for w in p["no_longer_at_80"]}), "z309_parts"); put("repMedianMoved", f"{z['median_words_moved']:g}", "z309")
out = "% Written by paper/make_numbers.py from the data files. Do not edit by hand.\n" + "".join(f"\\newcommand{{\\{k}}}{{{v}}}% {SRC[k]}\n" for k, v in M.items())
p = ROOT + "/paper/numbers.tex"
if "--check" in sys.argv:
    import re
    old = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{(.*?)\}%", open(p).read())) if os.path.exists(p) else {}
    ch = {k: (old.get(k), v) for k, v in M.items() if old.get(k) != v}
    print(f"{len(M)} numbers; {len(ch)} differ from paper/numbers.tex"); [print(f"  {k}: {a} -> {b}   ({SRC[k]})") for k, (a, b) in ch.items()]
else:
    open(p, "w").write(out); print(f"{len(M)} numbers written to paper/numbers.tex")
