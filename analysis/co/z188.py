"""Z188: can a second cue lift Z187's precision (how likely a word tied to oil tablets is an oil word)? Linear B
(Knossos + Pylos). Candidates = word types on 3+ goods tablets whose top context family is f (Z187). Cues: (a) 'before'
= in >= 50% of its uses the next token is a logogram of family f; (b) 'frequent' = on >= 5 tablets; (c) both. Pooled
precision over families (key words of the right family / candidates kept), and recall (key words kept / key words on 3+
tablets)."""
import os, sys, json, math, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z187 as C
def candidates():
    import aegean
    docs = [d for d in aegean.load("damos") if d.meta.site in ("Knossos", "Pylos") and d.meta.support == "tablet"]
    tabs, before, uses = [], collections.defaultdict(collections.Counter), collections.Counter()
    for d in docs:
        T = [(t.kind.value, t.text) for t in d.tokens if t.kind.value in ("word", "logogram", "numeral")]
        F = {C.fam(B.base(x)) for k, x in T if k == "logogram"} - {None}; Wd = {x.strip("[]") for k, x in T if k == "word"}
        if F: tabs.append((Wd, F))
        for i, (k, x) in enumerate(T):
            if k != "word": continue
            w = x.strip("[]"); uses[w] += 1
            if i + 1 < len(T) and T[i + 1][0] == "logogram":
                f = C.fam(B.base(T[i + 1][1]))
                if f: before[w][f] += 1
    N = len(tabs); base = collections.Counter(f for _, F in tabs for f in F); fams = sorted(base)
    cnt = collections.defaultdict(collections.Counter); nw = collections.Counter()
    for Wd, F in tabs:
        for w in Wd:
            nw[w] += 1
            for f in F: cnt[w][f] += 1
    top = lambda w: max(fams, key=lambda f: math.log((cnt[w][f] + 0.5) / (nw[w] * base[f] / N + 0.5)))
    cands = {w: top(w) for w in nw if nw[w] >= 3}
    return cands, before, uses, nw
if __name__ == "__main__":
    cands, before, uses, nw = candidates(); keyk = [w for w in C.KEY if w in cands]
    cue = {"none": lambda w, f: True, "before": lambda w, f: before[w][f] >= 0.5 * uses[w], "frequent": lambda w, f: nw[w] >= 5,
           "both": lambda w, f: before[w][f] >= 0.5 * uses[w] and nw[w] >= 5}
    out = {}
    for name, c in cue.items():
        kept = [w for w, f in cands.items() if c(w, f)]; hits = [w for w in kept if C.KEY.get(w) == cands[w]]
        out[name] = dict(kept=len(kept), key_right=len(hits), precision=round(len(hits) / max(1, len(kept)), 3),
                         recall=round(len([w for w in keyk if w in hits]) / max(1, len(keyk)), 3), key_kept=hits)
        out[name]["all_kept"] = sorted((w, cands[w]) for w in kept) if name == "both" else None
        print(name, {k: v for k, v in out[name].items() if k not in ("key_kept", "all_kept")}, hits, flush=True)
    out["key_words_on_3plus_tablets"] = keyk
    json.dump(out, open(B.ROOT + "/data/z188_lb_context_precision.json", "w"), indent=1, ensure_ascii=False)
