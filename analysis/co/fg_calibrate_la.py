"""Plan P15 G13: calibrated class probabilities for the Linear A word-class layer. The isotonic map (stated probability
-> hit rate, per predicted class) comes from the Linear B gate with Linear A-shaped anchors (co/fg_anchor_em_lb.py,
data/fg_anchor_lb_lashape.json, anchors-only model, 5 draws x 2 archives); it is applied unchanged to the Linear A
model (data/fg_anchor_la.json). Reports Linear A words whose calibrated probability is >= 0.8, by class and by number
of documents (G9). Writes data/fg_calibrated_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, bisect, collections
CAL = json.load(open(ROOT + "/data/fg_anchor_lb_lashape.json"))["calibration_isotonic"]
def cal(c, p):
    b = CAL.get(c) or []
    xs = [x[0] for x in b]; i = bisect.bisect_right(xs, p) - 1
    return b[i][1] if i >= 0 else 0.0
W = json.load(open(ROOT + "/data/fg_anchor_la.json"))["words"]
rows = {w: dict(r, p_cal=cal(r["cls"], r["p"])) for w, r in W.items()}
hi = {w: r for w, r in rows.items() if r["p_cal"] >= 0.8}
bucket = lambda n: "1" if n == 1 else "2" if n == 2 else "3+"
out = dict(n_words=len(rows), calibrated_ge_0_8=len(hi), by_class=dict(collections.Counter(r["cls"] for r in hi.values()).most_common()),
           by_documents=dict(collections.Counter(bucket(r["documents"]) for r in hi.values())), all_by_documents=dict(collections.Counter(bucket(r["documents"]) for r in rows.values())),
           share_ge_0_8_by_documents={k: round(sum(1 for r in hi.values() if bucket(r["documents"]) == k) / v, 3) for k, v in collections.Counter(bucket(r["documents"]) for r in rows.values()).items()},
           non_names_ge_0_8=sorted([w for w, r in hi.items() if r["cls"] != "person"], key=lambda w: -rows[w]["documents"]), words=rows)
print(json.dumps({k: v for k, v in out.items() if k != "words"}, indent=1)[:1500])
json.dump(out, open(ROOT + "/data/fg_calibrated_la.json", "w"), indent=1, ensure_ascii=False)
