"""Z299 (data/z299_key.json): size order beyond the first entry; fractional entries last. PYTHONHASHSEED=0. Run with analysis/ on sys.path."""
import os, re, json, random, itertools
ROOT = os.environ["ATLAS_ROOT"]; src = open(ROOT + "/analysis/co/z298.py").read(); g = {"__name__": "z"}; exec(compile(src[:src.index("LA = lists(")], "z298", "exec"), g)
lists, desc = g["lists"], g["desc"]; rng = random.Random(299); N = 2000
def frac_later(L):
    c = n = 0
    for _, a in L:
        for i, j in itertools.combinations(range(len(a)), 2):
            fi, fj = a[i].denominator != 1, a[j].denominator != 1
            if fi != fj: n += 1; c += fj
    return c, n
def perm(L, stat):
    c, n = stat(L); ge = 0; nu = []
    for _ in range(N):
        x = stat([(k, rng.sample(a, len(a))) for k, a in L])[0]; nu.append(x); ge += x >= c
    nu.sort(); return dict(lists=len(L), tablets=len({k for k, _ in L}), pairs=n, count=c, share=round(c / n, 3) if n else None, null_95=round(nu[int(.95 * N)] / n, 3) if n else None, p=round((ge + 1) / (N + 1), 4))
def run(L):
    R = [(k, a[1:]) for k, a in L if len(a) >= 4 and len(set(a[1:])) > 1]; F = [(k, a) for k, a in L if 0 < sum(x.denominator != 1 for x in a) < len(a)]
    return dict(without_first_entry=perm(R, desc), fractional_later=perm(F, frac_later))
res = dict(linear_a=run(lists("lineara", lambda d: re.match(r"^[A-Z]+\d", d.id) is not None)), PY=run(lists("damos", lambda d: d.id.startswith("PY"))))
res["P1"] = dict(holds=res["linear_a"]["without_first_entry"]["p"] < 0.05); res["P2"] = dict(holds=res["linear_a"]["fractional_later"]["p"] < 0.05)
_p = os.environ.get("OUT") or ROOT + "/data/z299_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
