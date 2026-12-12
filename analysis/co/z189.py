"""Z189: confirm Z188's post-hoc reading with an independent key. Classes from the wide Linear B word-class key
(lb_gold + lb_gold_series, written 9-10 Dec for the factor-graph work, before Z187-Z188): goods + qualifier = 'describes
goods'; person + place = 'holder'. Among Z188 candidates with a key class: share 'describes goods' under cues 'both' and
'before' vs all candidates; Fisher one-sided."""
import os, sys, json, collections, io, contextlib
from scipy.stats import fisher_exact
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD
import lb_gold_series as _S
import z188 as Z
KEYC = {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}
if __name__ == "__main__":
    cands, before, uses, nw = Z.candidates()
    cue = {"none": lambda w, f: True, "before": lambda w, f: before[w][f] >= 0.5 * uses[w], "both": lambda w, f: before[w][f] >= 0.5 * uses[w] and nw[w] >= 5}
    desc = lambda w: KEYC.get(w) in ("goods", "qualifier"); keyed = [w for w in cands if w in KEYC]
    out = {"key_classes_among_candidates": dict(collections.Counter(KEYC[w] for w in keyed))}
    allk = keyed; a1 = sum(desc(w) for w in allk)
    for name in ("before", "both"):
        kept = [w for w in keyed if cue[name](w, cands[w])]; k1 = sum(desc(w) for w in kept)
        rest = [w for w in keyed if w not in kept]; r1 = sum(desc(w) for w in rest)
        p = fisher_exact([[k1, len(kept) - k1], [r1, len(rest) - r1]], alternative="greater")[1]
        out[name] = dict(kept_keyed=len(kept), describes=k1, share=round(k1 / max(1, len(kept)), 3), share_rest=round(r1 / max(1, len(rest)), 3), fisher_p=p,
                         classes=dict(collections.Counter(KEYC[w] for w in kept)))
        print(name, out[name], flush=True)
    out["none"] = dict(keyed=len(allk), describes=a1, share=round(a1 / max(1, len(allk)), 3)); print("none", out["none"])
    json.dump(out, open(ROOT + "/data/z189_lb_descriptors.json", "w"), indent=1)
