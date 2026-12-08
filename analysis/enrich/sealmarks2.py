"""Seal x written mark on Haghia Triada hanging nodules, from the corrected seal identifications (DBAS-HTC over Younger)."""
import json, collections, random, math
random.seed(3)
O = [o for o in json.load(open("out/objects.json")) if o["id"].startswith("HTWa") and o["seal"]]
G1 = {"*301", "ZE"}; G2 = {"KA", "KU", "SI", "RO", "I", "TE"}
def mark(o): return (o["words"] or o["logograms"] or o["reading"] or "").strip()
rows = [(o["seal"], mark(o), o["scribe"], o["seal_motif"]) for o in O]
def mi(p):
    n = len(p); a = collections.Counter(x for x, _ in p); b = collections.Counter(y for _, y in p); j = collections.Counter(p)
    return sum(c / n * math.log(c * n / (a[x] * b[y])) for (x, y), c in j.items())
def test(pairs, name, n=10000, minc=3):
    c1 = collections.Counter(x for x, _ in pairs); c2 = collections.Counter(y for _, y in pairs)
    pairs = [(x, y) for x, y in pairs if x and y and c1[x] >= minc and c2[y] >= minc]
    xs = [x for x, _ in pairs]; ys = [y for _, y in pairs]; obs = mi(pairs); null = []
    for _ in range(n): random.shuffle(ys); null.append(mi(list(zip(xs, ys))))
    return {"pair": name, "n": len(pairs), "levels": [len(set(xs)), len(set(ys))], "mi": round(obs, 3), "null_mean": round(sum(null) / n, 3), "null_max": round(max(null), 3), "p": (1 + sum(v >= obs for v in null)) / (n + 1)}
tests = [test([(s, m) for s, m, _, _ in rows], "seal x mark"), test([(s, h) for s, _, h, _ in rows], "seal x scribe")]
print(tests)
c = collections.defaultdict(collections.Counter); mot = {}; scr = collections.defaultdict(collections.Counter)
for s, m, h, mo in rows:
    c[s][m] += 1; mot.setdefault(s, mo)
    if h: scr[s][h] += 1
out = []
for s, cc in c.items():
    n = sum(cc.values())
    if n < 5: continue
    a = sum(v for k, v in cc.items() if k in G1); b = sum(v for k, v in cc.items() if k in G2)
    out.append({"seal": s, "motif": mot[s], "nodules": n, "marks_301_ze": a, "marks_ka_ku_si_ro_te": b, "group": "*301 / ZE" if a > b else "KA / KU / SI / RO / TE",
                "purity_pct": round(100 * max(a, b) / max(1, a + b)), "top_marks": ", ".join(f"{k} {v}" for k, v in cc.most_common(5)),
                "scribes": ", ".join(f"{k.replace('HT Wa ', '')} {v}" for k, v in scr[s].most_common(4))})
out.sort(key=lambda r: (r["group"], -r["nodules"]))
minority = sum(min(r["marks_301_ze"], r["marks_ka_ku_si_ro_te"]) for r in out)
print("seals", len(out), "minority", minority, "of", sum(r["marks_301_ze"] + r["marks_ka_ku_si_ro_te"] for r in out))
for r in out: print(r["seal"], r["motif"][:30], r["nodules"], r["marks_301_ze"], r["marks_ka_ku_si_ro_te"])
rep = json.load(open("enrich/dbas_replicate.json"))
tests.append({"pair": "seal x mark (DBAS-HTC only)", "n": rep["nodules"], "levels": [rep["seals"], 7], "mi": rep["mi"], "null_mean": rep["null_mean"], "null_max": rep["null_max"], "p": 1 / 5001})
json.dump(out, open("out/seal_marks.json", "w"), ensure_ascii=False, indent=0)
json.dump(tests, open("out/seal_tests.json", "w"), indent=0)
