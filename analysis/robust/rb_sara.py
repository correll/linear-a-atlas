"""'SA-RA₂ opens two fixed bundles of goods': commodities listed after SA-RA₂, in order. Ordered pairs that fit
one of the two sequences GRA-OLE-NI-VIN or CYP-NI-VIN-OLE, counted with tablet faces merged (each tablet once),
against the same commodities put in random order on each tablet."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, re, random, collections, itertools
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
import aegean
rng = random.Random(4)
base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
fam = lambda t: "GRA" if t.startswith("GRA") else "OLE" if t.startswith("OLE") else "NI" if t == "NI" else "VIN" if t.startswith("VIN") else "CYP" if t.startswith("CYP") else None
SEQ = [["GRA", "OLE", "NI", "VIN"], ["CYP", "NI", "VIN", "OLE"]]
def fits(a, b):
    return any(a in s and b in s and s.index(a) < s.index(b) for s in SEQ)
per = collections.defaultdict(list)
for d in aegean.load("lineara"):
    toks = [t for t in d.tokens if t.kind.value != "separator"]
    for i, t in enumerate(toks):
        if t.kind.value == "word" and t.text == "SA-RA₂":
            L = []
            for u in toks[i + 1:]:
                if u.kind.value == "word": break
                if u.kind.value == "logogram" and fam(u.text) and fam(u.text) not in L: L.append(fam(u.text))
            if len(L) >= 2: per[base(d.id)].append(L)
def score(lists):
    ok = tot = 0
    for L in lists:
        for a, b in itertools.combinations(L, 2): ok += fits(a, b); tot += 1
    return ok, tot
# one list per tablet (the longest), faces merged
lists = [max(v, key=len) for v in per.values()]
ok, tot = score(lists)
null = []
for _ in range(10000):
    null.append(score([rng.sample(L, len(L)) for L in lists])[0])
p = (sum(x >= ok for x in null) + 1) / 10001
print(len(lists), ok, tot, sum(null) / len(null), p)
record("sara", "faces merged, against random order", "holds" if p < 0.01 else "weakens",
       f"{len(lists)} tablets (faces merged, one SA-RA₂ list each): {ok} of {tot} ordered pairs fit one of the two sequences, {sum(null)/len(null):.1f} expected if each tablet's goods were in random order (p {p:.4f})", "analysis/robust/rb_sara.py")

# cross-check: the order of each pair is learned from the other tablets only
def learn(others):
    c = collections.Counter()
    for L in others:
        for a, b in itertools.combinations(L, 2): c[(a, b)] += 1
    return c
agree = n = 0
for i, L in enumerate(lists):
    c = learn(lists[:i] + lists[i + 1:])
    for a, b in itertools.combinations(L, 2):
        if c[(a, b)] != c[(b, a)]:
            n += 1; agree += c[(a, b)] > c[(b, a)]
from scipy.stats import binomtest
pb = binomtest(agree, n, 0.5, alternative="greater").pvalue
print("held-out", agree, n, pb)
record("sara", "order learned from the other tablets", "holds" if pb < 0.01 else "weakens",
       f"with each pair's order learned from the other tablets only, {agree} of {n} pairs on the held-out tablet follow it (binomial p {pb:.2g}); the order is not read off the tablet being scored", "analysis/robust/rb_sara.py")
