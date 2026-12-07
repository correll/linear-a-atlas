"""Which signs swap for each other in minimal pairs more often than their frequency predicts?"""
import json, collections, math, random, statistics
import kober2 as K
from kober import cv
pairs = K.pairs
slot = collections.Counter(); pc = collections.Counter()
for w, a, b in pairs:
    slot[a] += 1; slot[b] += 1; pc[tuple(sorted((a, b)))] += 1
N = len(pairs); T = sum(slot.values())
rows = []
for (a, b), n in pc.items():
    exp = N * 2 * (slot[a] / T) * (slot[b] / T)
    if n >= 3:
        # one-sided Poisson tail
        p = 1 - sum(math.exp(-exp) * exp**k / math.factorial(k) for k in range(n))
        ca, cb = cv(a), cv(b)
        rows.append(dict(a=a, b=b, n=n, expected=round(exp, 2), ratio=round(n / exp, 1), p=round(p, 5),
                         same=("consonant" if ca[0] == cb[0] else "") + ("vowel" if ca[1] == cb[1] else "")))
rows.sort(key=lambda r: r['p'])
for r in rows[:30]: print(r)
sig = [r for r in rows if r['p'] < 0.01]
print(len(sig), 'pairs with p<0.01;', sum(1 for r in sig if r['same']), 'share a consonant or vowel;',
      sum(1 for r in sig if r['same'] == 'vowel'), 'vowel only;', sum(1 for r in sig if 'consonant' in r['same']), 'consonant')
# baseline: share of all sign pairs (of signs in these rows) that share C or V
signs = sorted(slot)
allp = [(x, y) for i, x in enumerate(signs) for y in signs[i+1:]]
base_v = sum(cv(x)[1] == cv(y)[1] for x, y in allp) / len(allp); base_c = sum(cv(x)[0] == cv(y)[0] for x, y in allp) / len(allp)
print(f'baseline: {base_v:.0%} of sign pairs share a vowel, {base_c:.0%} a consonant')
# specific questions
def q(a, b):
    k = tuple(sorted((a, b))); n = pc.get(k, 0)
    exp = N * 2 * (slot[a] / T) * (slot[b] / T) if slot[a] and slot[b] else 0
    return (a, b, n, round(exp, 2))
print('D/T:', [q('DA','TA'), q('DI','TI'), q('DU','TU'), q('DE','TE')])
print('vowel vs J/W-glide:', [q('A','JA'), q('I','JA'), q('U','WA'), q('A','WA'), q('E','JE')])
print('KU/KI (KU-RO, KI-RO):', [q('KU','KI'), q('KU','KA')])
json.dump(dict(rows=rows, base_vowel=base_v, base_consonant=base_c), open('out/swaps.json','w'), indent=1)
