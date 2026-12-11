"""Z142 (pre-registered in CLAUDE.md before this code): Linear B data for the site's generator, built like Linear A's.
Writes data/_scratch/z142_lb_gen_<seed>.json in generator.json's format plus 'score' (held-out word -> gold kind)."""
import os, sys, json, random, collections
import numpy as np, aegean
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
HERE = ROOT + "/analysis"; sys.path.insert(0, HERE)
src = open(HERE + "/kind_calibration.py").read(); g = {"__name__": "z142", "__file__": HERE + "/kind_calibration.py"}
exec(src[:src.index("if __name__")], g)
K4 = g["K4"]; Fb, Yb, Wb = g["lb_data"]()
MIX = {"person": 18, "place": 10, "transaction": 9, "religious": 5}
TOTAL = {"to-so", "to-sa", "to-so-de", "to-sa-de"}; OWED = {"o-pe-ro"}
KIND = {"person": "a person", "place": "a place", "religious": "a word of the offering formula", "transaction": "an accounting word", "other": "goods, or a word for goods"}
def shrink(d):   # generator_build.py rule: 0.65 x shares + 0.35 uniform over the five kinds
    out = {k: .65 * d.get(k, 0) + .35 / 5 for k in KIND}
    return [dict(g=KIND[k], k=k, p=round(v, 4)) for k, v in out.items()]
def ensemble(train, test, B, rng):
    Z = (Fb - Fb.mean(0)) / (Fb.std(0) + 1e-9); y = np.array([K4.index(Yb[i]) for i in range(len(Yb))]); tr = np.array(train)
    votes = np.zeros((len(test), 4))
    for _ in range(B):
        idx = tr[rng.integers(0, len(tr), len(tr))]; cols = rng.random(Z.shape[1]) < 0.7
        if cols.sum() < 3: cols[rng.choice(Z.shape[1], 3, replace=False)] = True
        cents = {c: Z[idx[y[idx] == c]][:, cols].mean(0) for c in range(4) if (y[idx] == c).any()}
        for t, i in enumerate(test):
            bj = min(cents, key=lambda c: np.linalg.norm(Z[i, cols] - cents[c])); votes[t, bj] += 1
    return votes / B
docs = [d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY") and (d.meta.support or "") == "tablet"]
import os as _o
SEEDS = range(*map(int, _o.environ.get('SEEDS', '142:147').split(':')))
for seed in SEEDS:
    r = random.Random(seed); by = collections.defaultdict(list)
    for i, k in enumerate(Yb): by[k].append(i)
    train = [i for k, m in MIX.items() for i in r.sample(by[k], m)]; test = [i for i in range(len(Yb)) if i not in set(train)]
    V = ensemble(train, test, 200, np.random.default_rng(seed))
    words = {}
    for t, i in enumerate(test): words[Wb[i]] = shrink({K4[c]: V[t, c] for c in range(4)})
    for i in train:
        w = Wb[i]
        if Yb[i] == "place": words[w] = [dict(g=w, k="known", p=1.0)]
        else: words[w] = shrink({Yb[i]: .9, **{k: .1 / 3 for k in K4 if k != Yb[i]}})
    for w in TOTAL: words[w] = [dict(g="total", k="known", p=1.0)]
    for w in OWED: words[w] = [dict(g="owed", k="known", p=1.0)]
    score = {Wb[i]: Yb[i] for i in test if Wb[i] not in TOTAL | OWED}
    texts = {}
    for d in docs:
        toks = [t for t in d.tokens if t.kind.value in ("word", "numeral", "logogram")]
        W = [t.text for t in toks if t.kind.value == "word"]
        if not W or len(W) > 30 or not any(w in score for w in W): continue
        lines = collections.OrderedDict()
        for t in toks:
            rec = {"t": t.kind.value[0], "s": t.text}
            if rec["t"] == "l": rec["g"] = t.text
            lines.setdefault(str(t.line_no), []).append(rec)
        texts[d.id] = dict(reg="administrative", fam=None, lines=list(lines.values()))
    json.dump(dict(texts=texts, words=words, score=score, train=[Wb[i] for i in train]), open(ROOT + f"/data/_scratch/z142_lb_gen_{seed}.json", "w"))
    print(seed, "held-out scored words", len(score), "tablets", len(texts), "vote accuracy", round(float(np.mean([K4[int(V[t].argmax())] == Yb[i] for t, i in enumerate(test)])), 3), flush=True)
