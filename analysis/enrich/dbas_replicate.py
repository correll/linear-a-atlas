"""Replicate the seal x mark split on the independent DBAS-HTC catalogue (Jasink & Valinoti), nodule by nodule."""
import collections, math, random, json
random.seed(7)
rows = []
for line in open("/home/claude/dl/dbas/ht_catB.txt"):
    _, rng, sign, cnt, cms = line.strip().split("|")
    a = rng.split()[1].split("-"); n = int(a[1]) - int(a[0]) + 1 if len(a) == 2 else 1
    if cms == "-": continue
    rows += [(f"CMS II.6 {cms}", sign)] * n
G1 = {"*301", "ZE"}; G2 = {"KA", "KU", "SI", "RO", "TE", "I"}
rows = [(s, m) for s, m in rows if m in G1 | G2]
def mi(p):
    n = len(p); a = collections.Counter(x for x, _ in p); b = collections.Counter(y for _, y in p); j = collections.Counter(p)
    return sum(c / n * math.log(c * n / (a[x] * b[y])) for (x, y), c in j.items())
seals = [s for s, _ in rows]; marks = [m for _, m in rows]
obs = mi(rows); null = []
for _ in range(5000):
    random.shuffle(marks); null.append(mi(list(zip(seals, marks))))
marks = [m for _, m in rows]
grp = collections.defaultdict(lambda: [0, 0])
for s, m in rows: grp[s][0 if m in G1 else 1] += 1
big = {s: v for s, v in grp.items() if sum(v) >= 5}
minority = sum(min(v) for v in big.values()); tot = sum(sum(v) for v in big.values())
res = {"nodules": len(rows), "seals": len(set(seals)), "mi": round(obs, 3), "null_mean": round(sum(null) / len(null), 3), "null_max": round(max(null), 3), "seals_5plus": len(big), "minority_nodules": minority, "nodules_5plus": tot}
print(res); print(sorted(((s, v) for s, v in big.items()), key=lambda x: -sum(x[1])))
json.dump(res, open("enrich/dbas_replicate.json", "w"))
