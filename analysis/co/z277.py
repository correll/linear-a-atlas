"""Z277 (data/z277_key.json): how often synthetic Linear A contains RI-KA-TA. PYTHONHASHSEED=0."""
import os, json, random, collections, itertools
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z275.py").read(); src = src[:src.index("def draw(")]
g = {"__name__": "p"}; exec(compile(src, "z275p", "exec"), g)
W2 = sorted(g["main_types"]()); LA = [s for s in W2 if len(s) >= 3]
st = collections.Counter(s[0] for s in W2); tr = collections.defaultdict(collections.Counter)
for s in W2:
    for a, b in zip(s, s[1:]): tr[a][b] += 1
lens = [len(s) for s in LA]
def draw(c, rng): k = sorted(c); return rng.choices(k, weights=[c[x] for x in k])[0]
rng = random.Random(277); T = ("RI", "KA", "TA"); hit = 0; N = 2000
for _ in range(N):
    out = set()
    while len(out) < len(LA):
        n = rng.choice(lens); s = [draw(st, rng)]
        while len(s) < n and tr[s[-1]]: s.append(draw(tr[s[-1]], rng))
        if len(s) == n: out.add(tuple(s))
    hit += T in out
tot = sum(st.values()); P = lambda s: st[s[0]] / tot * tr[s[0]][s[1]] / max(sum(tr[s[0]].values()), 1) * tr[s[1]][s[2]] / max(sum(tr[s[1]].values()), 1)
signs = sorted(set(st) | {b for a in list(tr) for b in tr[a]}); pr = P(T); rank = 1 + sum(1 for s in itertools.product(signs, repeat=3) if P(s) > pr)
res = dict(share_with_RI_KA_TA=hit / N, corpora=N, chain_probability=pr, rank_among_three_sign_strings=rank, three_sign_strings=len(signs) ** 3, real_three_sign_types=sum(1 for s in LA if len(s) == 3))
res["P1"] = dict(holds=res["share_with_RI_KA_TA"] < 0.05)
json.dump(res, open(ROOT + "/data/z277_result.json", "w"), indent=1); print(json.dumps(res, indent=1))
