"""Z355 (key: data/z355_key.json): do the name-match clue and the unit-run clue point at the same Linear A words?
Usage: z355.py --power (margins only; writes the power into data/z355_power.json), then z355.py (the test; data/z355_result.json)."""
import os, sys, json, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path[:0] = [ROOT + "/analysis", ROOT + "/analysis/co"]
import corpus_corrections, name_match
J = lambda n: json.load(open(f"{ROOT}/data/{n}.json")); D = corpus_corrections.load_lineara(); E = J("evidence"); UL = J("unit_lists")
runs = set(UL["Linear A words in unit lists"]); anchors = {r["word"] for r in E["rows"] if r["factor"] == "anchor"}
uses = collections.Counter(); one = set(); ht = collections.Counter()
for d in D:
    T = [t for t in d.tokens if t.kind.value != "separator"]   # an entry as in co/unit_lists.py: word, a goods sign or none, number
    for i, t in enumerate(T):
        j = i + 1
        if t.kind.value != "word" or "-" not in t.text: continue
        if j < len(T) and T[j].kind.value == "logogram": j += 1
        if j < len(T) and T[j].kind.value == "numeral":
            uses[t.text] += 1; ht[t.text] += d.id.startswith("HT") and d.id[2:3].isdigit()
            if T[j].text == "1" and not (j + 1 < len(T) and T[j + 1].kind.value == "numeral" and not T[j + 1].text.isdigit()): one.add(t.text)
plain = lambda w: len(w.split("-")) >= 3 and all(name_match.SY.match(x) for x in w.upper().split("-"))
m = name_match.matches(sorted(uses)); P = sorted(w for w in uses if plain(w) and w not in anchors and m.get(w, ("",))[0] != "exact place")
S = np.array([(min(len(w.split("-")), 4) - 3) * 4 + (uses[w] > 1) * 2 + (ht[w] > 0) for w in P]); U = np.array([w in runs for w in P]); M = np.array([w in m for w in P]); O = np.array([w in one for w in P]); g = np.random.default_rng(355)
def test(M, U, S, n=10000):
    """one-sided p and the mean under shuffling within strata (hypergeometric draws, one per stratum)"""
    null = np.zeros(n)
    for s in np.unique(S):
        k = S == s; a, b, c = int(U[k].sum()), int((~U[k]).sum()), int(M[k].sum())
        null += g.hypergeometric(a, b, c, n) if c else 0
    x = int((M & U).sum()); return x, float(null.mean()), float((1 + (null >= x).sum()) / (n + 1)), [int(v) for v in np.percentile(null, [2.5, 97.5])]
margins = dict(words=len(P), in_unit_runs=int(U.sum()), matched=int(M.sum()), strata={int(s): [int((S == s).sum()), int(U[S == s].sum()), int(M[S == s].sum())] for s in np.unique(S)})
if "--power" in sys.argv:
    out = dict(test="Z355, power", margins=margins, settings={})
    for name, inside, outside in (("hand key", .34, .05), ("both keys", .56, .15), ("cautious", .63, .40)):
        hit = 0; n = 2000; xs = []
        for _ in range(n):
            per = g.random(len(P)) < np.where(U, inside, outside); k = int(M.sum()); kp = min(g.binomial(k, .54), int(per.sum())); Z = np.zeros(len(P), bool)
            Z[g.choice(np.flatnonzero(per), kp, replace=False)] = True; Z[g.choice(np.flatnonzero(~per), k - kp, replace=False)] = True
            x, e, p, _ = test(Z, U, S, 1000); hit += p < .05; xs.append(x)
        out["settings"][name] = dict(persons_inside=inside, persons_outside=outside, power=round(hit / n, 3), matched_in_runs_mean=round(float(np.mean(xs)), 1))
    json.dump(out, open(ROOT + "/data/z355_power.json", "w"), indent=1); print(json.dumps(out, indent=1)); sys.exit()
pw = J("z355_power"); same = pw["margins"] == json.loads(json.dumps(margins))   # false only when a document is added or left out (add_artifact.py --paper)
x, e, p, q = test(M, U, S); k = ~U; x2, e2, p2, q2 = test(M[k], O[k], S[k]); cautious = pw["settings"]["cautious"]["power"]
v = "AGREES" if p < .05 else "DOES NOT AGREE" if cautious >= .8 else "UNDECIDED"
R = dict(test="Z355", margins=margins, matched_in_runs=x, expected=round(e, 2), shuffled_95=q, p=round(p, 4), share_matched=round(x / int(M.sum()), 3), share_unmatched=round(float(U[~M].mean()), 3), secondary_followed_by_1_outside_runs=dict(matched=x2, expected=round(e2, 2), shuffled_95=q2, p=round(p2, 4)), power_cautious=cautious, power_from_these_margins=same, verdict=v, words=sorted(w for w, a, b in zip(P, M, U) if a and b), matched_outside_runs=sorted(w for w, a, b in zip(P, M, U) if a and not b))
json.dump(R, open(ROOT + "/data/z355_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(R, ensure_ascii=False, indent=1))
