"""Value of information for the scribe-seal result (P5): how large must a new Linear A deposit of sealed and
inscribed nodules be to tell Haghia Triada's practice (a seal's nodules written by several hands; kappa 0.24) from
the Thebes practice (the sealer writes; kappa 1.0)? For deposits of m seals with r nodules each, DRAWS deposits are
drawn from Haghia Triada's nodules (seals with at least r attributed nodules, r nodules per seal) and kappa(seal ->
hand) is computed as in scribe_seal.py. A deposit 'looks like Thebes' when kappa >= 0.9. Reported: the share of
Haghia Triada-like deposits that would look like Thebes (false alarms); the smallest deposit with under 5% decides.
Writes 'scribe_seal_deposit' into data/power.json."""
import os, collections, json
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
src = open(ROOT + "/analysis/net/seal_control.py").read(); exec(src[:src.index("res = dict(")])
DRAWS = int(os.environ.get("DRAWS", 2000))
Z = [x for x in HT if x["scribe"]]; by = collections.defaultdict(list)
for x in Z: by[x["seal"]].append(x)
rows = []
for r in (2, 3, 4):
    elig = sorted(s for s, v in by.items() if len(v) >= r)
    for m in range(2, min(len(elig), 12) + 1):
        vals = []
        for _ in range(DRAWS):
            S = [x for s in rng.sample(elig, m) for x in rng.sample(by[s], r)]
            v = kap([x["seal"] for x in S], [x["scribe"] for x in S])
            if v == v: vals.append(v)
        vals = np.array(vals); fa = float(np.mean(vals >= 0.9))
        rows.append(dict(seals=m, nodules_per_seal=r, nodules=m * r, eligible_HT_seals=len(elig), kappa_mean=round(float(vals.mean()), 3), looks_like_thebes=round(fa, 4)))
        print(rows[-1])
ok = [x for x in rows if x["looks_like_thebes"] < 0.05]
best = min(ok, key=lambda x: x["nodules"]) if ok else None
P = json.load(open(ROOT + "/data/power.json"))
P["scribe_seal_deposit"] = dict(note="Nodules with a legible seal and an attributed hand needed in one new Linear A deposit to tell Haghia Triada's practice (several hands per seal) from Thebes's (the sealer writes), with under 5% false alarms (kappa >= 0.9 by chance). Thebes Wu has 29 such nodules.",
                                rows=rows, smallest_deciding_deposit=best)
json.dump(P, open(ROOT + "/data/power.json", "w"), indent=1, ensure_ascii=False)
print("smallest", best)
