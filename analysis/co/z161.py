"""Z161: do Linear A fraction values differ between dry goods and liquids (a measure class Linear A could carry)?
Entries: a commodity logogram followed by numeral tokens (pyaegean 'lineara'); fraction tokens contain '⁄'. Classes by
logogram base: dry GRA NI OLIV CYP (+ ligatures), liquid VIN OLE (+ ligatures). Statistic: total variation distance between
the fraction-value distributions of dry and liquid entries (entries with 1+ fraction); null: class labels shuffled among
those entries (10,000). Also: share of entries with any fraction, dry vs liquid (Fisher)."""
import os, re, json, random, collections
import aegean, numpy as np
from scipy.stats import fisher_exact
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
DRY = {"GRA", "NI", "OLIV", "CYP"}; LIQ = {"VIN", "OLE"}
def base(t): return re.split(r"[+\[ ]", t)[0]
E = []
for d in aegean.load("lineara"):
    T = [(t.kind.value, t.text) for t in d.tokens]
    for i, (k, x) in enumerate(T):
        if k != "logogram": continue
        b = base(x); cl = "dry" if b in DRY else "liquid" if b in LIQ else None
        if not cl: continue
        fr = []; j = i + 1
        while j < len(T) and T[j][0] == "numeral":
            if "⁄" in T[j][1]: fr.append(T[j][1].replace("≈ ", ""))
            j += 1
        if j == i + 1: continue
        E.append((cl, b, tuple(fr)))
withf = [e for e in E if e[2]]
def tv(L):
    a = collections.Counter(f for c, _, F in L if c == "dry" for f in F); b = collections.Counter(f for c, _, F in L if c == "liquid" for f in F)
    na, nb = sum(a.values()), sum(b.values()); return 0.5 * sum(abs(a[k] / na - b[k] / nb) for k in set(a) | set(b))
obs = tv(withf); rng = random.Random(161); labs = [e[0] for e in withf]; null = []
for _ in range(10000):
    rng.shuffle(labs); null.append(tv([(l, b, F) for l, (_, b, F) in zip(labs, withf)]))
p = (sum(x >= obs for x in null) + 1) / 10001
tab = [[sum(1 for c, _, F in E if c == cl and F) for cl in ("dry", "liquid")], [sum(1 for c, _, F in E if c == cl and not F) for cl in ("dry", "liquid")]]
dist = {cl: collections.Counter(f for c, _, F in withf if c == cl for f in F).most_common() for cl in ("dry", "liquid")}
out = dict(entries=len(E), with_fraction=len(withf), tv=round(obs, 3), null_mean=round(float(np.mean(null)), 3), p=p,
           share_with_fraction={"dry": round(tab[0][0] / (tab[0][0] + tab[1][0]), 3), "liquid": round(tab[0][1] / (tab[0][1] + tab[1][1]), 3)},
           fisher_p=fisher_exact(tab)[1], fractions=dist, by_sign=collections.Counter((b, bool(F)) for _, b, F in E).most_common())
json.dump(out, open(ROOT + "/data/z161_la_fractions.json", "w"), indent=1, ensure_ascii=False); print(json.dumps({k: v for k, v in out.items() if k != "by_sign"}, ensure_ascii=False))
