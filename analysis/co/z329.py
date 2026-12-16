"""Z329 (key data/z329_key.json): the people count combined with list vote, unit list or entry slot, stated against
observed on Linear B. Reads the repository (ATLAS_ROOT), writes only data/z329_result.json."""
import os, sys, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co"); J = lambda n: json.load(open(f"{ROOT}/data/{n}.json"))
def load(p, cut):
    s = open(ROOT + p).read(); g = {"__name__": "x", "ROOT": ROOT, "__file__": ROOT + p}; exec(s[:s.index(cut)], g); return g
g = load("/analysis/co/second_evidence.py", 'if __name__ == "__main__":'); LR, two_rounds = g["LR"], g["two_rounds"]; pc = load("/analysis/co/people_counts.py", 'if __name__ == "__main__":')
from lb_gold import GOLD
import unit_lists as U
NAME = ("person", "title", "place"); cls = lambda k: "name" if k in NAME else k if k in ("transaction", "religious") else "other"; C4 = ["name", "transaction", "religious", "other"]
K = {w: LR.k5(k) for w, k in GOLD.items()}; keep = lambda i: i[:2] in ("KN", "PY"); D = LR.lists("damos", keep); present = sorted({w for E in D for w in E if w in K}); longest = collections.defaultdict(int)
for E in D:
    for w in E: longest[w] = max(longest[w], len(E))
H = {k: v["accuracy"] for k, v in J("list_calibration_certain")["Linear B, 42 known neighbours (30 draws)"].items()}; il, _ = U.scan("damos", keep)
grp = {w: v for w, v in pc["direct"]("damos", keep).items() if w in GOLD and max(x for x, _ in v) >= 2}
_p = J("people_counts_handkey")["Linear B, word + man/woman sign + number"]["counted 2 or more"]; assert len(grp) == _p["key_words"]; PCR = round(sum(_p["kinds"].get(k, 0) for k in NAME) / _p["key_words"], 3)
SE, XO, XE, XD, ES = J("second_evidence_handkey_certain")["coarse_rates"], J("x2c_list_outside_certain"), J("x2e_fine_outside_certain"), J("x2d_entry_outside")["no list vote, no unit list"]["name_class_share"], J("entry_slot")["rates"]
def post(rows):
    p = np.full(4, .25)
    for c, h in rows: h = min(max(h, .01), .99); p = p * [h if k == c else (1 - h) / 3 for k in C4]
    return dict(zip(C4, p / p.sum()))
units = collections.defaultdict(list)
for s in range(200):
    anc = {w: K[w] for w in random.Random(s).sample(present, 55)}; r1, _ = two_rounds(D, anc, H)
    for w in sorted(grp):
        if w in anc: continue
        rows = [("name", PCR)]; v = r1.get(w); ul = w in il; arm = None
        if v:
            top, st, h = v; c = cls(top)
            h = (SE["list"].get(st, h) if ul else min(SE["list"].get(st, h), XO.get("outside | " + st, {}).get("name_class_share", 1))) if c == "name" else (h if ul else min(h, XE.get("outside | round 1 " + st, {}).get("share", h)))
            rows.append((c, h)); arm = "with list vote"
        if ul: rows.append(("name", SE["unit_list"] if v else min(SE["unit_list"], XE["unit list, no list vote | person, title or place"]["share"]))); arm = "with unit list"
        if not v and not ul and longest[w] >= 5: rows.append(("name", min(ES["6+"], XD) if longest[w] >= 6 else ES["5"])); arm = "with entry slot"
        if arm: p = post(rows); b = max(p, key=p.get); r = (w, float(p[b]), b == cls(GOLD[w]), b); units[arm].append(r); units["all pooled"].append(r)
tgt = sorted(set(present) | set(grp)); lab = [cls(GOLD[w]) for w in tgt]; prng = np.random.default_rng(329); out = {}
for arm, P in sorted(units.items()):
    hi = [x for x in P if x[1] >= .8]; hw = sorted({x[0] for x in hi}); r = dict(cases=len(P), words=len({x[0] for x in P}), stated=round(float(np.mean([x[1] for x in P])), 3), right=round(float(np.mean([x[2] for x in P])), 3), words_80=len(hw))
    if hi:
        o = float(np.mean([x[2] for x in hi])); by = {w: [x for x in hi if x[0] == w] for w in hw}; null = []
        for _ in range(10000): m = dict(zip(tgt, prng.permutation(lab))); null.append(sum(x[3] == m[w] for w in hw for x in by[w]) / len(hi))
        bs = [(lambda q: sum(x[2] for i in q for x in by[hw[i]]) / sum(len(by[hw[i]]) for i in q))(prng.integers(0, len(hw), len(hw))) for _ in range(2000)]
        r.update(cases_80=len(hi), stated_80=round(float(np.mean([x[1] for x in hi])), 3), right_80=round(o, 3), right_80_ci95=[round(float(np.quantile(bs, q)), 3) for q in (.025, .975)], words_right_80=sum(np.mean([x[2] for x in by[w]]) > .5 for w in hw).item(), shuffled=round(float(np.mean(null)), 3), p=(sum(v >= o for v in null) + 1) / 10001, classes_80={w: GOLD[w] for w in hw})
    r["verdict"] = "UNDERPOWERED" if r["words_80"] < 10 else "CALIBRATED" if r["right_80"] >= .75 and r["p"] < .05 else "FAILS"; out[arm] = r
led = J("evidence"); R = collections.defaultdict(set); [R[r["word"]].add(r["factor"]) for r in led["rows"] if r["hit_rate"] is not None]; la = sorted(w for w, x in led["ledger"].items() if x["label_p"] >= .8 and "people count" in R[w] and R[w] & {"list", "unit list", "entry slot"} and not R[w] & {"anchor", "name match"})
json.dump(dict(test="Z329", people_count_rate=PCR, arms=out, linear_a_words_at_80=la), open(ROOT + "/data/z329_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False)); print(len(la), la)
# The rates read here are those measured with certain known words (data/*_certain.json), because this test draws certain known words (Z352).
