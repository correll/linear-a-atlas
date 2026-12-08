"""H-b (local meaning): words found at two or more sites — do they keep company with different goods at
different sites more than sampling noise allows? Calibrated on Linear B (Knossos vs Pylos vs Thebes),
where one language and one administration make a single meaning the null."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections, math
import numpy as np
import aegean
rng = random.Random(8)
def nxt_logo(tokens, i, k=2):
    for t in tokens[i + 1:i + 1 + k]:
        if t.kind == "logogram":
            return t.text.split("+")[0].split("[")[0]
        if t.kind == "word":
            return None
    return None
def occurrences(docs, site_of, keep):
    occ = collections.defaultdict(list)
    for d in docs:
        s = site_of(d)
        if not s: continue
        toks = [t for t in d.tokens if t.kind != "separator"]
        for i, t in enumerate(toks):
            if t.kind == "word" and t.text.count("-") >= 1 and keep(t.text):
                lg = nxt_logo(toks, i)
                if lg: occ[t.text].append((s, lg))
    return occ
def divergence(pairs):
    # mean over site pairs of total-variation distance between the word's logogram profiles
    by = collections.defaultdict(collections.Counter)
    for s, l in pairs: by[s][l] += 1
    sites = [s for s in by if sum(by[s].values()) >= 1]
    if len(sites) < 2: return None
    keys = set(l for _, l in pairs); tv = []
    for a in range(len(sites)):
        for b in range(a + 1, len(sites)):
            A, B = by[sites[a]], by[sites[b]]; na, nb = sum(A.values()), sum(B.values())
            tv.append(0.5 * sum(abs(A[k] / na - B[k] / nb) for k in keys))
    return float(np.mean(tv))
def test(occ, n=10000):
    words = [w for w, p in occ.items() if len({s for s, _ in p}) >= 2 and len(p) >= 3]
    obs = [divergence(occ[w]) for w in words]
    sims = np.zeros((n, len(words)))
    for j, w in enumerate(words):
        p = occ[w]; S = [s for s, _ in p]; Lg = [l for _, l in p]
        for i in range(n):
            rng.shuffle(Lg); sims[i, j] = divergence(list(zip(S, Lg)))
    mo, ms = float(np.mean(obs)), sims.mean(axis=1)
    per = [dict(word=w, occurrences=len(occ[w]), sites=sorted({s for s, _ in occ[w]}), divergence=round(o, 2),
                null=round(float(sims[:, j].mean()), 2), p=round(float((sims[:, j] >= o).mean()), 3),
                profile={s: dict(collections.Counter(l for s2, l in occ[w] if s2 == s)) for s in {s for s, _ in occ[w]}})
           for j, (w, o) in enumerate(zip(words, obs))]
    return dict(words=len(words), mean_divergence=round(mo, 3), null_mean=round(float(ms.mean()), 3),
                p=round(float((ms >= mo).mean()), 4), per_word=sorted(per, key=lambda r: r["p"]))
la = list(aegean.load("lineara"))
occ_la = occurrences(la, lambda d: d.meta.site, lambda w: "*" not in w)
lb = list(aegean.load("damos"))
occ_lb = occurrences(lb, lambda d: d.id.split()[0] if d.id.split()[0] in ("KN", "PY", "TH", "MY") else None, lambda w: True)
out = dict(linear_a=test(occ_la), linear_b=test(occ_lb, n=10000))
for k in ("linear_a", "linear_b"):
    print(k, {x: out[k][x] for x in ("words", "mean_divergence", "null_mean", "p")})
for r in out["linear_a"]["per_word"][:12]: print(r["word"], r["occurrences"], r["sites"], r["divergence"], r["null"], r["p"], r["profile"])
json.dump(out, open(ROOT + "/data/local_meaning.json", "w"), ensure_ascii=False, indent=1)
