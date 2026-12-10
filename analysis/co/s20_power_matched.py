"""Plan P24 S20 (pre-registered 07:19Z): power-matched version of S19. For the S10-pruned model and for 20 models pruned of
5 random cribs (same draws as co/s19_random_prune.py), the 229 words with the lowest posterior for 'person' are called
non-person (TOPNP), then S16 (cross-site, length x document-count strata) and S18b (numbers of 10+) are rerun.
Writes data/s20_power_matched.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, subprocess, sys
anc = [w for w, c in json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"].items() if c == "person"]
rng = random.Random(13); draws = [rng.sample(anc, 5) for _ in range(20)]
S10 = ["MA-TE-RE", "A-PA-RA-NE", "TA-NA-TE", "I-JA-TE", "KU-PA-RI"]
lo, hi = int(_os.environ.get("FROM", 0)), int(_os.environ.get("TO", 21))
F = ROOT + "/data/s20_power_matched.json"; prev = json.load(open(F))["rows"] if lo and _os.path.exists(F) else []
rows = []
for k in range(lo, hi):
    drop = S10 if k == 0 else draws[k - 1]
    env = dict(_os.environ, NOLEN="1", CANDPLACES="1", STRATLEN="1", POOLNP="1", TOPNP="229", ANCHOR_DROP=",".join(drop), OUTF="_scratch/_s20")
    subprocess.run([sys.executable, ROOT + "/analysis/co/fg_anchor_la.py"], env=env, stdout=subprocess.DEVNULL, check=True)
    m = json.load(open(ROOT + "/data/_scratch/_s20.json"))
    subprocess.run([sys.executable, ROOT + "/analysis/co/s12_numbers_la.py"], env=dict(_os.environ, MODEL="_scratch/_s20", OUTF="_scratch/_s20n"), stdout=subprocess.DEVNULL, check=True)
    n = json.load(open(ROOT + "/data/_scratch/_s20n.json"))
    r = dict(model="S10-pruned" if k == 0 else "random %d" % k, drop=drop, s16_p=m["crosssite_check"]["stratified_test"]["p"], s16_diff=m["crosssite_check"]["stratified_test"]["difference"], s18b_p=n["p"], s18b_diff=n["difference"])
    rows.append(r); print(r, flush=True)
R = prev + rows; rnd = [r for r in R if r["model"] != "S10-pruned"]
out = dict(rows=R, random_models=len(rnd), random_pass_both=sum(r["s16_p"] < 0.05 and r["s18b_p"] < 0.05 for r in rnd),
           random_pass_s16=sum(r["s16_p"] < 0.05 for r in rnd), random_pass_s18b=sum(r["s18b_p"] < 0.05 for r in rnd))
print({k: v for k, v in out.items() if k != "rows"}); json.dump(out, open(F, "w"), indent=1)
