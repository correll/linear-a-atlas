"""P31 Z40 (pre-registered 14:33Z; brute force, Linear A internal): are words used once (hapaxes) often two recurring
words written together? For every clean hapax of 4+ signs, enumerate every split into 2 or 3 parts of 2+ signs each;
a hapax 'decomposes' if some split has every part a recurring word (2+ documents). Null: the same for random sign
strings with each hapax's length, signs drawn from the corpus sign frequencies (1,000 draws of the whole set), and for
hapaxes with their own signs shuffled (1,000). Writes data/z40_hapax_splits.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, random
import aegean
clean = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
docs = collections.defaultdict(set)
for d in aegean.load("lineara"):
    for t in d.tokens:
        if t.kind.value == "word" and clean(t.text): docs[t.text].add(d.id)
rec = {w for w in docs if len(docs[w]) >= 2}; recs = {tuple(w.split("-")) for w in rec}
hap = [w.split("-") for w in docs if len(docs[w]) == 1 and w.count("-") >= 3]
def splits(s):
    n = len(s); out = []
    for i in range(2, n - 1):
        if n - i >= 2: out.append([s[:i], s[i:]])
        for j in range(i + 2, n - 1):
            if n - j >= 2: out.append([s[:i], s[i:j], s[j:]])
    return out
def dec(s): return [sp for sp in splits(s) if all(tuple(p) in recs for p in sp)]
found = {"-".join(s): ["  +  ".join("-".join(p) for p in sp) for sp in dec(s)] for s in hap}; found = {k: v for k, v in found.items() if v}
obs = len(found)
signs = collections.Counter(x for w in docs for x in w.split("-")); pool = list(signs.elements()); rng = random.Random(40)
nr, ns = [], []
for _ in range(1000):
    nr.append(sum(bool(dec([rng.choice(pool) for _ in s])) for s in hap))
    ns.append(sum(bool(dec(rng.sample(s, len(s)))) for s in hap))
out = dict(hapaxes_4plus=len(hap), recurring_words=len(rec), decompose=obs, null_random_mean=round(sum(nr) / len(nr), 2), p_random=round((1 + sum(x >= obs for x in nr)) / 1001, 4),
           null_shuffled_mean=round(sum(ns) / len(ns), 2), p_shuffled=round((1 + sum(x >= obs for x in ns)) / 1001, 4), splits=found)
json.dump(out, open(ROOT + "/data/z40_hapax_splits.json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in out.items() if k != "splits"}); print(list(found.items())[:25])

# ---- Z41 (pre-registered 14:35Z after Z40): a hapax of 3+ signs that is a recurring word (2+ signs) plus ONE sign at the
# front or the back. Count, null as above (random strings, shuffled signs; 1,000 each); and which added signs recur.
hap3 = [w.split("-") for w in docs if len(docs[w]) == 1 and w.count("-") >= 2]
def aff(s): return [("front", s[0], "-".join(s[1:])) for _ in [0] if tuple(s[1:]) in recs] + [("back", s[-1], "-".join(s[:-1])) for _ in [0] if tuple(s[:-1]) in recs]
F = {"-".join(s): aff(s) for s in hap3}; F = {k: v for k, v in F.items() if v}
o2 = len(F); r2, s2 = [], []
for _ in range(1000):
    r2.append(sum(bool(aff([rng.choice(pool) for _ in s])) for s in hap3)); s2.append(sum(bool(aff(rng.sample(s, len(s)))) for s in hap3))
signs_added = collections.Counter((a[0], a[1]) for v in F.values() for a in v)
z41 = dict(hapaxes_3plus=len(hap3), affixed=o2, null_random_mean=round(sum(r2) / 1000, 2), p_random=round((1 + sum(x >= o2 for x in r2)) / 1001, 4),
           null_shuffled_mean=round(sum(s2) / 1000, 2), p_shuffled=round((1 + sum(x >= o2 for x in s2)) / 1001, 4),
           added_signs=[(f"{p}:{x}", n) for (p, x), n in signs_added.most_common(15)], words=F)
out["Z41"] = z41; json.dump(out, open(ROOT + "/data/z40_hapax_splits.json", "w"), indent=1, ensure_ascii=False)
print("Z41", {k: v for k, v in z41.items() if k != "words"}); print(list(F.items())[:30])
