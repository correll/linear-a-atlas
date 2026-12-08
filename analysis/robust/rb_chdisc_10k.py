"""chdiscstructure at 10,000 subsamples: where do the Phaistos Disc and Cretan Hieroglyphic fall among random
Linear A (and Knossos Linear B) vocabularies of their own size? Measures: last-sign minus middle-sign entropy
(words of 3+ signs) and the share of two-sign words."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, sys
import numpy as np
src = open(ROOT + "/analysis/structure_ch_disc.py").read(); exec(src[:src.index("out = {}")])
sys.path.insert(0, ROOT + "/analysis/robust"); from record import record
rng2 = random.Random(31); N = 10000; res = {}
for target in ("Phaistos Disc", "Cretan Hieroglyphic"):
    T = C.get(target)
    if T is None: print("missing", target, list(C)); continue
    size = len(T); o_sp, o_two = spread(T), sum(len(w) == 2 for w in T) / len(T)
    res[target] = dict(types=size, last_minus_middle=round(o_sp, 2), two_sign=round(o_two, 2))
    for ref in ("Linear A", "Linear B Knossos"):
        R = C.get(ref)
        if R is None or len(R) < size: continue
        sp = np.empty(N); two = np.empty(N)
        for k in range(N):
            s = rng2.sample(R, size); sp[k] = spread(s); two[k] = sum(len(w) == 2 for w in s) / size
        res[target][ref] = dict(last_minus_middle_mean=round(float(sp.mean()), 2), share_below=round(float((sp <= o_sp).mean()), 4), share_above=round(float((sp >= o_sp).mean()), 4),
                                two_sign_mean=round(float(two.mean()), 2), two_share_below=round(float((two <= o_two).mean()), 4), two_share_above=round(float((two >= o_two).mean()), 4))
    print(target, res[target])
json.dump(res, open(ROOT + "/data/structure_ch_disc_10k.json", "w"), indent=1)
d, h = res["Phaistos Disc"], res["Cretan Hieroglyphic"]
record("chdiscstructure", "10,000 subsamples of Linear A and Knossos at each script's size", "holds" if h["Linear A"]["share_above"] > 0.025 else "weakens",
       f"Disc: last minus middle {d['last_minus_middle']} — Linear A samples of its size reach that low in {d['Linear A']['share_below']:.2%} of 10,000 draws, Knossos in {d["Linear B Knossos"]["share_below"]:.0%}; two-sign words {d['two_sign']:.0%} — Linear A that low in {d['Linear A']['two_share_below']:.2%}. "
       f"Hieroglyphic: last minus middle {h['last_minus_middle']} (Linear A as high in {h['Linear A']['share_above']:.1%} of draws, Knossos in {h['Linear B Knossos']['share_above']:.0%}), two-sign {h['two_sign']:.0%} (Linear A mean {h['Linear A']['two_sign_mean']:.0%})", "analysis/robust/rb_chdisc_10k.py")
