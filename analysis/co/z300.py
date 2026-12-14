"""Z300 (data/z300_key.json): list style by hand, Haghia Triada against shuffled hands and matched Linear B. PYTHONHASHSEED=0. Run with analysis/ on sys.path."""
import os, re, json, math, random, collections, aegean
ROOT = os.environ["ATLAS_ROOT"]; src = open(ROOT + "/analysis/co/z298.py").read(); g = {"__name__": "z"}; exec(compile(src[:src.index("LA = lists(")], "z298", "exec"), g)
entries = g["entries"]; rng = random.Random(300); N = 2000; FEAT = ["log_entries", "has_total", "mean_log2_amount", "fraction_share"]
TOTW = {"lineara": {"KU-RO", "PO-TO-KU-RO", "KI-RO"}, "damos": {"to-so", "to-sa", "to-so-de", "to-sa-de"}}
def tablets(corpus, keep, hand):
    T = collections.defaultdict(lambda: [None, [], False])
    for d in aegean.load(corpus):
        if not keep(d): continue
        h = hand(d)
        if not h: continue
        t = T[re.sub(r"[a-e]$", "", d.id.split("+")[0].strip())]; t[0] = h
        t[1] += [e[2] for e in entries(d.tokens, corpus) if e is not None and e[2] > 0]; t[2] |= any(x.kind.value == "word" and x.text in TOTW[corpus] for x in d.tokens)
    return [(h, (math.log(len(a)), float(tot), sum(math.log2(float(x)) for x in a) / len(a), sum(x.denominator != 1 for x in a) / len(a))) for h, a, tot in T.values() if len(a) >= 2]
def eta(T, k):
    by = collections.defaultdict(list)
    for h, f in T: by[h].append(f[k])
    by = {h: v for h, v in by.items() if len(v) >= 2}; allv = [x for v in by.values() for x in v]
    if len(by) < 2: return float("nan")
    m = sum(allv) / len(allv); sst = sum((x - m) ** 2 for x in allv); ssb = sum(len(v) * (sum(v) / len(v) - m) ** 2 for v in by.values())
    return ssb / sst if sst else float("nan")
def keep2(T):
    c = collections.Counter(h for h, _ in T); return [t for t in T if c[t[0]] >= 2]
def test(T):
    T = keep2(T); hs = [h for h, _ in T]; out = dict(tablets=len(T), hands=len(set(hs)), profile=sorted(collections.Counter(hs).values(), reverse=True))
    for k, name in enumerate(FEAT):
        o = eta(T, k); nu = []
        for _ in range(N):
            h2 = hs[:]; rng.shuffle(h2); nu.append(eta([(h, f) for h, (_, f) in zip(h2, T)], k))
        nu = sorted(x for x in nu if x == x); out[name] = dict(eta2=round(o, 3), shuffled_mean=round(sum(nu) / len(nu), 3), shuffled_95=round(nu[int(.95 * len(nu))], 3), p=round((sum(x >= o for x in nu) + 1) / (len(nu) + 1), 4))
    return out, T
def matched(TB, prof):
    by = collections.defaultdict(list)
    for t in TB: by[t[0]].append(t)
    out = []; used = set()
    for k in prof:
        cand = [h for h, v in by.items() if len(v) >= k and h not in used]
        if not cand: return None
        h = rng.choice(cand); used.add(h); out += rng.sample(by[h], k)
    return out
HT = tablets("lineara", lambda d: d.id.startswith("HT") and re.match(r"^[A-Z]+\d", d.id), lambda d: d.meta.scribe); r, HT2 = test(HT); res = dict(haghia_triada=r)
by = collections.defaultdict(list)
for h, f in HT2: by[h].append(f)
res["haghia_triada"]["by_hand"] = {h: dict(tablets=len(v), entries=round(sum(math.exp(f[0]) for f in v) / len(v), 1), with_total=round(sum(f[1] for f in v) / len(v), 2), mean_log2_amount=round(sum(f[2] for f in v) / len(v), 2), fraction_share=round(sum(f[3] for f in v) / len(v), 2)) for h, v in sorted(by.items(), key=lambda kv: -len(kv[1]))}
for s in ("KN", "PY"):
    TB = tablets("damos", lambda d, s=s: d.id.startswith(s), lambda d: (d.meta.scribe or "").replace("?", "").strip() or None); vals = collections.defaultdict(list); n = 0
    for _ in range(200):
        M = matched(TB, r["profile"])
        if not M: continue
        n += 1
        for k, name in enumerate(FEAT):
            v = eta(M, k)
            if v == v: vals[name].append(v)
    res[s] = dict(tablets=len(TB), samples=n, **{name: dict(mean=round(sum(v) / len(v), 3), p5=round(sorted(v)[int(.05 * len(v))], 3), p95=round(sorted(v)[int(.95 * len(v))], 3)) for name, v in vals.items()})
res["P1"] = dict(holds=any(r[f]["p"] < 0.0125 for f in FEAT), features=[f for f in FEAT if r[f]["p"] < 0.0125])
res["P2"] = dict(holds=all(res[s]["samples"] and r[f]["eta2"] < res[s][f]["mean"] for s in ("KN", "PY") for f in FEAT if f in res[s]))
_p = os.environ.get("OUT") or ROOT + "/data/z300_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
