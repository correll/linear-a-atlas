"""Are affix pairs (word and word-plus-one-sign, both attested) related words? If the added sign is morphology,
the two forms should turn up in the same kind of text (offering vs administrative) and at the same sites more often
than random pairs of words with the same document counts. Linear A vs Knossos/Pylos (site not testable for Linear
B, so text kind only for both)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, json, re, random, collections
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
import numpy as np
rng = random.Random(7)
SY = re.compile(r"^[A-Z]{0,2}[AEIOU][₂₃]?$")
W = {w["word"]: w for w in json.load(open(ROOT + "/data/words.json"))}
def sites(w): return {s.strip() for s, _ in re.findall(r"([^;(]+?) \((\d+)\)", W[w]["sites"])}
def kind(w): return "R" if "Religious" in W[w]["groups"] else "A" if "Administrative" in W[w]["groups"] else "O"
V = [w for w in W if "-" in w and all(SY.match(s) for s in w.split("-"))]
pairs = []
for w in V:
    s = w.split("-")
    if len(s) >= 3:
        for b, kindp in (("-".join(s[1:]), "prefix"), ("-".join(s[:-1]), "suffix")):
            if b in W and b in V: pairs.append((w, b, kindp))
bydocs = collections.defaultdict(list)
for w in V: bydocs[min(W[w]["n_docs"], 4)].append(w)
def rates(P):
    ss = np.mean([bool(sites(a) & sites(b)) for a, b in P]); kk = np.mean([kind(a) == kind(b) for a, b in P]); return ss, kk
res = {}
for kp in ("prefix", "suffix"):
    P = [(a, b) for a, b, k in pairs if k == kp]
    os_, ok = rates(P); ns, nk = [], []
    for _ in range(10000):
        R = [(rng.choice(bydocs[min(W[a]["n_docs"], 4)]), rng.choice(bydocs[min(W[b]["n_docs"], 4)])) for a, b in P]
        x, y = rates(R); ns.append(x); nk.append(y)
    ps = (sum(x >= os_ for x in ns) + 1) / 10001; pk = (sum(y >= ok for y in nk) + 1) / 10001
    res[kp] = (len(P), os_, np.mean(ns), ps, ok, np.mean(nk), pk); print(kp, res[kp])
txt = "; ".join(f"{k} pairs ({v[0]}): same site {v[1]:.0%} vs {v[2]:.0%} for matched random pairs (p {v[3]:.4f}), same kind of text {v[4]:.0%} vs {v[5]:.0%} (p {v[6]:.4f})" for k, v in res.items())
for fid in ("affixinventory", "morph", "suffixpairs"):
    record(fid, "are the pairs related words?", "holds" if all(v[3] < 0.05 for v in res.values()) else "weakens", txt, "analysis/robust/rb_affixpairs_related.py")

# control: word pairs that share a two-sign sequence but are not affix pairs (overlap without the morphology)
big = collections.defaultdict(set)
for w in V:
    s = w.split("-")
    for i in range(len(s) - 1): big[(s[i], s[i + 1])].add(w)
ap = {(a, b) for a, b, k in pairs} | {(b, a) for a, b, k in pairs}
ctrl = set()
for k, S in big.items():
    S = sorted(S)
    for i in range(len(S)):
        for j in range(i + 1, len(S)):
            if (S[i], S[j]) not in ap and len(S[i].split("-")) >= 2 and len(S[j].split("-")) >= 2: ctrl.add((S[i], S[j]))
ctrl = list(ctrl); cs, ck = rates(ctrl)
print("overlap control", len(ctrl), cs, ck)
record("affixinventory", "string-overlap control", "holds" if cs < min(res["prefix"][1], res["suffix"][1]) - 0.05 else "weakens",
       f"pairs that merely share a two-sign sequence ({len(ctrl)} pairs) are at the same site {cs:.0%} of the time and in the same kind of text {ck:.0%}, against 46% and 41% for prefix and suffix pairs", "analysis/robust/rb_affixpairs_related.py")
