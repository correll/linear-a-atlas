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
# S5d (pre-registered 11:06Z): order-free - shared entry words between same-commodity vs different-commodity list pairs
# inside one archive; statistic = mean shared words per same-commodity pair minus per different-commodity pair; null =
# commodity labels shuffled among the archive's lists (10,000)
def orderfree(L, site, seed):
    idx = [i for i in range(len(L)) if L[i][0] == site]; P = list(itertools.combinations(idx, 2))
    sh = {(a, b): len(set(L[a][2]) & set(L[b][2])) for a, b in P}
    def stat(lab):
        s1 = [sh[p] for p in P if lab[p[0]] == lab[p[1]]]; s0 = [sh[p] for p in P if lab[p[0]] != lab[p[1]]]
        return (sum(s1) / len(s1) if s1 else 0) - (sum(s0) / len(s0) if s0 else 0)
    lab = {i: L[i][1] for i in idx}; obs = stat(lab); rng = random.Random(seed); ge = 0; keys = list(lab); vals = [lab[k] for k in keys]
    for _ in range(int(_os.environ.get("NPERM", 2000))):
        rng.shuffle(vals); ge += stat(dict(zip(keys, vals))) >= obs
    same = sum(1 for p in P if lab[p[0]] == lab[p[1]])
    return dict(lists=len(idx), same_commodity_pairs=same, difference=round(obs, 4), p=round((ge + 1) / (int(_os.environ.get("NPERM", 2000)) + 1), 4))
COMM = ("GRA", "VIN", "OLE", "NI", "CYP", "OLIV", "VIR")   # S5e (pre-registered 11:12Z): HT lists with a true commodity sign only
out["S5e_HT_commodity_only"] = orderfree([x for x in LA if x[1].startswith(COMM)], "HT", 14)
out["S5e_main_logograms_HT"] = dict(collections.Counter(x[1] for x in LA if x[0] == "HT").most_common(15))
out["S5d_HT"] = orderfree(LA, "HT", 11); out["S5d_PY"] = orderfree(LB, "PY", 12); out["S5d_KN"] = orderfree(LB, "KN", 13)
print(out); json.dump(out, open(ROOT + "/data/s5b_aligned_lists.json", "w"), indent=1)
