"""Plan P24 S21 (pre-registered 07:19Z): one crib at a time. 27 models, each dropping ONE crib person (NOLEN, CANDPLACES,
STRATLEN, POOLNP, TOPNP 229), plus the model dropping none; for each, the S16 cross-site difference and the S18b
share-of-10+ difference; gain = value minus the no-drop model's. Spearman rho between a crib's S10 held-out score
(data/pu_persons.json loo_by_crib) and its two gains; permutation p (10,000 shuffles of the scores), one-sided for
rho < 0. Passes if both rho < 0 and at least one p < 0.05. Writes data/s21_dose.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, subprocess, sys
from scipy.stats import spearmanr
LOO = json.load(open(ROOT + "/data/pu_persons.json"))["S5"]["loo_by_crib"]
F = ROOT + "/data/s21_dose.json"; lo, hi = int(_os.environ.get("FROM", 0)), int(_os.environ.get("TO", 28))
prev = json.load(open(F))["rows"] if lo and _os.path.exists(F) else []
keys = [""] + list(LOO); rows = []
for k in range(lo, hi):
    w = keys[k]
    env = dict(_os.environ, NOLEN="1", CANDPLACES="1", STRATLEN="1", POOLNP="1", TOPNP="229", FAST="", OUTF="_scratch/_s21")
    if w: env["ANCHOR_DROP"] = w
    else: env.pop("ANCHOR_DROP", None)
    subprocess.run([sys.executable, ROOT + "/analysis/co/fg_anchor_la.py"], env=env, stdout=subprocess.DEVNULL, check=True)
    m = json.load(open(ROOT + "/data/_scratch/_s21.json"))
    subprocess.run([sys.executable, ROOT + "/analysis/co/s12_numbers_la.py"], env=dict(_os.environ, MODEL="_scratch/_s21", OUTF="_scratch/_s21n"), stdout=subprocess.DEVNULL, check=True)
    n = json.load(open(ROOT + "/data/_scratch/_s21n.json"))
    r = dict(drop=w or None, s16_diff=m["crosssite_check"]["stratified_test"]["difference"], s18b_diff=n["difference"]); rows.append(r); print(r, flush=True)
R = prev + rows; out = dict(rows=R)
if len(R) == 28:
    base = R[0]; D = R[1:]; sc = [LOO[r["drop"]] for r in D]
    for key in ("s16_diff", "s18b_diff"):
        g = [r[key] - base[key] for r in D]; rho = spearmanr(sc, g).correlation; rng = random.Random(21); le = 0
        for _ in range(10000):
            s2 = sc[:]; rng.shuffle(s2); le += spearmanr(s2, g).correlation <= rho
        out[key] = dict(rho=round(float(rho), 3), p_one_sided=round((le + 1) / 10001, 4), gains={r["drop"]: round(x, 3) for r, x in zip(D, g)})
        print(key, out[key]["rho"], out[key]["p_one_sided"])
    out["passes"] = bool(out["s16_diff"]["rho"] < 0 and out["s18b_diff"]["rho"] < 0 and min(out["s16_diff"]["p_one_sided"], out["s18b_diff"]["p_one_sided"]) < 0.05)
json.dump(out, open(F, "w"), indent=1)
