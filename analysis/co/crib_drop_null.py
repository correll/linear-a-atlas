"""Plan P24 S13 (pre-registered 07:06Z after S12): is the S12 shift (person share 0.992 -> 0.703 when the 5 bottom-ranked
cribs are dropped) special to those 5, or does dropping ANY 5 cribs do the same? 200 random 5-crib drops, each a FAST run
of co/fg_anchor_la.py (NOLEN, CANDPLACES); distribution of the share of words classed person; S13 passes if S12's
share is below the 5th percentile of the random drops. Writes data/crib_drop_null.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, subprocess, sys
anc = [w for w, c in json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"].items() if c == "person"]
N = int(_os.environ.get("NDROP", 200)); rng = random.Random(13); shares = []
for k in range(N):
    drop = rng.sample(anc, 5)
    env = dict(_os.environ, NOLEN="1", CANDPLACES="1", FAST="1", ANCHOR_DROP=",".join(drop), OUTF="_scratch/_drop")
    subprocess.run([sys.executable, ROOT + "/analysis/co/fg_anchor_la.py"], env=env, stdout=subprocess.DEVNULL, check=True)
    c = json.load(open(ROOT + "/data/_scratch/_drop.json"))["classes"]; shares.append(sum(c.get("person", 0) for _ in [0]) / sum(c.values()))
s12 = json.load(open(ROOT + "/data/fg_anchor_la_s12.json"))["classes"]; v = s12.get("person", 0) / sum(s12.values())
srt = sorted(shares); out = dict(draws=N, s12_person_share=round(v, 3), random_drop_quantiles={q: round(srt[int(q * (N - 1))], 3) for q in (0.05, 0.25, 0.5, 0.75, 0.95)},
                                 share_of_draws_at_or_below_s12=round(sum(x <= v for x in shares) / N, 3))
out["passes"] = out["share_of_draws_at_or_below_s12"] < 0.05; print(out)
json.dump(out, open(ROOT + "/data/crib_drop_null.json", "w"), indent=1)
