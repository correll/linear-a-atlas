"""Plan P13 T2: stable membership. Statistic: the number of distinct words found on two or more documents of a set,
against sets of random documents of the same size, matched on word count (bins 1-3, 4-7, 8-15, 16+), drawn from the same
corpus, 10,000 draws. Totals and formula words (KU-RO, PO-TO-KU-RO, KI-RO, to-so, to-sa, o-u-di-do-si) and one-sign
words are dropped. Linear B gate: standing groups (PY An, the rower and worker lists) should show more overlap than
festival-ration recipients (PY Fn) and women's work groups (PY Aa/Ab). Linear A: the 24 signature people lists
(co/story_genres_la.py). Writes data/people_overlap.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
import aegean
DROP = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "to-so", "to-sa", "o-u-di-do-si"}
N = int(_os.environ.get("NPERM", 10000)); rng = random.Random(1)
def words(d): return frozenset(t.text for t in d.tokens if t.kind.value == "word" and t.text not in DROP and len(t.text.split("-")) >= 2)
bin_ = lambda n: 0 if n <= 3 else 1 if n <= 7 else 2 if n <= 15 else 3
def stat(sets):
    c = collections.Counter(w for s in sets for w in s); return sum(1 for v in c.values() if v >= 2)
def test(target, pool):
    byb = collections.defaultdict(list)
    for p in pool: byb[bin_(len(p))].append(p)
    obs = stat(target); ge = 0; tot = 0
    for _ in range(N):
        s = stat([rng.choice(byb[bin_(len(t))] or pool) for t in target]); tot += s; ge += s >= obs
    return dict(n=len(target), observed=obs, null_mean=round(tot / N, 2), p=round((ge + 1) / (N + 1), 4), ratio=round(obs / max(tot / N, 0.01), 2))
out = {}
LB = {d.id: words(d) for d in aegean.load("damos") if d.id.startswith("PY ")}
LB = {k: v for k, v in LB.items() if v}
for name, rx in (("PY An (rowers, workers)", r"PY An"), ("PY Aa/Ab (women's groups)", r"PY A[ab]"), ("PY Fn (festival-ration recipients)", r"PY Fn")):
    tgt = [v for k, v in LB.items() if re.match(rx, k)]; out[name] = test(tgt, [v for k, v in LB.items() if not re.match(rx, k)])
G = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]
LA = {d.id: words(d) for d in load_lineara() if d.id in G}; LA = {k: v for k, v in LA.items() if v}
ppl = [k for k in LA if G[k]["guessed"] == "people"]
out["Linear A people lists (signature)"] = test([LA[k] for k in ppl], [v for k, v in LA.items() if k not in ppl])
shared = collections.Counter(w for k in ppl for w in LA[k]); out["Linear A shared words"] = {w: n for w, n in shared.most_common() if n >= 2}
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/people_overlap.json", "w"), indent=1)
