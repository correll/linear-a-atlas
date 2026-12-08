"""Inside list entries of two words before a quantity ('X Y 5'), which position holds the recurring word?
On a tablet, a word that recurs in several entries is a classifier (title, ethnic, kind, 'older', 'boys');
the other word varies (a name). Count, for two-word entries, whether the recurring word comes first or second.
Linear A (all documents) vs Linear B (Knossos + Pylos), where Greek puts most qualifiers after the name
('X ka-ke-u' smith, 'ko-wo me-zo-e' older boys). Null for the share: entries' word order flipped at random
(10,000 draws) is 50%; the test is binomial plus a tablet-level check. Writes data/entry_order.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, collections, random
import numpy as np, aegean
from scipy.stats import binomtest
def entries(corpus, keep):
    out = []
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]
        E = []
        for i in range(len(T) - 2):
            a, b, c = T[i], T[i + 1], T[i + 2]
            prev = T[i - 1].kind.value if i > 0 else "start"
            if a.kind.value == b.kind.value == "word" and prev != "word" and (c.kind.value == "numeral" or (c.kind.value == "logogram" and i + 3 < len(T) and T[i + 3].kind.value == "numeral")):
                if all("-" in x.text and not any(ch in x.text for ch in "[]?") for x in (a, b)): E.append((a.text, b.text))
        if len(E) >= 2: out.append((d.id, E))
    return out
def tally(docs):
    first = second = 0; per_doc = []
    for i, E in docs:
        c = collections.Counter(w for e in E for w in e)
        f = sum(1 for a, b in E if c[a] >= 2 and c[b] < 2); s = sum(1 for a, b in E if c[b] >= 2 and c[a] < 2)
        first += f; second += s
        if f + s: per_doc.append(f > s if f != s else None)
    per = [x for x in per_doc if x is not None]
    return dict(tablets=len(docs), entries=sum(len(E) for _, E in docs), recurring_first=first, recurring_second=second,
                p_binomial=round(float(binomtest(first, first + second).pvalue), 5) if first + second else None,
                tablets_first=sum(per), tablets_second=len(per) - sum(per),
                p_tablets=round(float(binomtest(sum(per), len(per)).pvalue), 5) if per else None)
out = {"Linear A": tally(entries("lineara", lambda i: True)), "Linear B Knossos": tally(entries("damos", lambda i: i[:2] == "KN")),
       "Linear B Pylos": tally(entries("damos", lambda i: i[:2] == "PY"))}
for k, v in out.items(): print(k, v)
ex = entries("lineara", lambda i: True)
out["linear_a_examples"] = [(i, E) for i, E in ex][:25]
print(out["linear_a_examples"][:12])
json.dump(out, open(ROOT + "/data/entry_order.json", "w"), indent=1, ensure_ascii=False)
