"""Do two-sign words reappear as the start or as the end of longer words? Enrichment over random two-sign
pairs (first and second signs re-paired). Linear A vs Linear B (Knossos, Pylos) and Cypriot."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import random
import numpy as np
exec(open(ROOT + '/analysis/vowel_harmony.py').read().split("rng = random")[0])
def test(W, name):
    W = set(W); two = [w for w in W if len(w) == 2]; longer = [w for w in W if len(w) >= 3]
    starts = {w[:2] for w in longer}; ends = {w[-2:] for w in longer}
    os_, oe = np.mean([w in starts for w in two]), np.mean([w in ends for w in two])
    rng = random.Random(1); f = [w[0] for w in two]; s = [w[1] for w in two]; ns = []; ne = []
    for _ in range(500):
        rng.shuffle(s); P = list(zip(f, s)); ns.append(np.mean([p in starts for p in P])); ne.append(np.mean([p in ends for p in P]))
    print(name, len(two), 'start', round(os_ / np.mean(ns), 2), 'end', round(oe / np.mean(ne), 2))
test(words('lineara'), 'Linear A'); test(words('damos', lambda i: i.startswith('KN')), 'Knossos'); test(words('damos', lambda i: i.startswith('PY')), 'Pylos'); test(words('cypriot'), 'Cypriot')
