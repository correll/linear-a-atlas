"""Frequency-stratified control for kober2: permute Linear B values only among signs of similar frequency."""
import json, random, collections, statistics
import kober2 as K
from kober import WORDS
freq = collections.Counter(x for w in WORDS for x in w["word"].split("-"))
signs = sorted(K.vals, key=lambda s: -freq[s])
bins = [signs[i:i+6] for i in range(0, len(signs), 6)]
rnd = random.Random(5)
sel = ("initial", "medial", "final")
c0, v0 = K.score(K.vals, sel)
cs, vs = [], []
for _ in range(20000):
    m = {}
    for b in bins:
        vv = [K.vals[s] for s in b]; rnd.shuffle(vv); m.update(zip(b, vv))
    x, y = K.score(m, sel); cs.append(x); vs.append(y)
pc = (sum(x >= c0 for x in cs)+1)/20001; pv = (sum(x >= v0 for x in vs)+1)/20001
r = dict(same_consonant=c0, rand_c=round(statistics.mean(cs),1), p_c=round(pc,4), same_vowel=v0, rand_v=round(statistics.mean(vs),1), p_v=round(pv,4), bin_size=6)
print("frequency-matched null:", r)
json.dump(r, open('out/kober3.json','w'))
