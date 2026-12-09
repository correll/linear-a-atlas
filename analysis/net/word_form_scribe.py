"""Stress tests of the one language x archaeology contrast that held in language_by_layer: tablets by one scribe share
word-initial and word-final signs in Linear B but hardly at Haghia Triada. Partial effect of same scribe on Jaccard
similarity of word-initial (word-final) sign sets, from the same pair model, under:
  base            as in language_by_layer
  same_goods      only pairs of tablets that share a commodity class (goods held fixed)
  diff_goods      only pairs that share none
  no_top_signs    the five commonest initial (final) signs of the archive or sample, and ties, removed
Linear B: Knossos, Pylos, and Pylos without Hand 1, each sampled to Haghia Triada's hand profile (DRAWS draws).
Writes data/word_form_scribe.json."""
import os, re, json, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
os.environ["DRAWS"] = os.environ.get("DRAWS", "2000")
src = open(ROOT + "/analysis/net/language_by_layer.py").read(); exec(src[:src.index("res = {")])
DATA["PY without Hand 1"] = [t for t in DATA["PY"] if t["hand"] != "1"]
prof = sorted(collections.Counter(t["hand"] for t in DATA["HT"]).values(), reverse=True)
def matched_T(T):
    by = collections.defaultdict(list)
    for t in T: by[t["hand"]].append(t)
    out, used = [], set()
    for k in prof:
        c = sorted(h for h, v in by.items() if len(v) >= k and h not in used)
        if not c: return None
        h = rng.choice(c); used.add(h); out += rng.sample(by[h], k)
    return out
def topset(sets):
    c = collections.Counter(x for S in sets for x in S); return topk(c)
def hand_effects(T):
    n = len(T); iu = np.triu_indices(n, 1)
    I = [{w.split("-")[0] for w in t["words"]} for t in T]; F = [{w.split("-")[-1] for w in t["words"]} for t in T]
    dI, dF = topset(I), topset(F); I2 = [S - dI for S in I]; F2 = [S - dF for S in F]
    def jac(sets):
        out = np.zeros((n, n))
        for i in range(n):
            for j in range(i + 1, n):
                u = sets[i] | sets[j]; out[i, j] = len(sets[i] & sets[j]) / len(u) if u else 0.0
        return out[iu]
    Y = {"initial": jac(I), "final": jac(F), "initial_no_top": jac(I2), "final_no_top": jac(F2)}
    sh = same([t["hand"] for t in T], iu); sr = same([t["room"] for t in T], iu); sg = samegoods([t["goods"] for t in T], iu)
    out = {}
    for k, y in Y.items():
        A = np.column_stack([np.ones(len(y)), sh, sr, sg]); out[f"{k}|base"] = np.linalg.lstsq(A, y, rcond=None)[0][1]
        for lab, m in (("same_goods", sg == 1), ("diff_goods", sg == 0)):
            if k in ("initial", "final") and m.sum() > 10 and sh[m].sum() > 2:
                A = np.column_stack([np.ones(m.sum()), sh[m], sr[m]]); out[f"{k}|{lab}"] = np.linalg.lstsq(A, y[m], rcond=None)[0][1]
    return out
ht = hand_effects(DATA["HT"]); res = {"HT": {k: round(float(v), 4) for k, v in ht.items()}}
print("HT", res["HT"], flush=True)
for a in ("KN", "PY", "PY without Hand 1"):
    vals = collections.defaultdict(list)
    for _ in range(int(os.environ["DRAWS"])):
        M = matched_T(DATA[a])
        if not M: continue
        for k, v in hand_effects(M).items(): vals[k].append(v)
    res[a] = {k: dict(draws=len(v), mean=round(float(np.mean(v)), 4), p5=round(float(np.percentile(v, 5)), 4),
                      share_at_or_below_HT=round(float(np.mean(np.array(v) <= ht[k])), 4)) for k, v in vals.items() if k in ht}
    print(a, {k: (v["mean"], v["share_at_or_below_HT"]) for k, v in res[a].items()}, flush=True)
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/word_form_scribe.json", "w"), indent=1)
