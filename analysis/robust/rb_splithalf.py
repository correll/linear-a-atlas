"""Split-half replication for word-structure findings: documents are split at random into two halves (20 times,
faces of a tablet kept together); each statistic is computed on each half. Reports how often both halves show
the effect in the stated direction.
- vowelposition: e/o share in last syllable / first syllable > 1.7 (Knossos value)
- endingspread: entropy(last) - entropy(middle) > -0.4 bits (Greek is about -0.9)
- kober (final): final-sign pairs share a consonant more often than with values permuted in frequency bins
- nameendings: persons in 'word 1' lists end in -RE/-RU more often than other words"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, random, re, collections, math
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
import numpy as np, aegean
base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
SY = re.compile(r"^[A-Z]{0,2}[AEIOU][₂₃]?$")
docs = list(aegean.load("lineara"))
groups = collections.defaultdict(list)
for d in docs: groups[base(d.id)].append(d)
keys = sorted(groups)
def vocab(ds):
    V = set()
    for d in ds:
        for w in d.words:
            raw = list(w.signs or w.text.split('-'))
            if any(ch in w.text + ''.join(raw) for ch in '[]?⸤⸥'): continue
            s = tuple(x.upper() for x in raw)
            if len(s) >= 2 and all(SY.match(x) for x in s): V.add(s)
    return V
def vow(s): return s.rstrip("₂₃")[-1]
def cons(s): m = re.match(r"^([A-Z]*?)[AEIOU]$", s.rstrip("₂₃")); return m.group(1) or "Ø"
def vpos(V):
    W = [w for w in V if len(w) >= 3]
    f = sum(vow(w[0]) in "EO" for w in W) / len(W); l = sum(vow(w[-1]) in "EO" for w in W) / len(W); return l / max(f, 1e-9)
def H(c): n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())
def espread(V):
    W = [w for w in V if len(w) >= 3]
    return H(collections.Counter(w[-1] for w in W)) - H(collections.Counter(x for w in W for x in w[1:-1]))
def kober(V, rng):
    by = collections.defaultdict(set)
    for w in V: by[w[:-1]].add(w[-1])
    P = [(a, b) for L in by.values() for a in L for b in L if a < b]
    if not P: return 0, 0
    obs = sum(cons(a) == cons(b) for a, b in P)
    freq = collections.Counter(s for w in V for s in w); order = sorted(freq, key=lambda s: -freq[s]); bins = [order[i:i + 6] for i in range(0, len(order), 6)]
    null = []
    for _ in range(200):
        m = {}
        for b in bins:
            vv = [cons(s) for s in b]; rng.shuffle(vv); m.update(zip(b, vv))
        null.append(sum(m[a] == m[b] for a, b in P))
    return obs, float(np.mean(null))
def names(ds, V):
    nm = set()
    for d in ds:
        toks = [t for t in d.tokens if t.kind.value != "separator"]; seq = []
        for i, t in enumerate(toks[:-1]):
            if t.kind.value == "word" and "-" in t.text and toks[i + 1].kind.value == "numeral" and toks[i + 1].text == "1" and not (i + 2 < len(toks) and toks[i + 2].kind.value == "logogram" and len(toks[i + 2].text) <= 2):
                seq.append(tuple(t.text.split("-")))
        if len(seq) >= 3: nm |= set(seq)
    N = [w for w in V if w in nm]; O = [w for w in V if w not in nm]
    if not N: return None
    hit = lambda w: w[-1] in ("RE", "RU")
    return sum(map(hit, N)) / len(N), sum(map(hit, O)) / len(O)
res = collections.defaultdict(list)
for rep in range(20):
    rng = random.Random(rep); k = keys[:]; rng.shuffle(k)
    halves = [k[:len(k) // 2], k[len(k) // 2:]]
    for h in halves:
        ds = [d for kk in h for d in groups[kk]]; V = vocab(ds)
        res["vowelposition"].append(vpos(V) > 1.7)
        res["endingspread"].append(espread(V) > -0.4)
        o, e = kober(V, rng); res["kober"].append(o > e)
        n = names(ds, V); res["nameendings"].append(n is not None and n[0] > n[1])
for fid, L in res.items():
    both = sum(L[i] and L[i + 1] for i in range(0, len(L), 2))
    print(fid, both, "of 20")
    record(fid, "split-half replication", "holds" if both >= 16 else "weakens",
           f"documents split at random into two halves 20 times (tablet faces kept together): the effect shows in both halves {both} times of 20", "analysis/robust/rb_splithalf.py")
