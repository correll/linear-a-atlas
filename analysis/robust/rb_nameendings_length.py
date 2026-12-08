"""Name endings within word lengths: persons in 'word 1' lists vs other words, -RE/-RU endings, stratified by word
length (2, 3, 4+ signs), Cochran-Mantel-Haenszel."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, collections, importlib.util, io, contextlib
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
import numpy as np
from statsmodels.stats.contingency_tables import StratifiedTable
with contextlib.redirect_stdout(io.StringIO()):
    spec = importlib.util.spec_from_file_location("ne", ROOT + "/analysis/name_endings.py"); ne = importlib.util.module_from_spec(spec); spec.loader.exec_module(ne)
nA, tA = ne.lists("lineara"); VA = ne.vocab("lineara"); drop = {"PA-JA-RE", "DI-DE-RU"}
T = collections.defaultdict(lambda: np.zeros((2, 2)))
for w in VA:
    if w in drop: continue
    L = min(w.count("-") + 1, 4)
    T[L][0 if w in nA else 1, 0 if w.split("-")[-1] in ("RE", "RU") else 1] += 1
for k, t in sorted(T.items()): print(k, t.tolist())
st = StratifiedTable([t for t in T.values() if (t.sum(0) > 0).all() and (t.sum(1) > 0).all()])
p = st.test_null_odds().pvalue
record("nameendings", "same word length", "holds" if p < 0.05 else "weakens",
       f"within word lengths (2, 3, 4+ signs): pooled odds ratio {st.oddsratio_pooled:.1f} for a person to end in -RE/-RU (Mantel-Haenszel p {p:.4f})", "analysis/robust/rb_nameendings_length.py")
