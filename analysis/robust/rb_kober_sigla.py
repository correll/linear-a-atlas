"""SigLA replication of the final-position Kober result."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, sys
src = open(ROOT + "/analysis/robust/rb_kober_position.py").read().split("VA=vocab('lineara')")[0]
exec(src)
O = json.load(open(ROOT + "/data/objects.json"))
VS = set()
for o in O:
    for w in (o.get("sigla_reading") or "").split():
        s = tuple(x.upper() for x in w.split("-"))
        if len(s) >= 2 and all(re.match(r"^[A-Z]+[₂₃]?$", x) for x in s): VS.add(s)
r = {pos: run_pos(VS, pos) for pos in ("initial", "final")}
print(r)
f, i = r["final"], r["initial"]
record("kober", "second transcription (SigLA)", "holds" if f[3] < 0.05 else "weakens",
       f"SigLA ({len(VS)} words): final-sign pairs share a consonant {f[1]} times against {f[2]} (p {f[3]:.3f}); initial {i[1]} against {i[2]} (p {i[3]:.2f})", "analysis/robust/rb_kober_sigla.py")
