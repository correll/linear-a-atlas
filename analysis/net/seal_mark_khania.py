"""Khania check of the Haghia Triada result that a seal predicts what is written on its nodule (seal_control.py:
HT seal -> mark family kappa 0.57 on 831 nodules; Thebes seal -> commodity 0.20). Khania roundels and nodules:
seal (CMS number) and mark (first sign SigLA records; family without the sub-variant letter) from
data/khania_seals.json; hands from our corpus. Kappa(seal -> mark family) on all objects with both, with NPERM
shuffles; on objects with a hand too, seal -> mark against hand -> mark. Haghia Triada seals cut to Khania's
seal profile (DRAWS). Writes data/seal_mark_khania.json."""
import os, collections, json, re
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
src = open(ROOT + "/analysis/net/seal_control.py").read(); exec(src[:src.index("res = dict(")])
DRAWS = int(os.environ.get("DRAWS", 2000))
S = json.load(open(ROOT + "/data/khania_seals.json"))["objects"]
H = {o["id"]: re.sub(r"KH W[ac] Scribe", "KH Scribe", re.sub(r"^H Wc", "KH Wc", o["scribe"])) for o in O if o.get("site") == "Khania" and o.get("scribe")}
X = [dict(id=k, seal=v["seal"], fam=v["mark_family"], mark=v["mark"], hand=H.get(k)) for k, v in S.items() if v.get("seal") and v.get("mark_family")]
def test(xs, a, t):
    k = float(kap([x[a] for x in xs], [x[t] for x in xs])); return round(k, 3), round(perm_p([x[a] for x in xs], [{x[t]} for x in xs], k), 4)
res = dict(objects=len(X), seals=len({x["seal"] for x in X}), marks=len({x["fam"] for x in X}))
res["seal_to_mark_family"] = test(X, "seal", "fam"); res["seal_to_exact_mark"] = test(X, "seal", "mark")
B = [x for x in X if x["hand"]]
res["with_hand"] = dict(objects=len(B), seal_to_mark=test(B, "seal", "fam"), hand_to_mark=test(B, "hand", "fam"))
by_seal = collections.defaultdict(collections.Counter)
for x in X: by_seal[x["seal"]][x["fam"]] += 1
res["marks_per_seal"] = {s: dict(c) for s, c in sorted(by_seal.items(), key=lambda kv: -sum(kv[1].values()))}
# Haghia Triada seals at Khania's seal profile (mark family, all nodules with a family)
HTF = [x for x in HT if x["fam"]]; by = collections.defaultdict(list)
for x in HTF: by[x["seal"]].append(x)
P = sorted(collections.Counter(x["seal"] for x in X).values(), reverse=True); vals = []
for _ in range(DRAWS):
    used, T = set(), []
    for n in P:
        c = sorted(s for s, v in by.items() if len(v) >= n and s not in used)
        if not c: T = None; break
        s = rng.choice(c); used.add(s); T += rng.sample(by[s], n)
    if T:
        v = kap([x["seal"] for x in T], [next(iter(x["fam"])) for x in T])
        if v == v: vals.append(v)
vals = np.array(vals)
res["HT_at_Khania_profile"] = dict(draws=len(vals), seal_profile=P, mean=round(float(vals.mean()), 3), p5=round(float(np.percentile(vals, 5)), 3), p95=round(float(np.percentile(vals, 95)), 3)) if len(vals) else "HT has too few large seals"
print(json.dumps({k: v for k, v in res.items() if k != "marks_per_seal"}, indent=0)); print(json.dumps(res["marks_per_seal"])[:1500])
json.dump(res, open(ROOT + "/data/seal_mark_khania.json", "w"), indent=1, ensure_ascii=False)
