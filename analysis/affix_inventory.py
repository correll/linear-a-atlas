"""Which single signs work as prefixes or suffixes? For every first sign X: how many words X-w have w attested
too; same for last signs (w-X). Each count is compared with position-shuffled pseudo-vocabularies (same method
as prefix_lb.py), with Benjamini-Hochberg over all signs. Linear B Knossos and Pylos as Greek controls."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import collections, json, sys
import numpy as np
sys.path.insert(0, ROOT + "/analysis")
from prefix_lb import vocab, pseudo   # noqa: E402  (prefix_lb runs its own test on import; cheap)

def counts(V):
    pre, suf = collections.Counter(), collections.Counter()
    for w in V:
        if len(w) >= 3:
            if w[1:] in V: pre[w[0]] += 1
            if w[:-1] in V: suf[w[-1]] += 1
    return pre, suf

def bh(rows):
    rows = sorted(rows, key=lambda r: (r["p"], r.get("sign", ""))); m = len(rows); q = 1.0
    for i in range(m - 1, -1, -1):
        q = min(q, rows[i]["p"] * m / (i + 1)); rows[i]["q"] = round(q, 4)
    return rows

def run(V, name, n):
    op, os_ = counts(V); sp, ss = collections.defaultdict(list), collections.defaultdict(list)
    for _ in range(n):
        p, s = counts(pseudo(V))
        for k in set(op) | set(p): sp[k].append(p.get(k, 0))
        for k in set(os_) | set(s): ss[k].append(s.get(k, 0))
    out = {}
    for kind, obs, sims in (("prefix", op, sp), ("suffix", os_, ss)):
        rows = []
        for k, v in obs.items():
            if v < 2: continue
            s = np.array(sims[k] + [0] * (n - len(sims[k])))
            rows.append(dict(sign=k, pairs=v, expected=round(float(s.mean()), 2), ratio=round(v / max(float(s.mean()), 0.1), 2),
                             p=round(float(((s >= v).sum() + 1) / (n + 1)), 4)))
        out[kind] = sorted(bh(rows), key=lambda r: r["p"])
    print(name, len(V))
    for kind in out:
        print(" ", kind, [(r["sign"], r["pairs"], r["expected"], r["p"], r["q"]) for r in out[kind][:8]])
    return dict(corpus=name, vocab=len(V), **out)

if __name__ == "__main__":
    res = [run(vocab("lineara"), "Linear A", 10000), run(vocab("damos", "KN"), "Linear B Knossos", 10000),
           run(vocab("damos", "PY"), "Linear B Pylos", 10000)]
    json.dump(res, open(ROOT + "/data/affix_inventory.json", "w"), indent=1, ensure_ascii=False)
