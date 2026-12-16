"""X2a: calibration of the evidence store's list-vote + unit-list combination on Linear B. Key: data/x2_key.json."""
import os, sys, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
src = open(ROOT + "/analysis/list_calibration.py").read(); g = {"__name__": "x", "ROOT": ROOT, "__file__": ROOT + "/analysis/list_calibration.py"}
exec(src[:src.index("out = {")], g)
propagate, strength, GM, GT = g["propagate"], g["strength"], g["GM"], g["GT"]   # GT: targets with transaction words (Z320)
import unit_lists as U
cal = json.load(open(ROOT + "/data/list_calibration_certain.json"))["Linear B, 42 known neighbours (30 draws)"]
H2 = 0.634
keep = lambda i: i[:2] in ("KN", "PY")
il, _ = U.scan("damos", keep)
post = lambda h1, h2: h1 * h2 / (h1 * h2 + (1 - h1) * (1 - h2) / 4)
pairs = collections.defaultdict(list)   # arm -> (word, stated)
for s in range(30):
    known = dict(random.Random(s).sample(sorted(GM.items()), 42)); near = propagate("damos", keep, known)
    for w in GT:
        if w in known: continue
        v = near.get(w); top, st = strength(v) if v else (None, None); ul = w in il
        if top == "person" and ul: pairs["list+unit"].append((w, post(cal[st]["accuracy"], H2)))
        elif top == "person": pairs["list only"].append((w, cal[st]["accuracy"]))
        elif top is None and ul: pairs["unit only"].append((w, H2))
def obs(P, lab): return float(np.mean([lab[w] == "person" for w, _ in P])) if P else None
out = {}
words = sorted(GT); rng = np.random.default_rng(2)
for arm, P in pairs.items():
    hi = [(w, p) for w, p in P if p >= 0.8]
    r = dict(pairs=len(P), words=len({w for w, _ in P}), stated_mean=round(float(np.mean([p for _, p in P])), 3), observed=round(obs(P, GT), 3))
    if hi:
        r.update(pairs_80=len(hi), words_80=len({w for w, _ in hi}), stated_mean_80=round(float(np.mean([p for _, p in hi])), 3), observed_80=round(obs(hi, GT), 3))
        uw = sorted({w for w, _ in hi}); per = {w: [GT[w] == "person" for x, _ in hi if x == w] for w in uw}
        bs = [np.mean(sum((per[uw[i]] for i in rng.integers(0, len(uw), len(uw))), [])) for _ in range(2000)]
        r["observed_80_ci95"] = [round(float(np.quantile(bs, .025)), 3), round(float(np.quantile(bs, .975)), 3)]
        lab = [GT[w] for w in words]; null = []
        for _ in range(10000):
            perm = dict(zip(words, rng.permutation(lab))); null.append(obs(hi, perm))
        r["perm_mean"] = round(float(np.mean(null)), 3); r["p"] = (sum(x >= r["observed_80"] for x in null) + 1) / 10001
        r["kinds_80"] = dict(collections.Counter(GT[w] for w in uw))
    out[arm] = r; print(arm, r, flush=True)
c = out.get("list+unit", {})
ok = c.get("observed_80") is not None and c["observed_80"] >= 0.75 and c["p"] < 0.05
out["verdict"] = "CALIBRATED" if ok else "FAILS"; print(out["verdict"])
out["person_or_title_share_post_hoc"] = {a: round(float(np.mean([GT[w] in ("person", "title") for w, _ in P])), 3) for a, P in pairs.items()}
json.dump(out, open(ROOT + "/data/x2_combination.json", "w"), indent=1)
# The rates read here are those measured with certain known words (data/*_certain.json), because this test draws certain known words (Z352).
