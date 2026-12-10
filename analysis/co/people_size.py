"""Plan P13 T1: fixed list size. A standing body (team, crew) should give lists of a recurring size; recipients and
work gangs vary. Size = number of entries (a word followed by a number, with at most two logograms or measure signs in between). Statistic: share of a group's lists
that have the group's commonest size (2+ entries only), against the same number of sizes drawn from all people lists of
the corpus (10,000 draws). Linear B gate: the fixed-body prediction should hold for PY An (rower and worker lists) more
than for PY Fn (festival recipients) and PY Aa/Ab (women's groups). Linear A: the signature people lists
(co/story_genres_la.py). Writes data/people_size.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
import aegean
N = int(_os.environ.get("NPERM", 10000)); rng = random.Random(2)
def size(d):
    T = [t for t in d.tokens if t.kind.value != "separator"]
    n = 0
    for i, t in enumerate(T):
        if t.kind.value != "word": continue
        for u in T[i + 1:i + 4]:
            if u.kind.value == "numeral": n += 1; break
            if u.kind.value != "logogram": break
    return n
def modal(xs):
    c = collections.Counter(xs).most_common(1)[0]; return c[0], c[1] / len(xs)
def test(sz, pool):
    m, obs = modal(sz); ge = 0; tot = 0
    for _ in range(N):
        s = modal([rng.choice(pool) for _ in sz])[1]; tot += s; ge += s >= obs - 1e-12
    return dict(n=len(sz), modal_size=m, modal_share=round(obs, 3), null_share=round(tot / N, 3), p=round((ge + 1) / (N + 1), 4), sizes=dict(sorted(collections.Counter(sz).items())))
out = {}; LB = {d.id: size(d) for d in aegean.load("damos") if re.match(r"(PY|KN) (A|Fn|V)", d.id)}
LB = {k: v for k, v in LB.items() if v >= 2}; pool = list(LB.values())
for name, rx in (("PY An (rowers, workers)", r"PY An"), ("PY Aa/Ab (women's groups)", r"PY A[ab]"), ("PY Fn (festival-ration recipients)", r"PY Fn"), ("KN As/Ak (men, women and children)", r"KN A[sk]")):
    out[name] = test([v for k, v in LB.items() if re.match(rx, k)], pool)
G = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]
LA = [size(d) for d in load_lineara() if G.get(d.id, {}).get("guessed") == "people"]; LA = [x for x in LA if x >= 2]
out["Linear A people lists vs Linear B pool"] = test(LA, pool)
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/people_size.json", "w"), indent=1)
