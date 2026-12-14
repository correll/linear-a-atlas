"""Z269 (data/z269_key.json): sibling and Kober statistics vs each corpus's own Markov null, Linear B (known answer) and Linear A."""
import os, sys, json, re, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis")
import aegean
SY = re.compile(r"^([A-Z]*?)([AEIOU])$")
def cons(x): return SY.match(x).group(1) or "V"
LA2 = set()
for d in aegean.load("lineara"):
    for w in d.words:
        s = tuple(x.upper() for x in (w.signs or w.text.split("-")))
        if len(s) >= 2 and all(SY.match(x) for x in s): LA2.add(s)
LB2 = set()
for d in aegean.load("damos"):
    if d.id.split()[0] != "KN": continue
    for w in d.words:
        if re.search(r"[\[\]?]", w.text): continue
        t = tuple(x.upper() for x in w.text.split("-"))
        if len(t) >= 2 and all(SY.match(x) for x in t): LB2.add(t)
def chain(W2):
    st = collections.Counter(s[0] for s in W2); tr = collections.defaultdict(collections.Counter)
    for s in W2:
        for a, b in zip(s, s[1:]): tr[a][b] += 1
    return st, tr
def draw(c, rng): k = list(c); return rng.choices(k, weights=[c[x] for x in k])[0]
def synth(ch, lens, n, rng):
    st, tr = ch; out = set()
    while len(out) < n:
        L = rng.choice(lens); s = [draw(st, rng)]
        while len(s) < L and tr[s[-1]]: s.append(draw(tr[s[-1]], rng))
        if len(s) == L: out.add(tuple(s))
    return out
def stats(W):
    stem = collections.defaultdict(set)
    for w in W: stem[w[:-1]].add(w[-1])
    sib = sum(1 for w in W if len(stem[w[:-1]]) > 1) / len(W)
    pairs = same = 0
    for ends in stem.values():
        e = sorted(ends)
        for i in range(len(e)):
            for j in range(i + 1, len(e)): pairs += 1; same += cons(e[i]) == cons(e[j])
    return sib, (same / pairs if pairs else 0.0), pairs
def test(W, W2, rng, nsyn=100):
    ch = chain(W2); lens = [len(w) for w in W]; r = stats(W); S = [stats(synth(ch, lens, len(W), rng)) for _ in range(nsyn)]
    return dict(sib=round(r[0], 3), sib_synth=round(float(np.mean([s[0] for s in S])), 3), p_sib=round((1 + sum(s[0] >= r[0] for s in S)) / (1 + nsyn), 3),
                kober=round(r[1], 3), kober_synth=round(float(np.mean([s[1] for s in S])), 3), p_kober=round((1 + sum(s[1] >= r[1] for s in S)) / (1 + nsyn), 3), pairs=r[2])
rng = random.Random(269)
LA3 = sorted(w for w in LA2 if len(w) >= 3); LB3 = sorted(w for w in LB2 if len(w) >= 3)
lb = []
for i in range(20):
    W = random.Random(1000 + i).sample(LB3, len(LA3)); lb.append(test(W, LB2, rng))
la = test(LA3, LA2, rng)
res = dict(LB_samples=lb, LB_kober_pass=sum(x["p_kober"] < 0.05 for x in lb), LB_sib_pass=sum(x["p_sib"] < 0.05 for x in lb),
           LB_mean=dict(kober=round(float(np.mean([x["kober"] for x in lb])), 3), kober_synth=round(float(np.mean([x["kober_synth"] for x in lb])), 3),
                        sib=round(float(np.mean([x["sib"] for x in lb])), 3), sib_synth=round(float(np.mean([x["sib_synth"] for x in lb])), 3)), LA=la)
res["P1"] = dict(holds=res["LB_kober_pass"] >= 15); res["P2"] = dict(holds=res["P1"]["holds"] and la["p_kober"] < 0.05, applicable=res["P1"]["holds"])
json.dump(res, open(ROOT + "/data/z269_result.json", "w"), indent=1); print(json.dumps({k: v for k, v in res.items() if k != "LB_samples"}, indent=1))
