"""Is word-final e an ending? Group the suffix-pair test by the vowel of the added sign: words that are another
attested word plus one final sign, counted by that sign's vowel, against pseudo-vocabularies (signs shuffled
position by position within word length; 10,000 draws). If e were a spelling device for final consonants
it should not mark added endings more than other vowels; if it is an ending vowel, e-signs should be added
more. Linear A vs Knossos and Pylos Linear B."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, collections, random, sys
import numpy as np
src = open(ROOT + "/analysis/suffix_lb.py").read(); exec(src[:src.index("def run(")])
sys.path.insert(0, ROOT + "/analysis/robust"); from record import record
SY = re.compile(r"^([A-Z]*?)([AEIOU])[₂₃]?$"); N = 10000
def byv(c):
    out = collections.Counter()
    for s, n in c.items():
        m = SY.match(s)
        if m: out[m.group(2)] += n
    return out
res = {}
for name, V in (("Linear A", vocab("lineara")), ("Linear B Knossos", vocab("damos", "KN")), ("Linear B Pylos", vocab("damos", "PY"))):
    obs = byv(pairs(V)); sims = collections.defaultdict(list)
    for _ in range(N):
        s = byv(pairs(pseudo(V)))
        for v in "AEIOU": sims[v].append(s[v])
    S = {v: np.array(sims[v], float) for v in "AEIOU"}; E = {v: S[v].mean() for v in "AEIOU"}
    rest = ("A", "I", "U")
    d_obs = obs["E"] / E["E"] - sum(obs[v] for v in rest) / sum(E[v] for v in rest)
    d_null = S["E"] / E["E"] - sum(S[v] for v in rest) / sum(E[v] for v in rest)
    p_e = float(((d_null >= d_obs).sum() + 1) / (N + 1))
    res.setdefault("e_vs_a_i_u", {})[name] = dict(difference=round(float(d_obs), 2), p=p_e); print(name, "e minus a/i/u ratio", round(float(d_obs), 2), "p", round(p_e, 4))
    res[name] = {v: dict(pairs=obs[v], expected=round(float(np.mean(sims[v])), 2), ratio=round(obs[v] / max(np.mean(sims[v]), 0.05), 2),
                         p=float(((np.array(sims[v]) >= obs[v]).sum() + 1) / (N + 1))) for v in "AEIOU"}
    print(name, {v: (r["pairs"], r["expected"], r["ratio"], round(r["p"], 4)) for v, r in res[name].items()})
json.dump(res, open(ROOT + "/data/final_vowel_suffixes.json", "w"), indent=1)
a = res["Linear A"]
record("vowelposition", "is final e an ending? (added signs by vowel)", "holds" if a["E"]["ratio"] > max(a[v]["ratio"] for v in "AIU") else "weakens",
       "words that are another word plus one final sign, by the vowel of that sign, against pseudo-vocabularies (10,000): " +
       ", ".join(f"{v} {a[v]['pairs']} vs {a[v]['expected']} ({a[v]['ratio']}×)" for v in "AEIOU") +
       f"; Knossos e {res['Linear B Knossos']['E']['ratio']}×, o {res['Linear B Knossos']['O']['ratio']}×", "analysis/robust/rb_final_e.py")
