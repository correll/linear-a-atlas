"""Z271 (data/z271_key.json): Z266/Z267 on SigLA readings. Run with PYTHONHASHSEED=0."""
import os, sys, json, re, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis")
import aegean
SY = re.compile(r"^([A-Z]*?)([AEIOU])$")
W2 = set()
for r in json.load(open(ROOT + "/data/sigla_words.json"))["objects"].values():
    for w in r.split():
        s = tuple(x.upper().replace("₂", "2").replace("₃", "3") for x in w.split("-"))
        if len(s) >= 2 and all(SY.match(x) for x in s): W2.add(s)
W2 = sorted(W2); LA = [s for s in W2 if len(s) >= 3]
voc = {k: set() for k in ("KN", "PY")}
for d in aegean.load("damos"):
    p = d.id.split()[0]
    if p in voc:
        for w in d.words:
            if not re.search(r"[\[\]?]", w.text): voc[p].add(w.text.upper())
def oform(t):
    m = SY.match(t[-1]); return None if m.group(2) == "O" else "-".join(t[:-1] + (m.group(1) + "O",))
def stat(words, site):
    R = O = 0; hits = []
    for s in words:
        f = oform(s)
        if f and f in voc[site]:
            if s[-1] in ("RE", "RU"): R += 1
            else: O += 1
            hits.append("-".join(s) + " ~ " + f.lower())
    return R, O, hits
st = collections.Counter(s[0] for s in W2); tr = collections.defaultdict(collections.Counter)
for s in W2:
    for a, b in zip(s, s[1:]): tr[a][b] += 1
lens = [len(s) for s in LA]
def draw(c, rng): k = sorted(c); return rng.choices(k, weights=[c[x] for x in k])[0]
def synth(rng):
    out = set()
    while len(out) < len(LA):
        n = rng.choice(lens); s = [draw(st, rng)]
        while len(s) < n and tr[s[-1]]: s.append(draw(tr[s[-1]], rng))
        if len(s) == n: out.add(tuple(s))
    return sorted(out)
rng = random.Random(271); S = [synth(rng) for _ in range(200)]; res = dict(n_types=len(LA), eligible_RE_RU=sum(1 for s in LA if s[-1] in ("RE", "RU")))
for site in ("KN", "PY"):
    R, O, hits = stat(LA, site); N = [stat(x, site)[:2] for x in S]
    res[site] = dict(RE_RU=R, other=O, matches=hits, synth_RE_RU=round(float(np.mean([a for a, _ in N])), 2), synth_other=round(float(np.mean([b for _, b in N])), 2),
                     p_RE_RU=round((1 + sum(a >= R for a, _ in N)) / 201, 4), p_other=round((1 + sum(b >= O for _, b in N)) / 201, 4))
res["P1"] = dict(holds=res["KN"]["p_RE_RU"] < 0.05); res["P2"] = dict(holds=res["KN"]["p_other"] > 0.05); res["P3"] = dict(holds=res["PY"]["p_RE_RU"] > 0.05)
json.dump(res, open(ROOT + "/data/z271_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
