"""Seal x countermark x scribe x findspot on inscribed sealings. Permutation tests of association (mutual information)."""
import json, collections, random, math
import aegean
random.seed(3)
Y = json.load(open("/home/claude/work/enrich/younger.json"))
docs = {d.id: d for d in aegean.load("lineara")}
rows = []
for k, y in Y.items():
    if not y.get("seals") or k not in docs: continue
    d = docs[k]; m = d.meta
    signs = [s for t in d.tokens for s in t.signs if t.kind.value in ("word", "logogram", "syllable") or True]
    mark = " ".join(t.text for t in d.tokens if t.kind.value != "separator") or "(none)"
    for s in y["seals"][:1]:
        rows.append({"id": k, "seal": s["seal"], "motif": s["motif"], "mark": mark, "scribe": m.scribe or "", "findspot": m.findspot or "", "support": m.support, "site": m.site})
print(len(rows), collections.Counter(r["support"] for r in rows), collections.Counter(r["site"] for r in rows))
def mi(pairs):
    n = len(pairs); a = collections.Counter(x for x, _ in pairs); b = collections.Counter(y for _, y in pairs); j = collections.Counter(pairs)
    return sum(c / n * math.log((c / n) / (a[x] / n * b[y] / n)) for (x, y), c in j.items())
def test(rows, f1, f2, n=5000, minc=3):
    rr = [r for r in rows if r[f1] and r[f2]]
    c1 = collections.Counter(r[f1] for r in rr); c2 = collections.Counter(r[f2] for r in rr)
    rr = [r for r in rr if c1[r[f1]] >= minc and c2[r[f2]] >= minc]
    xs = [r[f1] for r in rr]; ys = [r[f2] for r in rr]
    obs = mi(list(zip(xs, ys))); null = []
    for _ in range(n):
        random.shuffle(ys); null.append(mi(list(zip(xs, ys))))
    p = (1 + sum(v >= obs for v in null)) / (n + 1)
    return {"pair": f"{f1} x {f2}", "n": len(rr), "levels": [len(set(xs)), len(set(ys))], "mi": round(obs, 3), "null_mean": round(sum(null) / n, 3), "null_max": round(max(null), 3), "p": p}
res = []
for site in ["Haghia Triada", None]:
    sub = [r for r in rows if site is None or r["site"] == site]
    for a, b in [("seal", "mark"), ("seal", "scribe"), ("seal", "findspot"), ("mark", "findspot"), ("scribe", "mark"), ("seal", "support")]:
        t = test(sub, a, b); t["scope"] = site or "all"; res.append(t); print(t)
# top seal -> mark contingency for HT
ct = collections.defaultdict(collections.Counter)
for r in rows: ct[(r["seal"], r["motif"][:40])][r["mark"]] += 1
top = sorted(ct.items(), key=lambda kv: -sum(kv[1].values()))[:15]
for (s, mo), c in top: print(s, mo, sum(c.values()), c.most_common(6))
json.dump({"rows": rows, "tests": res}, open("/home/claude/work/enrich/sealstats.json", "w"), ensure_ascii=False)
