"""Seal identity per Haghia Triada sealing from the DBAS-HTC catalogue (authoritative where Younger's commentary disagrees)."""
import json
m = {}
for line in open("/home/claude/dl/dbas/ht_catB.txt"):
    _, rng, sign, cnt, cms = line.strip().split("|")
    if cms == "-": continue
    a = rng.split()[1].split("-"); lo = int(a[0]); hi = int(a[1]) if len(a) == 2 else lo
    for n in range(lo, hi + 1): m[f"HTWa{n}"] = "CMS II.6 " + cms
wc = {3001: 142, 3002: 142, 3003: 142, 3004: 142, 3005: 142, 3006: 142, 3007: 142, 3008: 142, 3009: 142, 3010: 142, 3011: 142, 3012: 142, 3013: 148, 3014: 77, 3015: 11, 3016: 21, 3017: 21, 3018: 33, 3019: 33, 3022: 70, 3023: 142, 3024: 21}
for k, v in wc.items(): m[f"HTWc{k}"] = f"CMS II.6 {v}"
for k, v in {"HTWa1019": 122, "HTWa1020": 80, "HTWa1021": 98, "HTWeWc3020": 115}.items(): m[k] = f"CMS II.6 {v}"
json.dump(m, open("enrich/dbas_map.json", "w")); print(len(m))
