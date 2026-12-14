"""Z282 (data/z282_key.json): bootstrap of Linear A's sign-pattern distance to Knossos and Pylos. PYTHONHASHSEED=0."""
import os, json, re, math, random, collections, aegean
ROOT = os.environ["ATLAS_ROOT"]; rng = random.Random(282); N = int(os.environ.get("DRAWS", 10000))
SUB = str.maketrans("₂₃", "23")
def bw(site):
    s = set()
    for d in aegean.load("damos"):
        if d.meta.site != site: continue
        for t in d.tokens:
            if t.kind.value == "word" and not re.search(r"[\[\]?<>{}*]", t.text) and len(t.text.split("-")) >= 2: s.add(t.text.lower())
    return sorted(s)
KN, PY = bw("Knossos"), bw("Pylos"); O = json.load(open(ROOT + "/data/objects.json"))
LA = sorted({w.translate(SUB).lower() for o in O for w in (o.get("words") or "").split() if len(w.split("-")) >= 2 and "*" not in w and "+" not in w})
def dist(words, k):
    c = collections.Counter()
    for w in words:
        s = ["#"] + w.split("-") + ["$"]
        c.update(s[1:-1] if k == 1 else zip(s, s[1:]))
    return c
def js(p, q):
    P = sum(p.values()); Q = sum(q.values()); d = 0
    for k in set(p) | set(q):
        a = p[k] / P; b = q[k] / Q; m = (a + b) / 2
        if a: d += a / 2 * math.log2(a / m)
        if b: d += b / 2 * math.log2(b / m)
    return math.sqrt(d)
n = min(len(LA), len(KN), len(PY)); res = dict(types=dict(LA=len(LA), KN=len(KN), PY=len(PY)), n=n, draws=N)
for k, name in ((1, "signs"), (2, "sign pairs")):
    v = collections.defaultdict(list)
    for _ in range(N):
        A, K, P = (dist(rng.choices(x, k=n), k) for x in (LA, KN, PY))
        v["A-KN"].append(js(A, K)); v["A-PY"].append(js(A, P)); v["KN-PY"].append(js(K, P))
    m = {a: sum(b) / N for a, b in v.items()}; gap = sorted(p - q for p, q in zip(v["A-PY"], v["A-KN"]))
    res[name] = dict({a: round(b, 3) for a, b in m.items()}, share_knossos_closer=round(sum(g > 0 for g in gap) / N, 4), gap_5_95=[round(gap[int(.05 * N)], 3), round(gap[int(.95 * N)], 3)],
                     gap_over_kn_py=round((m["A-PY"] - m["A-KN"]) / m["KN-PY"], 2))
res["P1"] = dict(holds=res["signs"]["share_knossos_closer"] >= 0.975); res["P2"] = dict(holds=res["sign pairs"]["share_knossos_closer"] >= 0.975)
_p = ROOT + "/data/z282_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1))
