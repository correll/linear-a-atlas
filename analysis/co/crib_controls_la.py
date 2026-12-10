"""Plan P23 R33 (pre-registered 06:36Z): compare the 27 name-crib persons with stem-matched controls (Linear A words
whose stem - all but the last sign - is also a Linear B stem, same length stratum, not themselves cribs, and - like the anchors - found on the administrative documents of
data/story_genres_la.json; ADMONLY=0 drops that last condition, which a first run lacked and which inflated the difference) on the two
Linear B-calibrated cues: final-sign sibling (R26) and recurring with varying numbers (R13). Two-sided, 10,000 draws
of matched controls. Prediction: neither differs (both p > 0.05). Writes data/crib_controls_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from corpus_corrections import load_lineara
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def stem(w): return tuple(w.upper().split("-")[:-1])
def L(w): return min(len(w.split("-")), 4)
lbst = set()
for d in aegean.load("damos"):
    if d.id[:2] in ("KN", "PY"):
        for t in d.tokens:
            if t.kind.value == "word" and clean(t.text): lbst.add(stem(t.text))
V = collections.defaultdict(set); LA = set(); ADM = set()
GLA = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]   # anchors exist only on these documents
for d in load_lineara():
    T = [x for x in d.tokens if x.kind.value != "separator"]
    for i, x in enumerate(T):
        if x.kind.value != "word" or not clean(x.text): continue
        LA.add(x.text); (ADM.add(x.text) if d.id in GLA else None); a = T[i + 1] if i + 1 < len(T) else None; b = T[i + 2] if i + 2 < len(T) else None
        v = a.text if a is not None and a.kind.value == "numeral" else b.text if (a is not None and a.kind.value == "logogram" and b is not None and b.kind.value == "numeral") else None
        if v: V[x.text].add(v)
sc = collections.Counter(stem(w) for w in LA)
cue = {"sibling": lambda w: sc[stem(w)] > 1, "recurs_varying": lambda w: len(V[w]) > 1}
anc = json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"]
P = [w for w, c in anc.items() if c == "person" and w in LA]
pool = collections.defaultdict(list)
for w in LA:
    if stem(w) in lbst and w not in anc and (w in ADM or not _os.environ.get("ADMONLY", "1") == "1"): pool[L(w)].append(w)
need = collections.Counter(L(w) for w in P); rng = random.Random(33); out = {"crib_persons": len(P), "controls_per_length": {str(k): len(v) for k, v in pool.items()}}
for name, f in cue.items():
    obs = sum(f(w) for w in P); sims = []
    for _ in range(10000): sims.append(sum(f(x) for l, n in need.items() for x in rng.choices(pool[l], k=n)))   # with replacement: some strata are small
    m = sum(sims) / len(sims); dev = abs(obs - m)
    out[name] = dict(crib_persons=obs, control_mean=round(m, 2), p_two_sided=round((sum(abs(s - m) >= dev for s in sims) + 1) / 10001, 4))
    print(name, out[name])
json.dump(out, open(ROOT + "/data/crib_controls_la.json", "w"), indent=1)
