"""P7: do Linear A sites become less alike with distance, channel by channel and combined? Pair z-scores from
data/site_channels.json (each channel against 10,000 support-stratified shuffles); Spearman of z with km; Mantel
test by permuting site labels (10,000). Combined = mean z over the channels available for the pair.
Writes data/distance_decay.json."""
import os, json, random, math, itertools, statistics as st
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
d = json.load(open(ROOT + "/data/site_channels.json")); N = int(os.environ.get("NPERM", 10000))
CH = ["words", "names", "terms", "signs", "goods"]
Z = {c: {frozenset((r["a"], r["b"])): r["z"] for r in d["channels"][c] if r["z"] is not None} for c in CH}
KM = {frozenset((r["a"], r["b"])): r["km"] for r in d["channels"]["words"]}
Z["combined (words+signs+goods)"] = {p: st.mean([Z[c][p] for c in ("words", "signs", "goods") if p in Z[c]]) for p in KM}
Z["combined (all five)"] = {p: st.mean([Z[c][p] for c in CH if p in Z[c]]) for p in KM}
def rk(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v)
    for k, i in enumerate(o): r[i] = k
    return r
def spear(x, y):
    a, b = rk(x), rk(y); ma, mb = st.mean(a), st.mean(b)
    return sum((p - ma) * (q - mb) for p, q in zip(a, b)) / math.sqrt(sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b))
out = {}; rng = random.Random(3)
for c, zz in Z.items():
    S = sorted({s for p in zz for s in p}); pairs = [tuple(sorted(p)) for p in zz]
    def stat(m): return spear([KM[frozenset((m[a], m[b]))] for a, b in pairs], [zz[frozenset((a, b))] for a, b in pairs])
    o = stat({s: s for s in S}); cnt = 0
    for _ in range(N):
        P = S[:]; rng.shuffle(P); cnt += stat(dict(zip(S, P))) <= o
    out[c] = dict(sites=len(S), pairs=len(pairs), spearman=round(o, 3), mantel_p=round((1 + cnt) / (1 + N), 4))
    print(c, out[c])
json.dump(out, open(ROOT + "/data/distance_decay.json", "w"), indent=1)
