"""Table S1 of v3: every control of the specialisation result, generated from data/specialisation.json."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(os.path.join(H, "..", "data", "specialisation.json")))
def r(x): return f"{x:.2f}".replace("-", "$-$")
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
su = S["summaries_vs_primary"]; rows.append(("HT tablets with / without a total", f"{r(su['HT_with_KU_RO']['kappa'])} / {r(su['HT_without']['kappa'])}", f"KN summaries {r(su['KN_summaries']['kappa'])}; PY summaries {r(su['PY_summaries']['kappa'])}"))
nz = S["knossos_attribution_noise_vs_HT"]["knossos_goods_kappa_by_share_reassigned"]; rows.append(("KN with hand labels reassigned (0/25/50/75\\%)", r(S["knossos_attribution_noise_vs_HT"]["HT_goods_kappa"]) + " (HT)", " / ".join(r(nz[k]) for k in ("0", "0.25", "0.5", "0.75"))))
sl = S["HT_seal_vs_mark_family"]; rows.append(("HT nodules: seal vs mark family; seal vs scribe", f"{r(sl['kappa'])}; {r(sl['seal_vs_nodule_scribe_kappa'])}", f"{sl['nodules']} nodules, {sl['seals']} seals; one ring inscribed by {sl['ring_CMS_II_6_11']['scribes']} hands"))
mh = S["words_by_3plus_hands"]; rows.append(("Words written by 3+ hands", str(mh["HT"]["n"]), f"KN {m(mh['KN'])}; PY {m(mh['PY'])}"))
ch = S["generalist_hands"]; rows.append(("HT hands with 3+ tablets: goods diversity (median)", r(ch["HT"]["median"]), f"KN {m(ch['KN']['median'])}; PY {m(ch['PY']['median'])}; PY Room 8 {m(ch['PY Room 8']['median'])}"))
st = S["HT_kappa_stability"]; rows.append(("HT kappa, leave one hand out / 80\\% subsamples", f"{r(min(st['leave_one_hand_out'].values()))}--{r(max(st['leave_one_hand_out'].values()))} / {r(st['subsample80_5_95'][0])}--{r(st['subsample80_5_95'][1])}", "--"))
li = S["lists_mixing_goods"]; rows.append(("Lists of 3+ entries: goods classes per list", r(li["HT"]["mean_classes"]), f"Linear B matched by entries {m(li['LB_matched_by_entries']['mean_classes'])}"))
hh = S["headings_HT"]; rows.append(("HT tablets with the same heading word: heading vs goods", r(hh["kappa"]), f"Linear B matched {m(hh['LB_matched'])}"))
pp = S["persons_by_3plus_hands"]; rows.append(("Persons (names only) recorded by 3+ hands", str(pp["HT"]), f"KN {m(pp['KN'])}; PY {m(pp['PY'])}; PY without Hand 1 {m(pp['PY without Hand 1'])}"))
pg = S["page_tablets_only"]; rows.append(("HT page-like tablets only (3+ entries)", r(pg["HT"]["kappa"]), f"Linear B page-like tablets matched {m(pg['LB_matched'])}"))
iv = S["same_commodity_inventory"]; rows.append(("HT vs Linear B restricted to HT's seven commodity classes", r(iv["HT"]), f"KN {m(iv['KN'])}; PY {m(iv['PY'])}"))
pn = S["LB_plain_numeric_hands"]; rows.append(("Linear B plain numeric hands only (no classes, no composites)", "0.06 (HT)", f"KN {m(pn['KN'])}; PY {m(pn['PY'])}"))
at = S["HT_attribution"]; rows.append(("HT tablets with an attributed hand", f"{at['attributed']} of {at['tablets']}", "unattributed tablets: same goods mix"))
out = ["\\begin{tabular}{p{5.2cm}p{2.0cm}p{8.2cm}}", "\\toprule", "Test & Minoan & Mycenaean, matched (mean, 5--95\\%) \\\\", "\\midrule"]
out += [f"{a} & {b} & {c} \\\\" for a, b, c in rows] + ["\\bottomrule", "\\end{tabular}"]
open(os.path.join(H, "table_spec.tex"), "w").write("\n".join(out).replace("_", "\\_").replace("\\\\_", "\\_")); print(len(rows), "rows")
