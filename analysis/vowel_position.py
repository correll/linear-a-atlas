"""Davis (2026, hyp. 19): Minoan had three primary vowels a, i, u; e and o arose later and sit mostly in the last
two syllables of a word. Test: share of e/o-vowel signs at each position of words of 3+ signs, Linear A against
Linear B (Knossos, Pylos), whose Greek has e and o everywhere. Also on SigLA. Permutation: shuffle signs within
each word (keeps each word's vowels, breaks their order)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, io, contextlib, json, re, random
import numpy as np
sys.path.insert(0, ROOT + "/analysis")
with contextlib.redirect_stdout(io.StringIO()):
    from prefix_lb import vocab
rng = random.Random(5)
def vowel(s):
    s = s.rstrip("₂₃"); m = re.search(r"([AEIOU])$", s); return m.group(1) if m else None
def profile(V):
    pos = {"first": [0, 0], "middle": [0, 0], "penult": [0, 0], "last": [0, 0]}
    for w in V:
        if len(w) < 3: continue
        for i, s in enumerate(w):
            v = vowel(s)
            if not v: continue
            k = "first" if i == 0 else "last" if i == len(w) - 1 else "penult" if i == len(w) - 2 else "middle"
            pos[k][0] += v in "EO"; pos[k][1] += 1
    return {k: round(a / b, 3) for k, (a, b) in pos.items()}
def stat(p): return (p["penult"] + p["last"]) / 2 - (p["first"] + p["middle"]) / 2 if p["middle"] == p["middle"] else 0
def test(V, name, n=10000):
    obs = profile(V); o = stat(obs); null = []
    W = [list(w) for w in sorted(V) if len(w) >= 3]
    for _ in range(n):
        S = set()
        for w in W:
            x = w[:]; rng.shuffle(x); S.add(tuple(x))
        null.append(stat(profile(S)))
    null = np.array(null)
    r = dict(corpus=name, words=len(W), e_o_share_by_position=obs, late_minus_early=round(o, 3), null_mean=round(float(null.mean()), 3),
             p_late=round(float(((null >= o).sum() + 1) / (n + 1)), 5))
    print(r); return r
O = json.load(open(ROOT + "/data/objects.json"))
VS = set()
for ob in O:
    for w in (ob.get("sigla_reading") or "").split():
        s = tuple(x.upper() for x in w.split("-"))
        if len(s) >= 2 and all(re.match(r"^[A-Z]+[₂₃]?$", x) for x in s): VS.add(s)
res = [test(vocab("lineara"), "Linear A"), test(VS, "Linear A (SigLA)"), test(vocab("damos", "KN"), "Linear B Knossos", 10000), test(vocab("damos", "PY"), "Linear B Pylos", 10000)]
json.dump(res, open(ROOT + "/data/vowel_position.json", "w"), indent=1, ensure_ascii=False)

# ratios against the first syllable, with bootstrap intervals over words
def ratios(V):
    p = profile(V); return p["last"] / p["first"], p["penult"] / p["first"]
boot = {}
for name, V in (("Linear A", vocab("lineara")), ("Linear A (SigLA)", VS), ("Linear B Knossos", vocab("damos", "KN")), ("Linear B Pylos", vocab("damos", "PY"))):
    W = [w for w in sorted(V) if len(w) >= 3]; R1, R2 = [], []
    for _ in range(10000):
        S = [W[rng.randrange(len(W))] for _ in W]
        a, b = ratios(S); R1.append(a); R2.append(b)
    a, b = ratios(W)
    boot[name] = dict(last_vs_first=round(a, 2), last_ci=[round(float(np.percentile(R1, 2.5)), 2), round(float(np.percentile(R1, 97.5)), 2)],
                      penult_vs_first=round(b, 2), penult_ci=[round(float(np.percentile(R2, 2.5)), 2), round(float(np.percentile(R2, 97.5)), 2)])
    print(name, boot[name])
res.append(dict(ratios_bootstrap=boot))
json.dump(res, open(ROOT + "/data/vowel_position.json", "w"), indent=1, ensure_ascii=False)
