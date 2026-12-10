"""Plan P23 R28: do the 27 name-crib persons (data/fg_anchor_la_r7.json) have a final-sign sibling (another attested
Linear A word identical except the last sign) less often than other Linear A words of the same length, as Linear B
persons do (R26)? One-sided, 10,000 draws of words matched by length stratum (2 / 3 / 4+ signs).
Writes data/crib_sibling_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, re, json, random, collections
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
W = set()
for d in load_lineara():
    for t in d.tokens:
        if t.kind.value == "word" and clean(t.text): W.add(t.text)
stems = collections.Counter(tuple(w.split("-")[:-1]) for w in W)
sib = {w: stems[tuple(w.split("-")[:-1])] > 1 for w in W}
anc = json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"]; P = [w for w, c in anc.items() if c == "person" and w in W]
L = lambda w: min(len(w.split("-")), 4)
obs = sum(sib[w] for w in P)
strata = collections.defaultdict(list)
for w in W: strata[L(w)].append(w)
need = collections.Counter(L(w) for w in P); rng = random.Random(28); le = 0
for _ in range(10000):
    s = sum(sib[x] for l, n in need.items() for x in rng.sample(strata[l], n)); le += s <= obs
exp = sum(n * sum(sib[x] for x in strata[l]) / len(strata[l]) for l, n in need.items())
res = dict(crib_persons=len(P), with_sibling=obs, expected_same_lengths=round(exp, 1), p_fewer=round((le + 1) / 10001, 4), with_sibling_words=[w for w in P if sib[w]])
print(res); json.dump(res, open(ROOT + "/data/crib_sibling_la.json", "w"), indent=1, ensure_ascii=False)
