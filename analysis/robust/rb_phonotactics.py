"""'Linear A sounds most like the names at Knossos': Jensen-Shannon distance between sign distributions of equal-size
word lists. Robustness: (a) drop from Knossos and Pylos every word also written in Linear A; (b) compare with
Knossos person-name lists only vs Pylos person-name lists only (words before VIR/MUL)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, io, contextlib, random, collections, math, re
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
with contextlib.redirect_stdout(io.StringIO()):
    from prefix_lb import vocab
import aegean, numpy as np
def js(a, b):
    k = set(a) | set(b); A = sum(a.values()); B = sum(b.values()); d = 0
    for x in k:
        p = a.get(x, 0) / A; q = b.get(x, 0) / B; m = (p + q) / 2
        if p: d += 0.5 * p * math.log2(p / m)
        if q: d += 0.5 * q * math.log2(q / m)
    return math.sqrt(d)
def dist(Wa, Wb, n, reps=300):
    rng = random.Random(1); out = []
    for _ in range(reps):
        a = collections.Counter(s for w in rng.sample(Wa, n) for s in w); b = collections.Counter(s for w in rng.sample(Wb, n) for s in w)
        out.append(js(a, b))
    return np.array(out)
LA = sorted(vocab("lineara")); KN = sorted(vocab("damos", "KN")); PY = sorted(vocab("damos", "PY"))
LAs = set(LA)
KN2 = [w for w in KN if w not in LAs]; PY2 = [w for w in PY if w not in LAs]
n = min(len(LA), len(KN2), len(PY2), 700)
dk, dp = dist(LA, KN2, n), dist(LA, PY2, n)
win = float((dk < dp).mean())
print(len(KN) - len(KN2), len(PY) - len(PY2), dk.mean(), dp.mean(), win)
record("phonotactics", "shared words removed", "holds" if win > 0.95 else "weakens",
       f"with every word also written in Linear A removed from both Linear B lists ({len(KN)-len(KN2)} at Knossos, {len(PY)-len(PY2)} at Pylos): distance to Knossos {dk.mean():.3f}, to Pylos {dp.mean():.3f}; Knossos closer in {round(win*300)} of 300 samples", "analysis/robust/rb_phonotactics.py")
def names(pref):
    N = set()
    for d in aegean.load("damos"):
        if not d.id.startswith(pref): continue
        toks = [t for t in d.tokens if t.kind.value != "separator"]
        for i, t in enumerate(toks[:-1]):
            if t.kind.value == "word" and toks[i + 1].kind.value == "logogram" and toks[i + 1].text.split("+")[0] in ("VIR", "MUL"):
                s = tuple(x.upper() for x in t.text.split("-"))
                if len(s) >= 2 and all(re.match(r"^[A-Z]+[₂₃]?$", x) for x in s): N.add(s)
    return sorted(N)
NK, NP = names("KN"), names("PY"); m = min(len(NK), len(NP), 200)
dk2, dp2 = dist(LA, NK, m), dist(LA, NP, m); win2 = float((dk2 < dp2).mean())
print(len(NK), len(NP), dk2.mean(), dp2.mean(), win2)
record("phonotactics", "person names only", "holds" if win2 > 0.9 else "weakens",
       f"against Linear B words written before VIR/MUL (people) only, {m}-word samples: Knossos {dk2.mean():.3f}, Pylos {dp2.mean():.3f}; Knossos closer in {round(win2*300)} of 300", "analysis/robust/rb_phonotactics.py")
