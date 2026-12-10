"""Z133 (pre-registered in CLAUDE.md before running): JA-/A- (I-, U-) initial alternation."""
import os as _os, re, json, random, collections, aegean
from scipy.stats import fisher_exact
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
ZID = re.compile(r"Z[a-g]")
V = ("A", "I", "U")
types = collections.defaultdict(lambda: dict(z=0, other=0, docs=set()))
for d in aegean.load("lineara"):
    z = bool(ZID.search(d.id))
    for t in d.tokens:
        if t.kind.value != "word": continue
        s = t.text.split("-")
        if len(s) < 3: continue
        types[t.text]["z" if z else "other"] += 1; types[t.text]["docs"].add(d.id)
W = sorted(types)
first = [w.split("-")[0] for w in W]; rest = ["-".join(w.split("-")[1:]) for w in W]
def pairs(fs):
    by = collections.defaultdict(set)
    for f, r in zip(fs, rest): by[r].add(f)
    return sorted((r, v) for r, S in by.items() if "JA" in S for v in V if v in S)
obs = pairs(first)
rng = random.Random(133); fs = first[:]; ge = 0; null = []
for _ in range(10000):
    rng.shuffle(fs); n = len(pairs(fs)); null.append(n); ge += n >= len(obs)
pa = (ge + 1) / 10001
members = {("JA-" + r) for r, v in obs} | {(v + "-" + r) for r, v in obs}
def btest(drop, seed):
    keep = [w for w in W if not any(s in w for s in drop)]
    mem = [w in members for w in keep]; zz = [types[w]["z"] > 0 for w in keep]
    T = [[sum(m and z for m, z in zip(mem, zz)), sum(m and not z for m, z in zip(mem, zz))],
         [sum((not m) and z for m, z in zip(mem, zz)), sum((not m) and not z for m, z in zip(mem, zz))]]
    _, pf = fisher_exact(T, alternative="greater")
    r2 = random.Random(seed); lab = zz[:]; g = 0
    for _ in range(10000):
        r2.shuffle(lab); g += sum(m and z for m, z in zip(mem, lab)) >= T[0][0]
    return dict(table=T, p_fisher=pf, p_perm=(g + 1) / 10001)
out = dict(n_types=len(W), pairs=[dict(ja="JA-" + r, other=v + "-" + r,
           ja_z=types["JA-" + r]["z"], ja_other=types["JA-" + r]["other"],
           v_z=types[v + "-" + r]["z"], v_other=types[v + "-" + r]["other"],
           docs=sorted(types["JA-" + r]["docs"] | types[v + "-" + r]["docs"])) for r, v in obs],
           a=dict(observed=len(obs), null_mean=sum(null) / len(null), null_max=max(null), p=pa),
           b=btest([], 1331), b_prime=btest(["SA-SA-RA", "DI-KI-TE"], 1332))
json.dump(out, open(ROOT + "/data/z133_ja_prefix.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: out[k] for k in ("n_types", "a", "b", "b_prime")}))
for q in out["pairs"]: print(q)
