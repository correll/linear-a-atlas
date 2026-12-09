"""Grammar with the matched design: prefix vs suffix enrichment in Linear A against Linear B sampled to Linear A's
vocabulary size (whole documents drawn until the same number of word types), for all Linear A and for clay accounts
only (Linear B has no offering objects, so the accounts-only comparison matches the document mix). Enrichment =
attested pairs w / s-w (prefix s) or w / w-s (suffix s), summed over signs, divided by the mean over 100
position-shuffled pseudo-vocabularies. Balance = prefix enrichment / suffix enrichment. Writes data/affix_matched.json."""
import os, sys, json, random, collections, re
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import aegean
rng = random.Random(23); NP = int(os.environ.get("NPSEUDO", 100)); ND = int(os.environ.get("DRAWS", 100))
def wt(d):
    out = set()
    for t in d.tokens:
        if t.kind.value != "word" or any(c in t.text for c in "[]?⸤⸥⌞⌟̣*"): continue
        s = tuple(x.upper().replace("₂", "2").replace("₃", "3") for x in t.text.split("-"))
        if len(s) >= 2 and all(x.isalnum() for x in s): out.add(s)
    return out
def counts(V):
    p = s = 0
    for w in V:
        if len(w) >= 3:
            p += w[1:] in V; s += w[:-1] in V
    return p, s
def pseudo(V, r):
    by = collections.defaultdict(list)
    for w in sorted(V): by[len(w)].append(list(w))
    out = set()
    for L, ws in by.items():
        cols = [[w[i] for w in ws] for i in range(L)]
        for c in cols: r.shuffle(c)
        out |= {tuple(c[j] for c in cols) for j in range(len(ws))}
    return out
def enrich(V):
    p, s = counts(V); r = random.Random(rng.random()); P = [counts(pseudo(V, r)) for _ in range(NP)]
    ep = p / max(np.mean([x[0] for x in P]), .5); es = s / max(np.mean([x[1] for x in P]), .5)
    return dict(vocab=len(V), prefix_pairs=p, suffix_pairs=s, prefix_enrichment=round(ep, 2), suffix_enrichment=round(es, 2), balance=round(ep / es, 3) if es else None)
LAd = list(aegean.load("lineara")); acc = lambda d: re.match(r"^[A-Z]+\d", d.id) is not None or "W" in d.id[2:4]
VA = set().union(*[wt(d) for d in LAd]); VAacc = set().union(*[wt(d) for d in LAd if acc(d)])
res = {"Linear A, all": enrich(VA), "Linear A, accounts and sealings": enrich(VAacc)}
LB = [d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")]
for name, target in (("Linear B matched to all", len(VA)), ("Linear B matched to accounts", len(VAacc))):
    vals = []
    for _ in range(ND):
        D = LB[:]; rng.shuffle(D); V = set()
        for d in D:
            V |= wt(d)
            if len(V) >= target: break
        vals.append(enrich(V))
    b = np.array([v["balance"] for v in vals]); la = res["Linear A, all" if "all" in name else "Linear A, accounts and sealings"]["balance"]
    res[name] = dict(draws=ND, balance_mean=round(float(b.mean()), 3), balance_5_95=[round(float(x), 3) for x in np.percentile(b, [5, 95])],
                     prefix_enrichment_mean=round(float(np.mean([v["prefix_enrichment"] for v in vals])), 2), suffix_enrichment_mean=round(float(np.mean([v["suffix_enrichment"] for v in vals])), 2),
                     share_at_or_above_linear_a=round(float((b >= la).mean()), 4))
for k, v in res.items(): print(k, v)
json.dump(res, open(ROOT + "/data/affix_matched.json", "w"), indent=1)
# (a) which prefix signs carry Linear A's balance? drop one prefix sign at a time (observed and pseudo counts)
def counts_by(V):
    p = collections.Counter(); s = 0
    for w in V:
        if len(w) >= 3:
            if w[1:] in V: p[w[0]] += 1
            s += w[:-1] in V
    return p, s
op, os_ = counts_by(VA); r = random.Random(5); PS = [counts_by(pseudo(VA, r)) for _ in range(NP)]
drop = {}
TOP = sorted(op.items(), key=lambda kv: (-kv[1], kv[0])); top6 = [x for x, n in TOP if n >= TOP[5][1]]   # all signs tied with the 6th
for x in top6:
    ep = (sum(op.values()) - op[x]) / max(np.mean([sum(p.values()) - p[x] for p, _ in PS]), .5); es = os_ / max(np.mean([s for _, s in PS]), .5)
    drop[x] = round(ep / es, 3)
res["Linear A, balance without one prefix sign"] = drop
# (b) known pair in one script: Greek Cypriot vs Eteocypriot (small corpora; 90% intervals from 200 resamples of word types)
sys.path.insert(0, ROOT + "/analysis/co"); import cypriot_bed as CB
def cyp(keep): return {tuple(w.upper().split("-")) for w in CB.types("cypriot", keep)}
for name, keep in (("Cypriot Greek (Marion, Kurion)", lambda d: d.meta.site in ("Marion", "Kurion")), ("Eteocypriot (Amathus)", lambda d: d.meta.site == "Amathus")):
    V = cyp(keep); e = enrich(V); bs = []
    for _ in range(100):
        sub = set(rng.sample(sorted(V), int(.8 * len(V)))); b = enrich(sub)["balance"]
        if b is not None: bs.append(b)
    e["balance_80pct_subsamples_5_95"] = [round(float(x), 3) for x in np.percentile(bs, [5, 95])] if bs else None; res[name] = e
for k in ("Linear A, balance without one prefix sign", "Cypriot Greek (Marion, Kurion)", "Eteocypriot (Amathus)"): print(k, res[k])
json.dump(json.loads(json.dumps(res, default=float)), open(ROOT + "/data/affix_matched.json", "w"), indent=1)
