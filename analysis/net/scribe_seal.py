"""Pope (1960) argued that at Haghia Triada the scribes themselves did the sealing (a seal belonged to a scribe). If so,
a seal should predict who wrote on its nodules. Chance-corrected agreement kappa(seal -> scribe) on nodules carrying
both a seal and an attributed hand, with NPERM label shuffles, at Haghia Triada and in the one Mycenaean deposit with
the same information (Thebes, Odos Oidipodos, TH Wu); HT is also cut to Thebes's seal profile (DRAWS draws) so both
are compared at one size. Also reported: seals written on by one hand only, and hands writing for one seal only.
Data loading and kappa as in analysis/net/seal_control.py. Writes data/scribe_seal.json.
The Thebes value (1.0) holds only for the 29 nodules that its editors could group; it is no evidence of a contrast (Z345, data/z345_result.json)."""
import os, collections
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
src = open(ROOT + "/analysis/net/seal_control.py").read(); exec(src[:src.index("res = dict(")])
import json
def summary(X):
    Z = [x for x in X if x["scribe"]]
    seals = collections.defaultdict(set); hands = collections.defaultdict(set); cnt = collections.Counter(x["seal"] for x in Z)
    for x in Z: seals[x["seal"]].add(x["scribe"]); hands[x["scribe"]].add(x["seal"])
    multi = [s for s in seals if cnt[s] >= 2]
    k = kap([x["seal"] for x in Z], [x["scribe"] for x in Z])
    return Z, dict(nodules=len(Z), seals=len(seals), hands=len(hands), kappa=round(float(k), 3),
                   p=round(perm_p([x["seal"] for x in Z], [{x["scribe"]} for x in Z], k), 4),
                   seals_2plus_one_hand=f"{sum(len(seals[s]) == 1 for s in multi)} of {len(multi)}",
                   hands_one_seal=f"{sum(len(v) == 1 for v in hands.values())} of {len(hands)}")
ZH, res_ht = summary(HT); ZT, res_th = summary(TH)
res = {"Haghia Triada": res_ht, "Thebes Wu": res_th}
# HT cut to Thebes's seal profile
P = sorted(collections.Counter(x["seal"] for x in ZT).values(), reverse=True)
by = collections.defaultdict(list)
for x in ZH: by[x["seal"]].append(x)
vals = []
for _ in range(DRAWS):
    used, S = set(), []
    for k in P:
        c = sorted(s for s, v in by.items() if len(v) >= k and s not in used)
        if not c: S = None; break
        s = rng.choice(c); used.add(s); S += rng.sample(by[s], k)
    if S:
        v = kap([x["seal"] for x in S], [x["scribe"] for x in S])
        if v == v: vals.append(v)
vals = np.array(vals)
res["HT at Thebes profile"] = dict(draws=len(vals), seal_profile=P, kappa_mean=round(float(vals.mean()), 3), p5=round(float(np.percentile(vals, 5)), 3),
                                   p95=round(float(np.percentile(vals, 95)), 3), share_at_or_below_thebes=round(float(np.mean(vals <= res_th["kappa"])), 4)) if len(vals) else None
print(json.dumps(res, indent=0))
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/scribe_seal.json", "w"), indent=1)
