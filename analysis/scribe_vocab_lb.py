"""Linear B control for same-hand vocabulary sharing: Knossos hands sampled to match the Haghia Triada
per-hand tablet counts. Compare same-hand vs different-hand share of tablet pairs with a word in common."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import aegean, random, itertools, numpy as np, collections, json
rng = random.Random(4)
O = [o for o in json.load(open(ROOT + '/data/objects.json')) if o.get('site') == 'Haghia Triada' and o.get('scribe') and o.get('group') == 'Administrative clay']
la = [(o['scribe'], {x for x in (o.get('words') or '').split() if '-' in x and '*' not in x}) for o in O]; la = [t for t in la if t[1]]
lac = sorted(collections.Counter(s for s, _ in la).values(), reverse=True)
def stat(T):
    labels = [s for s, _ in T]; sets = [w for _, w in T]; pairs = list(itertools.combinations(range(len(T)), 2))
    share = np.array([len(sets[i] & sets[j]) > 0 for i, j in pairs]); same = np.array([labels[i] == labels[j] for i, j in pairs])
    return float(share[same].mean()), float(share[~same].mean())
by = collections.defaultdict(list)
for d in aegean.load('damos'):
    if d.id.startswith('KN') and d.meta.scribe:
        w = {x.text for x in d.words if '-' in x.text and '[' not in x.text and ']' not in x.text}
        if w: by[d.meta.scribe].append(w)
res = []
for _ in range(200):
    T = []; used = set()
    for k in lac:
        h = rng.choice([h for h, v in by.items() if len(v) >= k and h not in used]); used.add(h)
        T += [(h, w) for w in rng.sample(by[h], k)]
    res.append(stat(T))
r = np.array(res); d = r[:, 0] - r[:, 1]
out = dict(la_same=round(stat(la)[0], 3), la_diff=round(stat(la)[1], 3), la_excess=round(stat(la)[0] - stat(la)[1], 3),
           lb_same=round(float(r[:, 0].mean()), 3), lb_diff=round(float(r[:, 1].mean()), 3), lb_excess=round(float(d.mean()), 3),
           lb_excess_5_95=[round(float(x), 3) for x in np.percentile(d, [5, 95])], per_hand_counts=lac)
print(out)
json.dump(out, open(ROOT + '/data/scribe_vocab_lb.json', 'w'), indent=1)
