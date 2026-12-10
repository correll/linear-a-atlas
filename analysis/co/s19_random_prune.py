"""Plan P24 S19 (pre-registered 07:13Z): S16 (cross-site check, non-persons pooled, length x document-count strata) and
S18b (numbers of 10+) on 20 models each pruned of 5 RANDOM cribs (the first 20 draws of co/crib_drop_null.py's seed),
NOLEN + CANDPLACES as S12. Reported per draw: non-person words, S16 p, S18b p; and how many draws pass both, against the
S10-pruned model (S16 p 0.045, S18b p 0.035). Writes data/s19_random_prune.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, subprocess, sys
anc = [w for w, c in json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"].items() if c == "person"]
rng = random.Random(13); rows = []
lo, hi = int(_os.environ.get("FROM", 0)), int(_os.environ.get("TO", 20))
draws = [rng.sample(anc, 5) for _ in range(20)]
prev = json.load(open(ROOT + "/data/s19_random_prune.json"))["draws"] if lo and _os.path.exists(ROOT + "/data/s19_random_prune.json") else []
for k in range(lo, hi):
    env = dict(_os.environ, NOLEN="1", CANDPLACES="1", STRATLEN="1", POOLNP="1", ANCHOR_DROP=",".join(draws[k]), OUTF="_scratch/_s19")
    subprocess.run([sys.executable, ROOT + "/analysis/co/fg_anchor_la.py"], env=env, stdout=subprocess.DEVNULL, check=True)
    m = json.load(open(ROOT + "/data/_scratch/_s19.json")); c = m["classes"]
    subprocess.run([sys.executable, ROOT + "/analysis/co/s12_numbers_la.py"], env=dict(_os.environ, MODEL="_scratch/_s19", OUTF="_scratch/_s19n"), stdout=subprocess.DEVNULL, check=True)
    n = json.load(open(ROOT + "/data/_scratch/_s19n.json"))
    r = dict(drop=draws[k], person_share=round(c.get("person", 0) / sum(c.values()), 3), non_person_words=sum(v for k2, v in c.items() if k2 != "person"),
             s16_p=m["crosssite_check"]["stratified_test"]["p"], s18b_p=n["p"]); rows.append(r); print(k, r, flush=True)
allrows = prev + rows
out = dict(draws=allrows, n=len(allrows), pass_both=sum(r["s16_p"] < 0.05 and r["s18b_p"] < 0.05 for r in allrows),
           pass_s16=sum(r["s16_p"] < 0.05 for r in allrows), pass_s18b=sum(r["s18b_p"] < 0.05 for r in allrows), s10_pruned=dict(s16_p=0.045, s18b_p=0.035))
print({k: v for k, v in out.items() if k != "draws"}); json.dump(out, open(ROOT + "/data/s19_random_prune.json", "w"), indent=1)
