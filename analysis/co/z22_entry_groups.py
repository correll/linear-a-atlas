"""P30 Z22 (pre-registered 13:41Z): recurring entry groups as crossword crossings.
Groups = every set of 3+ recurring words (2+ documents) shared by 2+ documents (exhaustive over document pairs: each
pairwise intersection of size 3+ is a group; duplicates merged). Statistic: among pairs of KNOWN words that are in a
common group, the share of same-kind pairs, minus the same share among known pairs that only share a single document.
Null: kinds shuffled among the known words (10,000). Linear A known = Lexicon green/lightgreen kinds; Linear B (evidence)
= hand-key classes (lb_gold.GOLD), Knossos and Pylos. Then Linear A groups listed with their known and unknown members.
Writes data/z22_entry_groups.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, collections, itertools, random
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
clean = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
TOTALS = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "to-so", "to-so-de", "to-sa", "to-so-pa", "o-pe-ro"}
ENTRIES = bool(_os.environ.get("ENTRIES"))   # Z23 (pre-registered 13:57Z, after Z22): entries only = words with a number before the next word,
                                             # not the document's first word, not a total or deficit word
def docwords(corpus, keep):
    out = {}
    for d in aegean.load(corpus):
        if not keep(d): continue
        T = list(d.tokens); W = [i for i, t in enumerate(T) if t.kind.value == "word"]; S = set()
        for n, i in enumerate(W):
            w = T[i].text
            if not clean(w): continue
            if ENTRIES:
                if n == 0 or w in TOTALS: continue
                nxt = W[n + 1] if n + 1 < len(W) else len(T)
                if not any(T[j].kind.value == "numeral" for j in range(i + 1, nxt)): continue
            S.add(w)
        out[d.id] = S
    return out
def groups(W):
    nd = collections.Counter(w for ws in W.values() for w in ws); R = {d: {w for w in ws if nd[w] >= 2} for d, ws in W.items()}
    G = {}
    for a, b in itertools.combinations([d for d in R if len(R[d]) >= 3], 2):
        s = R[a] & R[b]
        if len(s) >= 3: G.setdefault(frozenset(s), set()).update((a, b))
    return G, R
def test(W, kind, rng):
    G, R = groups(W); K = sorted({w for g in G for w in g if w in kind} | {w for ws in R.values() for w in ws if w in kind})
    gp = {frozenset(p) for g in G for p in itertools.combinations(sorted(w for w in g if w in kind), 2)}
    tp = {frozenset(p) for ws in R.values() for p in itertools.combinations(sorted(w for w in ws if w in kind), 2)} - gp
    gp, tp = [tuple(p) for p in gp], [tuple(p) for p in tp]
    def stat(k):
        a = np.mean([k[x] == k[y] for x, y in gp]) if gp else np.nan; b = np.mean([k[x] == k[y] for x, y in tp]) if tp else np.nan
        return a, b
    a, b = stat(kind); obs = a - b; vals = [kind[w] for w in K]; null = []
    for _ in range(10000):
        rng.shuffle(vals); kk = dict(zip(K, vals)); x, y = stat(kk); null.append(x - y)
    null = np.array(null)
    return dict(groups=len(G), group_pairs=len(gp), single_doc_pairs=len(tp), same_kind_in_groups=round(float(a), 3), same_kind_single_doc=round(float(b), 3),
                diff=round(float(obs), 3), null_95=round(float(np.nanpercentile(null, 95)), 3), p=round(float((1 + np.sum(null >= obs)) / 10001), 4)), G
rng = random.Random(22); out = {}
for site in ("Knossos", "Pylos"):
    W = docwords("damos", lambda d, s=site: d.meta.site == s); r, _ = test(W, {w: k for w, k in GOLD.items()}, rng)
    out[f"Linear B {site}"] = r; print(site, r, flush=True)
LEX = {e["word"]: e for e in json.load(open(ROOT + "/data/lexicon.json"))}
KA = {w: e["kind"] for w, e in LEX.items() if e["colour"] in ("green", "lightgreen") and e.get("kind")}
WA = docwords("lineara", lambda d: True); r, G = test(WA, KA, rng); out["Linear A"] = r; print("LA", r, flush=True)
TG = set(json.load(open(ROOT + "/data/recurring_unknown_targets.json")))
out["Linear A groups"] = sorted([dict(members=sorted(g), docs=sorted(ds), known={w: KA[w] for w in g if w in KA}, targets=sorted(w for w in g if w in TG))
                                for g, ds in G.items()], key=lambda x: (-len(x["docs"]), -len(x["members"])))
json.dump(out, open(ROOT + "/data/z22_entry_groups" + ("_z23" if ENTRIES else "") + ".json", "w"), indent=1, ensure_ascii=False)
for g in out["Linear A groups"][:25]: print(len(g["docs"]), g["members"], "known:", g["known"], "docs:", g["docs"][:6])
