"""Direction 5 without sign values: do Cretan Hieroglyphic and the Phaistos Disc share Linear A's word structure?
Value-free measures on word types: (1) entropy of the last sign minus middle signs (Greek: endings concentrated);
(2) prefix-pair and suffix-pair excess over position-shuffled vocabularies; (3) share of two-sign words.
Each measure on equal-size random samples of word types from Linear A, Knossos and Pylos Linear B and Cypriot."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, io, contextlib, json, re, random, collections, math
sys.path.insert(0, ROOT + "/analysis")
import numpy as np, aegean
with contextlib.redirect_stdout(io.StringIO()):
    from prefix_lb import pseudo
rng = random.Random(31)
txt = open("/home/claude/work/anchors/texts_CH_appendix.txt").read()
CH = sorted({tuple(m.group(1).split("-")) for line in txt.splitlines() for m in re.finditer(r"(?<![\d-])((?:\d{3})(?:-\d{3})+)(?![\d-])", line)})
D = json.load(open("/home/claude/work/disc_text.json"))
DISC = sorted({tuple(w) for side in D.values() for w in side if len(w) >= 2 and "??" not in w})
def types(corpus, pref=None):
    T = set()
    for d in aegean.load(corpus):
        if pref and not d.id.startswith(pref): continue
        for w in d.words:
            raw = list(w.signs or w.text.split("-"))
            if any(ch in w.text + ''.join(raw) for ch in '[]?⸤⸥'): continue
            s = tuple(x.upper() for x in raw)
            if len(s) >= 2 and all(re.match(r"^[A-Z]+[₂₃]?$|^\*\d+$", x) for x in s): T.add(s)
    return sorted(T)
C = {"Cretan Hieroglyphic": CH, "Phaistos Disc": DISC, "Linear A": types("lineara"), "Linear B Knossos": types("damos", "KN"),
     "Linear B Pylos": types("damos", "PY"), "Cypriot (Greek)": types("cypriot")}
def H(c): n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())
def spread(T):
    T = [w for w in T if len(w) >= 3]
    return H(collections.Counter(w[-1] for w in T)) - H(collections.Counter(x for w in T for x in w[1:-1]))
def affix(T, n=60):
    V = set(T)
    def cnt(V):
        p = sum(1 for w in V if len(w) >= 3 and w[1:] in V); s = sum(1 for w in V if len(w) >= 3 and w[:-1] in V); return p, s
    op, os_ = cnt(V); ep = es = 0
    for _ in range(n):
        p, s = cnt(pseudo(V)); ep += p; es += s
    ep /= n; es /= n
    return (op / ep if ep else float("nan")), (os_ / es if es else float("nan"))
out = {}
for size_name, size in (("CH size", len(CH)), ("Disc size", len(DISC))):
    out[size_name] = {}
    for name, T in C.items():
        if len(T) < size: continue
        runs = [rng.sample(T, size) for _ in range(1 if len(T) == size else 20)]
        sp = [spread(r) for r in runs]; two = [sum(len(w) == 2 for w in r) / len(r) for r in runs]
        af = [affix(r) for r in runs[:5]]
        out[size_name][name] = dict(types=size, last_minus_middle=round(float(np.mean(sp)), 2), two_sign=round(float(np.mean(two)), 2),
                                    prefix_excess=round(float(np.nanmean([a for a, b in af])), 2), suffix_excess=round(float(np.nanmean([b for a, b in af])), 2))
        print(size_name, name, out[size_name][name])
json.dump(out, open(ROOT + "/data/structure_ch_disc.json", "w"), indent=1, ensure_ascii=False)
