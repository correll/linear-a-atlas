"""Minimal pairs: same-length Linear A words differing in exactly one sign.
Test: do the two differing signs share a Linear B consonant or vowel more often than when
Linear B values are randomly reassigned among the signs (value-permutation null)?"""
import json, random, collections, statistics
from kober import WORDS, cv
words = [w["word"].split("-") for w in WORDS]
words = [s for s in words if len(s) >= 2 and all(cv(x) for x in s)]
by_len = collections.defaultdict(list)
for s in words: by_len[len(s)].append(s)
pairs = []
for L, ws in by_len.items():
    idx = collections.defaultdict(list)
    for s in ws:
        for i in range(L):
            idx[(i, tuple(s[:i]), tuple(s[i+1:]))].append(s[i])
    for (i, pre, post), sl in idx.items():
        sl = sorted(set(sl))
        for a in range(len(sl)):
            for b in range(a+1, len(sl)):
                where = "initial" if i == 0 else "final" if i == L-1 else "medial"
                pairs.append((where, sl[a], sl[b]))
signs = sorted({x for _, a, b in pairs for x in (a, b)})
vals = {s: cv(s) for s in signs}
def score(vmap, sel):
    c = sum(vmap[a][0] == vmap[b][0] for w, a, b in pairs if w in sel)
    v = sum(vmap[a][1] == vmap[b][1] for w, a, b in pairs if w in sel)
    return c, v
rnd = random.Random(3)
res = {}
for sel in (("initial",), ("medial",), ("final",), ("initial", "medial", "final")):
    n = sum(w in sel for w, _, _ in pairs)
    c, v = score(vals, sel)
    cs, vs = [], []
    keys = list(vals); vv = list(vals.values())
    for _ in range(20000):
        rnd.shuffle(vv); m = dict(zip(keys, vv))
        x, y = score(m, sel); cs.append(x); vs.append(y)
    pc = (sum(x >= c for x in cs)+1)/20001; pv = (sum(x >= v for x in vs)+1)/20001
    name = "+".join(sel) if len(sel) == 1 else "all"
    res[name] = dict(pairs=n, same_consonant=c, rand_c=round(statistics.mean(cs),1), p_c=round(pc,4), same_vowel=v, rand_v=round(statistics.mean(vs),1), p_v=round(pv,4))
    print(name, res[name])
# which consonant series hold together? count same-consonant alternations by series
ser = collections.Counter(vals[a][0] or 'vowel' for w,a,b in pairs if vals[a][0]==vals[b][0])
vow = collections.Counter(vals[a][1] for w,a,b in pairs if vals[a][1]==vals[b][1])
print('same-consonant alternations by series', ser.most_common()); print('same-vowel by vowel', vow.most_common())
json.dump(dict(results=res, consonant_series=ser.most_common(), vowels=vow.most_common(), n_pairs=len(pairs)), open('out/kober2.json','w'), indent=1)
