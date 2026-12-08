"""'Religious texts favour words that begin with I- or JA-': offering-text words are longer, so compare within word
lengths (Cochran-Mantel-Haenszel over length strata), word types from data/words.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, json, collections
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
import numpy as np
from statsmodels.stats.contingency_tables import StratifiedTable
W = json.load(open(ROOT + "/data/words.json"))
tabs = collections.defaultdict(lambda: np.zeros((2, 2)))
for w in W:
    s = w["word"].split("-")
    if len(s) < 2 or "*" in w["word"]: continue
    vot = "Religious" in w["groups"]; adm = "Administrative" in w["groups"]
    if vot == adm: continue
    hit = s[0] in ("I", "JA", "U")
    L = min(len(s), 5)
    tabs[L][0 if vot else 1, 0 if hit else 1] += 1
for L, t in sorted(tabs.items()): print(L, t.tolist())
st = StratifiedTable([t for t in tabs.values() if (t.sum(0) > 0).all() and (t.sum(1) > 0).all()])
p = st.test_null_odds().pvalue; orr = st.oddsratio_pooled
record("votiveinitials", "same word length", "holds" if p < 0.01 else "weakens",
       f"comparing words of the same length (2, 3, 4, 5+ signs; word types, not families): pooled odds ratio {orr:.1f} for an I-/JA-/U- start in offering texts (Mantel-Haenszel p {p:.2g})", "analysis/robust/rb_votive_length.py")
