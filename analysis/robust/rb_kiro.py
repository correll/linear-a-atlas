"""KI-RO within tablets: on Haghia Triada tablets that have KI-RO, are entries after KI-RO (up to the next KU-RO)
more often exactly 1 than entries before KI-RO on the same tablets? Compares like with like (same scribe, same tablet)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, re
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
import aegean
from scipy.stats import fisher_exact
after = [0, 0]; before = [0, 0]; tabs = []
for d in aegean.load("lineara"):
    toks = [t for t in d.tokens if t.kind.value != "separator"]
    if not any(t.text == "KI-RO" for t in toks): continue
    state = "before"; prev = None; got = False
    for t in toks:
        if t.kind.value == "word":
            if t.text == "KI-RO": state = "after"; prev = t.text; continue
            if t.text in ("KU-RO", "PO-TO-KU-RO"): state = "done" if state == "after" else state
            prev = t.text
        elif t.kind.value == "numeral" and re.fullmatch(r"\d+", t.text) and prev not in ("KU-RO", "PO-TO-KU-RO", "KI-RO"):
            if state == "after": after[0] += t.text == "1"; after[1] += 1; got = True
            elif state == "before": before[0] += t.text == "1"; before[1] += 1
    if got: tabs.append(d.id)
p = fisher_exact([[after[0], after[1] - after[0]], [before[0], before[1] - before[0]]])[1]
print(after, before, p, tabs)
record("kiro", "within the same tablets", "holds" if p < 0.05 else "weakens",
       f"on the {len(tabs)} documents with KI-RO, entries after KI-RO are 1 in {after[0]} of {after[1]} cases, entries before it in {before[0]} of {before[1]} (Fisher p {p:.2g})", "analysis/robust/rb_kiro.py")

# leave each tablet out
def counts(skip):
    A = [0, 0]; B = [0, 0]
    for d in aegean.load("lineara"):
        if d.id == skip: continue
        toks = [t for t in d.tokens if t.kind.value != "separator"]
        if not any(t.text == "KI-RO" for t in toks): continue
        state = "before"; prev = None
        for t in toks:
            if t.kind.value == "word":
                if t.text == "KI-RO": state = "after"; prev = t.text; continue
                if t.text in ("KU-RO", "PO-TO-KU-RO") and state == "after": state = "done"
                prev = t.text
            elif t.kind.value == "numeral" and re.fullmatch(r"\d+", t.text) and prev not in ("KU-RO", "PO-TO-KU-RO", "KI-RO"):
                if state == "after": A[0] += t.text == "1"; A[1] += 1
                elif state == "before": B[0] += t.text == "1"; B[1] += 1
    return A, B, fisher_exact([[A[0], A[1] - A[0]], [B[0], B[1] - B[0]]])[1]
L = [(t,) + counts(t) for t in tabs]
worst = max(L, key=lambda x: x[3])
print(L)
record("kiro", "leave one tablet out", "holds" if worst[3] < 0.05 else "weakens",
       f"with any one KI-RO tablet left out the after/before contrast stays at p ≤ {worst[3]:.2g} (worst case without {worst[0]}: {worst[1][0]} of {worst[1][1]} vs {worst[2][0]} of {worst[2][1]})", "analysis/robust/rb_kiro.py")
