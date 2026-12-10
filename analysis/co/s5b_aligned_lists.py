"""Plan S5b (pre-registered 10:54Z): do lists of the same commodity at two sites share words at aligned positions? Documents
with 3+ entries (clean word followed by a number, directly or after one logogram) and one main logogram family (the most
common logogram's first element). For every cross-site pair with the same family, count entry words that are identical at
the same index (heading = index 0 is included; totals too). Null: entry order shuffled within each document (10,000), pairs
fixed. Linear B gate: Knossos vs Pylos; Linear A: Haghia Triada vs Zakros vs Khania (all cross-site pairs).
Writes data/s5b_aligned_lists.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys, itertools
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from corpus_corrections import load_lineara
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def lists(docs, site_of):
    out = []
    for d in docs:
        T = [x for x in d.tokens if x.kind.value != "separator"]; E = []
        for i, x in enumerate(T[:-1]):
            if x.kind.value != "word" or not clean(x.text): continue
            a = T[i + 1]; b = T[i + 2] if i + 2 < len(T) else None
            if a.kind.value == "numeral" or (a.kind.value == "logogram" and b is not None and b.kind.value == "numeral"): E.append(x.text.upper())
        lg = collections.Counter(re.split(r"[+:;\[]", x.text)[0] for x in T if x.kind.value == "logogram")
        if len(E) >= 3 and lg: out.append((site_of(d.id), lg.most_common(1)[0][0], E))
    return out
def test(L, sites, seed, within=False):
    pairs = [(a, b) for a, b in itertools.combinations(range(len(L)), 2) if (L[a][0] == L[b][0] if within else L[a][0] != L[b][0]) and L[a][0] in sites and L[b][0] in sites and L[a][1] == L[b][1]]
    def stat(E): return sum(sum(x == y for x, y in zip(E[a], E[b])) for a, b in pairs)
    E0 = [x[2] for x in L]; obs = stat(E0); rng = random.Random(seed); ge = 0; sims = []
    for _ in range(int(_os.environ.get("NPERM", 2000))):
        E1 = [rng.sample(e, len(e)) for e in E0]; v = stat(E1); sims.append(v); ge += v >= obs
    shared = sum(1 for a, b in pairs if set(L[a][2]) & set(L[b][2]))
    return dict(pairs=len(pairs), pairs_sharing_any_word=shared, aligned_identities=obs, null_mean=round(sum(sims) / len(sims), 2), p=round((ge + 1) / (len(sims) + 1), 4))
LB = lists([d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")], lambda i: i[:2])
LA = lists(list(load_lineara()), lambda i: re.match(r"[A-Z]+", i).group(0))
out = {"linear_b_KN_PY": test(LB, {"KN", "PY"}, 5), "linear_a_HT_ZA_KH": test(LA, {"HT", "ZA", "KH"}, 6),
       # S5c (added 11:00Z): within one archive - Haghia Triada, with Pylos and Knossos as the Linear B reference
       "within_HT": test(LA, {"HT"}, 7, within=True), "within_PY": test(LB, {"PY"}, 8, within=True), "within_KN": test(LB, {"KN"}, 9, within=True)}
print(out); json.dump(out, open(ROOT + "/data/s5b_aligned_lists.json", "w"), indent=1)
