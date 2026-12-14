"""Table S1 of v3: every control of the specialisation result, generated from data/specialisation.json."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(os.path.join(H, "..", "data", "specialisation.json")))
D = lambda f: json.load(open(os.path.join(H, "..", "data", f + ".json")))
def r(x): return f"{x:.2f}".replace("-0.00", "0.00").replace("-", "$-$")
def m(d): return f"{r(d['mean'])} ({r(d['p5'])}--{r(d['p95'])})"
rows = []
for la, name in (("HT", "Haghia Triada"), ("KH", "Khania"), ("ZA", "Zakros")):
    g = S[la]["goods_kappa_one_class_per_tablet"]
    rows.append((f"{name}: hand vs goods", r(g["minoan"]), "; ".join(f"{k} {m(g[k])}" for k in ("KN", "PY", "TH", "PY Room 8", "KN I3") if k in g)))
sc = S["single_commodity_tablets"]["HT"]; rows.append(("HT, single-commodity tablets", r(sc["minoan"]), f"KN {m(sc['KN'])}; PY {m(sc['PY'])}"))
rw = S["raw_logograms_HT"]; rows.append(("HT, each script's own commodity signs", r(rw["HT"]), f"KN {m(rw['KN'])}; PY {m(rw['PY'])}"))
ro = S["rooms_HT"]; rows.append(("HT, room vs goods", r(ro["room_commodity"]["minoan"]), f"KN {m(ro['room_commodity']['KN'])}; PY {m(ro['room_commodity']['PY'])}"))
rows.append(("HT, hand vs room", r(ro["hand_room"]["minoan"]), f"KN {m(ro['hand_room']['KN'])}"))
for room, d in S["within_room_HT"].items(): rows.append((f"HT, within {room}", r(d["kappa"]), f"KN {m(d['KN'])}" if d.get("KN") else "--"))
su = S["summaries_vs_primary"]; Z1 = D("z281_result"); rows.append(("HT tablets with / without a total (with a total, without Scribe 9)", f"{r(Z1['with_total']['kappa'])} / {r(Z1['without_total']['kappa'])} ({r(Z1['with_total_without_that_hand']['kappa'])})", f"KN summaries {r(su['KN_summaries']['kappa'])}; PY summaries {r(su['PY_summaries']['kappa'])}"))
nz = S["knossos_attribution_noise_vs_HT"]["knossos_goods_kappa_by_share_reassigned"]; rows.append(("KN with hand labels reassigned (0/25/50/75\\%)", r(S["knossos_attribution_noise_vs_HT"]["HT_goods_kappa"]) + " (HT)", " / ".join(r(nz[k]) for k in ("0", "0.25", "0.5", "0.75"))))
sl = S["HT_seal_vs_mark_family"]; rows.append(("HT nodules: seal vs mark family", r(sl["kappa"]), f"{sl['nodules']} nodules, {sl['seals']} seals; one ring inscribed by {sl['ring_CMS_II_6_11']['scribes']} hands; seal vs nodule hand {r(sl['seal_vs_nodule_scribe_kappa'])} (nodule hands write one mark each)"))
mh = S["words_by_3plus_hands"]; rows.append(("Words written by 3+ hands", str(mh["HT"]["n"]), f"KN {m(mh['KN'])}; PY {m(mh['PY'])}"))
ch = S["generalist_hands"]; rows.append(("HT hands with 3+ tablets: goods diversity (median)", r(ch["HT"]["median"]), f"KN {m(ch['KN']['median'])}; PY {m(ch['PY']['median'])}; PY Room 8 {m(ch['PY Room 8']['median'])}"))
st = S["HT_kappa_stability"]; rows.append(("HT kappa, leave one hand out / 80\\% subsamples", f"{r(min(st['leave_one_hand_out'].values()))}--{r(max(st['leave_one_hand_out'].values()))} / {r(st['subsample80_5_95'][0])}--{r(st['subsample80_5_95'][1])}", "--"))
li = S["lists_mixing_goods"]; rows.append(("Lists of 3+ entries: goods classes per list", r(li["HT"]["mean_classes"]), f"Linear B matched by entries {m(li['LB_matched_by_entries']['mean_classes'])}"))
hh = S["headings_HT"]; rows.append(("HT tablets with the same heading word: heading vs goods", r(hh["kappa"]), f"Linear B matched {m(hh['LB_matched'])}"))
pg = S["page_tablets_only"]; rows.append(("HT page-like tablets only (3+ entries)", r(pg["HT"]["kappa"]), f"Linear B page-like tablets matched {m(pg['LB_matched'])}"))
iv = S["same_commodity_inventory"]; rows.append(("HT vs Linear B restricted to HT's seven commodity classes", r(iv["HT"]), f"KN {m(iv['KN'])}; PY {m(iv['PY'])}"))
pn = S["LB_plain_numeric_hands"]; rows.append(("Linear B plain numeric hands only (no classes, no composites)", "0.06 (HT)", f"KN {m(pn['KN'])}; PY {m(pn['PY'])}"))
at = S["HT_attribution"]; rows.append(("HT tablets with an attributed hand", f"{at['attributed']} of {at['tablets']}", "unattributed tablets: same goods mix"))
SC = D("seal_control"); sm = SC["HT_seals_at_TH_goods_profile"]["mark"]
rows.append(("Seals vs what is written on their nodules (HT at the Thebes seal profile)", m(sm), f"Thebes sealings: seal vs goods {r(SC['TH_goods']['seal_all']['kappa'])}, vs words {r(SC['TH_word']['seal_all']['kappa'])}; seal = scribe on the same nodules ({r(SC['TH_goods']['both']['seal'])} / {r(SC['TH_goods']['both']['scribe'])})"))
OT = D("office_test")
for la, name in (("HT", "HT"), ("KH", "Khania")):
    o = OT[la]; rows.append((f"{name} without its largest hand", r(o["kappa_minor"]), f"PY Room 8 {m(o['PY Room 8'])}; KN I3 {m(o['KN I3'])}; KN {m(o['KN'])}; PY {m(o['PY'])} (largest hand removed in the offices)"))
DT = D("desk_test")["all words"]; rows.append(("No hands: goods agreement of tablets sharing a word", r(DT["HT"]["kappa_link"]), "; ".join(f"{k} {m(DT[k]['kappa_link'])}" for k in ("KN", "PY", "PY Room 8", "KN I3"))))
Z0 = D("z280_result"); rows.append((f"HT cut to the nine-hand profile of the Mycenae houses ({Z0['tablets']} tablets)", f"{r(Z0['HT']['mean'])} ({r(Z0['HT']['p5'])}--{r(Z0['HT']['p95'])})", f"Mycenae houses {r(Z0['MY']['mean'])} ({r(Z0['MY']['p5'])}--{r(Z0['MY']['p95'])}); no overlap in {Z0['draws']:,} paired draws"))
KS = D("seal_mark_khania"); kp = KS["HT_at_Khania_profile"]; rows.append(("Khania roundels and nodules: seal vs mark family", r(KS["seal_to_mark_family"][0]), f"{KS['objects']} objects, {KS['seals']} seals; HT nodules at Khania's seal profile {r(kp['mean'])} ({r(kp['p5'])}--{r(kp['p95'])})"))
out = ["\\begin{tabular}{p{5.2cm}p{2.0cm}p{7.9cm}}", "\\toprule", "Test & Minoan & Mycenaean, matched (mean, 5--95\\%) \\\\", "\\midrule"]
out += [f"{a} & {b} & {c} \\\\" for a, b, c in rows] + ["\\bottomrule", "\\end{tabular}"]
open(os.path.join(H, "table_spec.tex"), "w").write("\n".join(out).replace("_", "\\_").replace("\\\\_", "\\_")); print(len(rows), "rows")
