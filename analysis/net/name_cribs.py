"""Plan P8 Q1 (names as cribs; Ventris, Champollion, Linear Elamite): how far do Linear A words, above all the names
of its lists, recur in the Linear B tablets, under which spelling rules, and do they recur more as names than other
words? Builds on greek_adaptation.py (final vowel -> -o, 13 pairs at Knossos) and the exact-match count.
Rules (Linear A word of 3+ signs, Linear B sound values): exact; last vowel -> o; last vowel -> any other vowel;
+ -jo / + -ja (Greek adjectives and patronymics on a name); initial A- dropped. For each rule and site (KN, PY):
matches against NPERM shuffles of the Linear A sign values (syllabic signs permuted among themselves). Split by the
evidence store's class of the Linear A word (name class at 50%+ vs the rest), and the Linear B kind of the matched
word where the key knows it. Calibration: the same exact-match count for Knossos words (3+ signs, a random sample of
Linear A's size) against Pylos, i.e. how much two archives of one language and administration share.
Writes data/name_cribs.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
K = {**SERIES_GOLD, **GOLD}
NPERM = int(_os.environ.get("NPERM", 2000)); rng = random.Random(int(_os.environ.get("SEED", 29)))
NULLDIR = _os.environ.get("NULLDIR")   # chunked runs: save each chunk's shuffled counts here and pool them with POOL=1
SY = re.compile(r"^([A-Z]*?)([AEIOU])$")
L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
MINLEN = int(_os.environ.get("MINLEN", 3)); SOURCE = _os.environ.get("SOURCE", "corpus")   # robustness: MINLEN=2; SOURCE=sigla (SigLA words)
EXCLUDE = set(_os.environ.get("EXCLUDE", "").split(",")) - {""}                               # robustness: leave out published pairs
LA = {}
if SOURCE == "sigla":
    for r in json.load(open(ROOT + "/data/sigla_words.json"))["objects"].values():
        for w in r.split():
            s = tuple(x.upper().replace("₂", "2").replace("₃", "3") for x in w.split("-"))
            if len(s) >= MINLEN and all(SY.match(x) for x in s): LA[s] = "-".join(s)
else:
    for d in aegean.load("lineara"):
        for w in d.words:
            s = tuple(x.upper() for x in (w.signs or w.text.split("-")))
            if len(s) >= MINLEN and all(SY.match(x) for x in s): LA[s] = "-".join(w.signs or w.text.split("-")).upper()
LA = {s: v for s, v in LA.items() if "-".join(s) not in EXCLUDE}
OUT = _os.environ.get("OUT", "name_cribs")
def klass(s):
    e = L.get("-".join(s), {})
    return "name" if e.get("label") in ("name", "person", "place") and e.get("label_p", 0) >= .5 else "other"
voc = {k: set() for k in ("KN", "PY")}
for d in aegean.load("damos"):
    p = d.id.split()[0]
    if p in voc:
        for w in d.words:
            if not re.search(r"[\[\]?]", w.text): voc[p].add(w.text.upper())
syll = sorted({x for w in LA for x in w})
def cv(x): m = SY.match(x); return m.group(1), m.group(2)
def forms(t):
    j = "-".join(t); c, v = cv(t[-1]); out = {"exact": [j]}
    out["last vowel -> o"] = [] if v == "O" else ["-".join(t[:-1] + (c + "O",))]
    out["last vowel -> other"] = ["-".join(t[:-1] + (c + u,)) for u in "AEIOU" if u != v and u != "O"]
    out["+ -jo / -ja"] = [j + "-JO", j + "-JA"]
    out["initial A- dropped"] = ["-".join(t[1:])] if t[0] == "A" and len(t) >= 4 else []
    return out
RULES = list(forms(("KA", "KA", "KA")).keys())
def count(m, site, split=False):
    c = collections.Counter(); pairs = collections.defaultdict(list)
    for s in LA:
        t = tuple(m[x] for x in s); F = forms(t)
        for r in RULES:
            hit = [f for f in F[r] if f in voc[site]]
            if hit:
                c[r] += 1
                if split: c[(r, klass(s))] += 1; pairs[r].append(("-".join(s), hit[0], K.get(hit[0].lower())))
    return c, pairs
ident = {x: x for x in syll}
res = {}
for site in ("KN", "PY"):
    obs, pairs = count(ident, site, split=True); null = collections.defaultdict(list)
    for _ in range(NPERM):
        p = syll[:]; rng.shuffle(p); c, _ = count(dict(zip(syll, p)), site)
        for r in RULES: null[r].append(c[r])
    if NULLDIR:
        f = _os.path.join(NULLDIR, f"name_cribs_{site}.json"); prev = json.load(open(f)) if _os.path.exists(f) else {}
        if not _os.environ.get("POOL"):
            for r in RULES: prev[r] = prev.get(r, []) + null[r]
            json.dump(prev, open(f, "w"))
        null = {r: prev.get(r, []) or null[r] for r in RULES}
    for r in RULES:
        n = np.array(null[r]); res[f"{site} | {r}"] = dict(observed=obs[r], shuffled_mean=round(float(n.mean()), 2), p=round(float(((n >= obs[r]).sum() + 1) / (len(n) + 1)), 5), shuffles=len(n),
            of_which_names=obs[(r, "name")], of_which_other=obs[(r, "other")], pairs=pairs[r][:40])
        print(site, r, obs[r], round(float(n.mean()), 2), res[f"{site} | {r}"]["p"], "names", obs[(r, "name")], "other", obs[(r, "other")])
nm = sum(klass(s) == "name" for s in LA); res["Linear A words (3+ signs)"] = dict(total=len(LA), name_class=nm, other=len(LA) - nm)
# calibration: two Linear B archives of one administration
KNw = sorted(w for w in voc["KN"] if w.count("-") >= 2 and all(SY.match(x) for x in w.split("-")))
v = [sum(w in voc["PY"] for w in random.Random(i).sample(KNw, len(LA))) / len(LA) for i in range(200)]
res["calibration: Knossos words found exactly at Pylos (sample of Linear A's size)"] = dict(share_mean=round(float(np.mean(v)), 3), p5=round(float(np.percentile(v, 5)), 3), p95=round(float(np.percentile(v, 95)), 3))
res["Linear A words found exactly at Knossos, share"] = round(res["KN | exact"]["observed"] / len(LA), 3)
print(res["Linear A words (3+ signs)"], res["calibration: Knossos words found exactly at Pylos (sample of Linear A's size)"], res["Linear A words found exactly at Knossos, share"])
json.dump(res, open(ROOT + f"/data/{OUT}.json", "w"), indent=1, ensure_ascii=False)
