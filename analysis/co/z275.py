"""Z275 (data/z275_key.json): exact Linear A words in Linear B vs Markov-chain synthetic Linear A. PYTHONHASHSEED=0."""
import os, sys, json, re, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis")
import aegean
SY = re.compile(r"^[A-Z]*[AEIOU]$")
voc = collections.defaultdict(set)
for d in aegean.load("damos"):
    p = d.id.split()[0]
    for w in d.words:
        if not re.search(r"[\[\]?]", w.text): voc[p].add(w.text.upper()); voc["ALL"].add(w.text.upper())
def main_types():
    out = set()
    for d in aegean.load("lineara"):
        for w in d.words:
            s = tuple(x.upper() for x in (w.signs or w.text.split("-")))
            if len(s) >= 2 and all(SY.match(x) for x in s): out.add(s)
    return out
def sigla_types():
    out = set()
    for r in json.load(open(ROOT + "/data/sigla_words.json"))["objects"].values():
        for w in r.split():
            s = tuple(x.upper().replace("₂", "2").replace("₃", "3") for x in w.split("-"))
            if len(s) >= 2 and all(SY.match(x) for x in s): out.add(s)
    return out
def draw(c, rng): k = sorted(c); return rng.choices(k, weights=[c[x] for x in k])[0]
def run(W2, seed):
    W2 = sorted(W2); LA = [s for s in W2 if len(s) >= 3]; st = collections.Counter(s[0] for s in W2); tr = collections.defaultdict(collections.Counter)
    for s in W2:
        for a, b in zip(s, s[1:]): tr[a][b] += 1
    lens = [len(s) for s in LA]; rng = random.Random(seed)
    def synth():
        out = set()
        while len(out) < len(LA):
            n = rng.choice(lens); s = [draw(st, rng)]
            while len(s) < n and tr[s[-1]]: s.append(draw(tr[s[-1]], rng))
            if len(s) == n: out.add(tuple(s))
        return out
    cnt = lambda W, site: sum("-".join(s) in voc[site] for s in W)
    S = [synth() for _ in range(1000)]; res = dict(n_types=len(LA))
    for site in ("KN", "PY", "ALL"):
        r = cnt(LA, site); v = [cnt(x, site) for x in S]
        res[site] = dict(real=r, words=sorted("-".join(s) for s in LA if "-".join(s) in voc[site]), synth_mean=round(float(np.mean(v)), 2), synth_max=max(v), ratio=round(r / max(np.mean(v), 1e-9), 1), p=round((1 + sum(x >= r for x in v)) / 1001, 4))
    return res
res = dict(main=run(main_types(), 275), sigla=run(sigla_types(), 2750))
res["P1"] = dict(holds=res["main"]["KN"]["p"] < 0.01); res["P2"] = dict(holds=res["sigla"]["KN"]["p"] < 0.01); res["P3"] = dict(holds=res["main"]["ALL"]["p"] < 0.01); res["P4"] = dict(holds=res["main"]["PY"]["p"] > 0.05)
json.dump(res, open(ROOT + "/data/z275_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
