"""'Commodity ligatures travel; words stay home': compare ligatures with words found on the same number of documents
(strata 3, 4, 5-6, 7+ documents; faces merged), Cochran-Mantel-Haenszel."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, json, collections, re
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
import numpy as np, aegean
from statsmodels.stats.contingency_tables import StratifiedTable
base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
O = {o['id']: o for o in json.load(open(ROOT + '/data/objects.json'))}
lig = collections.defaultdict(set); wrd = collections.defaultdict(set); site = {}
for d in aegean.load('lineara'):
    o = O.get(d.id, {}); s = o.get('site')
    if not s or o.get('group') != 'Administrative clay': continue
    b = base(d.id); site[b] = s
    for t in d.tokens:
        if t.kind.value == 'logogram' and '+' in t.text and '[' not in t.text and '?' not in t.text: lig[t.text].add(b)
        elif t.kind.value == 'word' and '-' in t.text and '*' not in t.text and '[' not in t.text: wrd[t.text].add(b)
def stratum(n): return 3 if n == 3 else 4 if n == 4 else 5 if n <= 6 else 7
T = collections.defaultdict(lambda: np.zeros((2, 2)))
for kind, D in ((0, lig), (1, wrd)):
    for x, v in D.items():
        if len(v) < 3: continue
        multi = len({site[i] for i in v}) >= 2
        T[stratum(len(v))][kind, 0 if multi else 1] += 1
for k, t in sorted(T.items()): print(k, t.tolist())
tabs = [t for t in T.values() if (t.sum(0) > 0).all() and (t.sum(1) > 0).all()]
st = StratifiedTable(tabs); p = st.test_null_odds().pvalue
record("ligaturesites", "same number of documents", "holds" if p < 0.05 else "weakens",
       f"comparing ligatures with words on the same number of tablets (faces merged; strata 3, 4, 5–6, 7+): pooled odds ratio {st.oddsratio_pooled:.1f} for being at 2+ sites (Mantel-Haenszel p {p:.3f})", "analysis/robust/rb_ligatures.py")
