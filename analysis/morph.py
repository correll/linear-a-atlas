"""Find affixes: a sign s is a suffix candidate if many attested words W also occur as W-s.
Control: expected count of such pairs if the extra sign were drawn by sign frequency."""
import json, collections, random, statistics
W = json.load(open('out/words.json'))
words = {w['word'] for w in W}
sw = {w: w.split('-') for w in words}
freq = collections.Counter(x for s in sw.values() for x in s)
tot = sum(freq.values())
suf = collections.defaultdict(list); pre = collections.defaultdict(list)
for w, s in sw.items():
    if len(s) >= 3:
        base = '-'.join(s[:-1])
        if base in words: suf[s[-1]].append((base, w))
        base2 = '-'.join(s[1:])
        if base2 in words: pre[s[0]].append((base2, w))
# expected: for each word of length>=2, probability that W-x exists for a specific x ~ estimated by shuffling
def expected(kind, trials=300, seed=1):
    rnd = random.Random(seed); signs = list(freq.elements()); res = collections.defaultdict(list)
    bases = [w for w, s in sw.items() if len(s) >= 2]
    for _ in range(trials):
        # scramble: replace the actual extra sign of every 3+ word by a random sign, count how often a base+random exists
        c = collections.Counter()
        for w, s in sw.items():
            if len(s) < 3: continue
            x = rnd.choice(signs)
            cand = '-'.join(s[:-1] + [x]) if kind == 'suf' else '-'.join([x] + s[1:])
            base = '-'.join(s[:-1]) if kind == 'suf' else '-'.join(s[1:])
            if base in words and cand in words: c[x] += 1
        for x in freq: res[x].append(c[x])
    return {x: statistics.mean(v) for x, v in res.items()}
es, ep = expected('suf'), expected('pre')
rows = []
for kind, d, e in (('suffix', suf, es), ('prefix', pre, ep)):
    for x, pairs in d.items():
        n = len(pairs)
        if n >= 3:
            rows.append(dict(kind=kind, sign=x, pairs=n, expected=round(e.get(x, 0), 2), examples=['%s / %s' % p for p in pairs[:4]]))
rows.sort(key=lambda r: (r['kind'], -r['pairs']))
for r in rows: print(r)
json.dump(rows, open('out/morph.json','w'), ensure_ascii=False, indent=1)
