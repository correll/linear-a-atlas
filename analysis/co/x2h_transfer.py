"""X2h: clue rates for the class 'name' measured at one Linear B site, applied at the other. Key: data/x2h_key.json."""
import os, sys, json, random, collections
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
src = open(ROOT + "/analysis/co/second_evidence.py").read(); g = {"__name__": "x", "ROOT": ROOT, "__file__": ROOT + "/analysis/co/second_evidence.py"}
exec(src[:src.index('if __name__ == "__main__":')], g)
LR, two_rounds, NAME = g["LR"], g["two_rounds"], g["NAME"]
from lb_gold import GOLD
import unit_lists as U
K = {w: LR.k5(k) for w, k in GOLD.items()}
H = {k: v["accuracy"] for k, v in json.load(open(ROOT + "/data/list_calibration_certain.json"))["Linear B, 42 known neighbours (30 draws)"].items()}
def clues(site):
    keep = lambda i: i[:2] == site
    D = LR.lists("damos", keep); present = sorted({w for E in D for w in E if w in K}); il, _ = U.scan("damos", keep)
    longest = collections.defaultdict(int)
    for E in D:
        for w in E: longest[w] = max(longest[w], len(E))
    out = []   # per draw: list of (word, [clue keys], is_name)
    for s in range(200):
        anc = {w: K[w] for w in random.Random(s).sample(present, min(55, len(present) // 2))}; r1, _ = two_rounds(D, anc, H); rows = []
        for w in present:
            if w in anc or K[w] == "transaction": continue
            c = []; v = r1.get(w); ul = w in il
            if v and v[0] in NAME: c.append(("list " + ("in UL" if ul else "out UL") + " | " + v[1]))
            if ul: c.append("unit list | " + ("with vote" if v else "no vote"))
            if not v and not ul and longest[w] >= 6: c.append("entry slot 6+")
            if c: rows.append((w, c, K[w] in NAME))
        out.append(rows)
    return out
def rates(C):
    t = collections.defaultdict(lambda: [0, 0])
    for rows in C:
        for w, c, y in rows:
            for k in c: t[k][0] += y; t[k][1] += 1
    return {k: a / n for k, (a, n) in t.items() if n >= 20}
def calib(C, R):
    hi = [0, 0]; allp = []
    for rows in C:
        for w, c, y in rows:
            hs = [min(max(R[k], .01), .99) for k in c if k in R]
            if not hs: continue
            a = 1.0; b = 1.0
            for h in hs: a *= h; b *= (1 - h) / 3
            p = a / (a + 3 * b); allp.append((p, y))
            if p >= .8: hi[0] += y; hi[1] += 1
    return dict(pairs_80=hi[1], observed_80=round(hi[0] / hi[1], 3) if hi[1] else None, mean_stated_80=round(sum(p for p, y in allp if p >= .8) / max(hi[1], 1), 3), pairs=len(allp))
if __name__ == "__main__":
    C = {s: clues(s) for s in ("KN", "PY")}; R = {s: rates(C[s]) for s in C}; out = dict(rates={s: {k: round(v, 3) for k, v in R[s].items()} for s in R})
    for tr, te in (("KN", "PY"), ("PY", "KN"), ("KN", "KN"), ("PY", "PY")):
        out[f"{tr} -> {te}"] = calib(C[te], R[tr]); print(tr, "->", te, out[f"{tr} -> {te}"], flush=True)
    ok = all((out[k]["observed_80"] or 0) >= .75 for k in ("KN -> PY", "PY -> KN"))
    out["verdict"] = "TRANSFERS" if ok else "FAILS"; print(out["verdict"]); print(json.dumps(out["rates"], indent=0))
    json.dump(out, open(ROOT + "/data/x2h_transfer.json", "w"), indent=1)
# The rates read here are those measured with certain known words (data/*_certain.json), because this test draws certain known words (Z352).
