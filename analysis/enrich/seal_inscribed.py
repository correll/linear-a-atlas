"""Per seal (Haghia Triada, DBAS-HTC catalogue): how many of its nodules carry writing? Is writing a per-seal practice?"""
import json, collections, random, math
random.seed(11)
rows = []
for rec in open("/home/claude/dl/dbas/ht_seals.txt").read().strip().split(";"):
    p = rec.split(",")
    if p[0] in ("-", "") or not p[1]: continue
    rows.append({"cms": f"CMS II.6 {p[0]}", "occ": int(p[1]), "nodule": p[2], "kind": p[3], "motif": p[4]})
Y = json.load(open("enrich/younger.json"))
ins = collections.Counter()
for k, y in Y.items():
    if k.startswith("HTW"):
        for s in y.get("seals", [])[:1]: ins[s["cms"]] += 1
for r in rows: r["inscribed"] = min(ins.get(r["cms"], 0), r["occ"])
wa = [r for r in rows if r["nodule"] == "Wa" and r["occ"] >= 5]
tot_o = sum(r["occ"] for r in wa); tot_i = sum(r["inscribed"] for r in wa); p0 = tot_i / tot_o
print("Wa seals >=5 nodules:", len(wa), "nodules", tot_o, "inscribed", tot_i, f"pooled {p0:.2f}")
for r in sorted(wa, key=lambda r: -r["occ"]): print(f'{r["cms"]:14} {r["kind"]:11} {r["motif"]:9} occ={r["occ"]:3} inscribed={r["inscribed"]:3} {100*r["inscribed"]/r["occ"]:.0f}%')
# dispersion test: chi-square of per-seal inscribed counts vs binomial with pooled rate, null by simulation
def chi(counts):
    return sum((i - o * p0) ** 2 / (o * p0 * (1 - p0)) for o, i in counts)
obs = chi([(r["occ"], r["inscribed"]) for r in wa])
null = [chi([(r["occ"], sum(random.random() < p0 for _ in range(r["occ"]))) for r in wa]) for _ in range(2000)]
print("dispersion chi2", round(obs, 1), "null mean", round(sum(null) / len(null), 1), "max", round(max(null), 1))
zero = [r for r in wa if r["inscribed"] == 0]; full = [r for r in wa if r["inscribed"] >= 0.8 * r["occ"]]
print("never inscribed:", [(r["cms"], r["occ"]) for r in zero]); print(">=80% inscribed:", [(r["cms"], r["occ"]) for r in full])
# seal kind vs nodule type
ct = collections.Counter((r["kind"], r["nodule"]) for r in rows)
kinds = ["metal ring", "hard stone", "soft stone"]
for k in kinds: print(k, {n: ct[(k, n)] for n in ["Wa", "Wb", "Wd", "We", "Wc"]})
json.dump({"seals": rows, "wa": wa, "dispersion": {"chi2": obs, "null_mean": sum(null) / len(null), "null_max": max(null)}, "pooled": p0}, open("enrich/seal_inscribed.json", "w"))
