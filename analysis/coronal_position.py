"""Davis (2026, hyp. 22): n, r, s, t and the vowels e, o did the work of Minoan suffixes. Exploratory checks:
(1) share of n/r/s/t syllables at word start, middle and end, Linear A against Linear B;
(2) whether signs added to a whole word (w + one sign, both attested) are more often n/r/s/t or e/o than final signs in general."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, io, contextlib, re, json
from scipy.stats import fisher_exact
sys.path.insert(0, ROOT + "/analysis")
with contextlib.redirect_stdout(io.StringIO()):
    from prefix_lb import vocab
def cons(s):
    s = s.rstrip("₂₃"); m = re.match(r"^([A-Z]*?)([AEIOU])$", s); return (m.group(1) or "Ø", m.group(2)) if m else (None, None)
cor = lambda s: cons(s)[0] in ("N", "R", "S", "T")
eo = lambda s: cons(s)[1] in ("E", "O")
out = []
for name, V in (("Linear A", vocab("lineara")), ("Linear B Knossos", vocab("damos", "KN")), ("Linear B Pylos", vocab("damos", "PY"))):
    W = [w for w in V if len(w) >= 3]
    r = dict(corpus=name, words=len(W))
    for lab, f in (("coronal", cor), ("e_o", eo)):
        r[lab] = dict(initial=round(sum(f(w[0]) for w in W) / len(W), 3), middle=round(sum(f(s) for w in W for s in w[1:-1]) / sum(len(w) - 2 for w in W), 3),
                      final=round(sum(f(w[-1]) for w in W) / len(W), 3))
    added = [w[-1] for w in W if w[:-1] in V]; finals = [w[-1] for w in W]
    hit = lambda s: cor(s) or eo(s)
    a, b = sum(map(hit, added)), sum(map(hit, finals))
    r["added_signs"] = dict(n=len(added), coronal_or_eo=round(a / len(added), 3), all_final=round(b / len(finals), 3),
                            p=round(fisher_exact([[a, len(added) - a], [b - a, len(finals) - len(added) - (b - a)]])[1], 4))
    out.append(r); print(r)
json.dump(out, open(ROOT + "/data/coronal_position.json", "w"), indent=1, ensure_ascii=False)
