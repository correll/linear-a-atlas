"""Z351 (key data/z351_key.json): how often is a Linear A word that matches a word at Knossos really a shared name? Measured against
synthetic Linear A words with its sign-to-sign patterns. Run in a scratch copy. Writes data/z351_result.json. 'dry' prints
only the sizes."""
import os, sys, json, re, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; [sys.path.insert(0, ROOT + p) for p in ("/analysis", "/analysis/co")]
import aegean
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD; from anchors import anchors
WIDE = {k.upper(): v for k, v in {**SERIES_GOLD, **GOLD}.items()}; HAND = {k.upper(): v for k, v in GOLD.items()}
src = open(ROOT + "/analysis/co/z265.py").read(); exec(src[src.index("SY = re.compile"):src.index("RULES = list")]); exec(src[src.index("start = collections.Counter"):src.index("def draw")]); N = int(os.environ.get("NSYN", 10000)); r3 = lambda x: round(float(x), 4)
PLACE = {w for w, k in WIDE.items() if k in ("place", "ethnic")}; KN = voc["KN"]
def groups(words):
    """words matching a Knossos word that the key does not call a place: spelled alike, or under one of the four looser rules"""
    c = collections.Counter()
    for s in words:
        F = forms(s)
        if F["exact"][0] in KN: c["exact place" if F["exact"][0] in PLACE else "exact"] += 1
        elif any(f in KN and f not in PLACE for r in F if r != "exact" for f in F[r]): c["looser"] += 1
    return c
AN = {w: (k, s) for w, (k, s) in anchors().items()}; PERS = sorted(w for w, (k, s) in AN.items() if k == "person"); LAs = sorted(LA)
def rule(w):
    s = tuple(w.split("-"))
    if not all(SY.match(x) for x in s): return "looser"   # a sign without a plain value: matched by an editor's judgement, not more strictly than by our rules
    return "exact" if forms(s)["exact"][0] in KN else "looser"
G_ = {w: rule(w) for w in PERS}; kn3 = sorted(w for w in KN if w.count("-") >= 2 and w not in PLACE and w in WIDE); hk = sorted(w for w in HAND if w in KN or w in voc["PY"])
print(len(LAs), "Linear A words of 3+ plain signs;", len(PERS), "person anchors:", collections.Counter(G_.values()), "; Knossos key words of 3+ signs, places left out:", len(kn3), "; hand-key words:", len(hk))
if "dry" in sys.argv: print(sorted(collections.Counter(WIDE.values()).items())); sys.exit()
real = groups(LAs); rng = random.Random(351); key = sorted; start_ = (key(start), [start[x] for x in key(start)]); tr_ = {a: (key(c), [c[x] for x in key(c)]) for a, c in tr.items()}; lens = sorted(lens)
def synth():
    out = set()
    while len(out) < len(LAs):
        n = rng.choice(lens); s = [rng.choices(*start_)[0]]
        while len(s) < n and s[-1] in tr_: s.append(rng.choices(*tr_[s[-1]])[0])
        if len(s) == n and tuple(s) not in LA: out.add(tuple(s))   # real Linear A words that the chain rebuilds are not chance words
    return out
S = [groups(synth()) for _ in range(N)]; person = lambda K, ws: sum(K[w] in ("person", "title") for w in ws) / len(ws); c_, b_ = person(WIDE, kn3), person(HAND, hk)
out = dict(test="Z351", synthetic_corpora=N, linear_a_words=len(LAs), person_share_of_knossos_key_words=r3(c_), person_share_of_hand_key=r3(b_), groups={}, verdict={})
for q in ("exact", "looser", "exact place"):
    O = real[q]; v = np.array([s[q] for s in S]); g_ = 1 - v[v <= O] / O; R = g_ * c_ + (1 - g_) * b_; M = g_ + (1 - g_) * b_
    e = out["groups"][q] = dict(matches=O, by_chance=r3(v.mean()), p=round(float((1 + (v >= O).sum()) / (1 + N)), 5), genuine=r3(g_.mean()), genuine_95=[r3(x) for x in np.percentile(g_, [2.5, 97.5])])
    if q != "exact place": e.update(rate=r3(R.mean()), rate_95=[r3(x) for x in np.percentile(R, [2.5, 97.5])], highest_rate=r3(M.mean()), highest_rate_95=[r3(x) for x in np.percentile(M, [2.5, 97.5])]); out["verdict"][q] = "ASSUMED RATE TOO HIGH" if e["highest_rate_95"][1] < .9 else "ASSUMED RATE NOT EXCLUDED"
alone = lambda K, ws: sum(K[w] == "person" for w in ws) / len(ws); pa_, pb_ = alone(WIDE, kn3), alone(HAND, hk)   # added 16 Dec, no new draws: the same rate with titles of office not counted as persons
out["without_titles"] = dict(person_share_of_knossos_key_words=r3(pa_), person_share_of_hand_key=r3(pb_), **{q: r3(out["groups"][q]["genuine"] * pa_ + (1 - out["groups"][q]["genuine"]) * pb_) for q in ("exact", "looser")}); out["anchors"] = {q: [w for w in PERS if G_[w] == q] for q in ("exact", "looser")}; json.dump(out, open(ROOT + "/data/z351_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, ensure_ascii=False))
