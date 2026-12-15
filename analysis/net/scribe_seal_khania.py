"""Second Linear A deposit for the scribe-seal test (P5; scribe_seal.py did Haghia Triada and Thebes). Khania
roundels and nodules: the seal from SigLA's document pages (data/khania_seals.json, CMS numbers), the hand from our
corpus (GORILA scribe numbers, as in data/objects.json). Kappa(seal -> hand) with NPERM label shuffles, the same
statistic as for Haghia Triada (0.24) and Thebes (1.0); Haghia Triada is also cut to Khania's seal profile (DRAWS).
Writes 'Khania' into data/scribe_seal.json.
The Thebes value (1.0) holds only for the 29 nodules that its editors could group; it is no evidence of a contrast (Z345, data/z345_result.json)."""
import os, collections, json, re
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
src = open(ROOT + "/analysis/net/seal_control.py").read(); exec(src[:src.index("res = dict(")])
DRAWS = int(os.environ.get("DRAWS", 2000))
S = json.load(open(ROOT + "/data/khania_seals.json"))["objects"]
def hand(s): return re.sub(r"^H Wc", "KH Wc", s).replace("KH Wa Scribe", "KH Scribe").replace("KH Wc Scribe", "KH Scribe")
KH = [dict(id=o["id"], seal=S[o["id"]]["seal"], scribe=hand(o["scribe"]), object=o["object"]) for o in O
      if o.get("site") == "Khania" and o.get("scribe") and o["id"] in S and S[o["id"]].get("seal")]   # objects whose seal is not recorded are left out
seals = collections.defaultdict(set); hands = collections.defaultdict(set); cnt = collections.Counter(x["seal"] for x in KH)
for x in KH: seals[x["seal"]].add(x["scribe"]); hands[x["scribe"]].add(x["seal"])
k = float(kap([x["seal"] for x in KH], [x["scribe"] for x in KH]))
p = perm_p([x["seal"] for x in KH], [{x["scribe"]} for x in KH], k)
multi = [s for s in seals if cnt[s] >= 2]
res = dict(objects=len(KH), roundels=sum(x["object"] == "Roundel" for x in KH), seals=len(seals), hands=len(hands), kappa=round(k, 3), p=round(p, 4),
           seals_2plus_one_hand=f"{sum(len(seals[s]) == 1 for s in multi)} of {len(multi)}", hands_one_seal=f"{sum(len(v) == 1 for v in hands.values())} of {len(hands)}",
           seals_with_several_hands={s: sorted(v) for s, v in seals.items() if len(v) > 1}, hands_with_several_seals={h: sorted(v) for h, v in hands.items() if len(v) > 1})
# robustness: roundels only (GORILA numbers Khania hands separately for nodules, Wa 50-52, and roundels, Wc 53-60,
# so one person could be counted twice across the two groups)
KR = [x for x in KH if x["object"] == "Roundel"]; kr = float(kap([x["seal"] for x in KR], [x["scribe"] for x in KR]))
res["roundels_only"] = dict(objects=len(KR), seals=len({x["seal"] for x in KR}), hands=len({x["scribe"] for x in KR}), kappa=round(kr, 3),
                            p=round(perm_p([x["seal"] for x in KR], [{x["scribe"]} for x in KR], kr), 4))
# Haghia Triada cut to Khania's seal profile
ZH = [x for x in HT if x["scribe"]]; by = collections.defaultdict(list)
for x in ZH: by[x["seal"]].append(x)
P = sorted(cnt.values(), reverse=True); vals = []
for _ in range(DRAWS):
    used, T = set(), []
    for n in P:
        c = sorted(s for s, v in by.items() if len(v) >= n and s not in used)
        if not c: T = None; break
        s = rng.choice(c); used.add(s); T += rng.sample(by[s], n)
    if T:
        v = kap([x["seal"] for x in T], [x["scribe"] for x in T])
        if v == v: vals.append(v)
vals = np.array(vals)
res["HT at Khania profile"] = dict(draws=len(vals), seal_profile=P, kappa_mean=round(float(vals.mean()), 3), p5=round(float(np.percentile(vals, 5)), 3), p95=round(float(np.percentile(vals, 95)), 3),
                                   share_at_or_above_khania=round(float(np.mean(vals >= k)), 4))
print(json.dumps(res, indent=0, ensure_ascii=False))
R = json.load(open(ROOT + "/data/scribe_seal.json")); R["Khania"] = res
json.dump(R, open(ROOT + "/data/scribe_seal.json", "w"), indent=1, ensure_ascii=False)
