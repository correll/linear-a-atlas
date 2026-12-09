"""Literature-contamination audit (owner, 9 Dec 2026): re-run the word-kind dictionary (factors.py, gate G5) with
anchors that use no published reading of Linear A. Literature-free anchors:
  person       the Linear A word, or its Greek -o/-a form, is a personal name in the Linear B key (corpus to corpus)
  place        the Linear A word is a place name in the Linear B key (exact)
  transaction  the word that the corpus' own arithmetic finds after sums (KU-RO; analysis 'meaningsearch' step 3)
  religious    words on 3+ offering objects (Z- documents) at 2+ sites and never on clay accounts
The Linear B key itself (hand key + series key) is used, as it is in every gate: it is the known-answer control.
Compared: LOO accuracy on these anchors with the literature-free set vs the published set; and how the
literature-free dictionary agrees with the published-anchor dictionary on words at 80%+. Writes data/litfree.json."""
import os, sys, re, json, collections, math
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
import factors as FX
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
from anchors import anchors
LBK = {**SERIES_GOLD, **GOLD}
def nm(w): return w.upper().replace("₂", "2").replace("₃", "3")
lbnames = {nm(w) for w, k in LBK.items() if k == "person"}; lbplaces = {nm(w) for w, k in LBK.items() if k == "place"}
lb_docs = [d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")]
FB = FX.extract(lb_docs, lambda i: i[:2], lambda i: " Z" in i)
gold = {w: FX.MAP_LB[k] for w, k in LBK.items() if k in FX.MAP_LB}
la_docs = list(aegean.load("lineara"))
O = {o["id"]: o["site"] for o in json.load(open(ROOT + "/data/objects.json"))}
site = lambda i: O.get(i, re.match(r"[A-Z]+", i).group(0))
isz = lambda i: re.search(r"[A-Z]Z[a-g]", i) is not None
FA = FX.extract(la_docs, site, isz)
# literature-free anchors
occ = collections.defaultdict(lambda: dict(z=set(), clay=0, sites=set()))
for d in la_docs:
    for t in d.tokens:
        if t.kind.value == "word" and "-" in t.text:
            o = occ[t.text]; o["sites"].add(site(d.id))
            if isz(d.id): o["z"].add(d.id)
            else: o["clay"] += 1
def adapt(w):
    s = nm(w).split("-"); m = re.match(r"^([A-Z]*?)([AEIOU])$", s[-1])
    return {"-".join(s[:-1] + [m.group(1) + v]) for v in "OA"} if m else set()
LF = {}
for w in FA:
    W = nm(w)
    if W in lbplaces: LF[w] = "place"
    elif W in lbnames or adapt(w) & lbnames: LF[w] = "person"
LF["KU-RO"] = "transaction"
for w, o in occ.items():
    if len(o["z"]) >= 3 and len(o["sites"]) >= 2 and o["clay"] == 0 and w in FA: LF[w] = "religious"
PUB = {w: k for w, (k, s) in anchors().items() if w in FA}
values = {f: sorted({F[w][f] for F in (FA, FB) for w in F}) for f in FX.FACTORS}
T_lb, n_lb = FX.table(FB, gold)
def loo(anc):
    ok = 0
    for w, k in anc.items():
        rest = {x: y for x, y in anc.items() if x != w}; T_la, n_la = FX.table(FA, rest); P = FX.probs(T_lb, n_lb, T_la, n_la, FX.M_FIXED, values)
        nn = collections.Counter(rest.values()); prior = {kk: (nn[kk] + 1) / (len(rest) + len(FX.KINDS)) for kk in FX.KINDS}
        po = FX.posterior(FA[w], P, prior); ok += max(po, key=po.get) == k
    return round(ok / len(anc), 3), round(max(collections.Counter(anc.values()).values()) / len(anc), 3)
def lexicon(anc):
    T_la, n_la = FX.table(FA, anc); P = FX.probs(T_lb, n_lb, T_la, n_la, FX.M_FIXED, values)
    nn = collections.Counter(anc.values()); prior = {k: (nn[k] + 1) / (len(anc) + len(FX.KINDS)) for k in FX.KINDS}
    out = {}
    for w in FA:
        po = FX.posterior(FA[w], P, prior); b = max(po, key=po.get); out[w] = (b, po[b])
    return out
LX_pub, LX_lf = lexicon(PUB), lexicon(LF)
hi_pub = {w for w, (k, p) in LX_pub.items() if p >= .8 and w not in PUB}
agree = sum(LX_lf[w][0] == LX_pub[w][0] for w in hi_pub)
# cross-check: literature-free model scored on the published anchors it did not use
lf_on_pub = [(w, k, LX_lf[w][0]) for w, k in PUB.items() if w not in LF]
out = dict(
    literature_free_anchors=dict(n=len(LF), kinds=dict(collections.Counter(LF.values())), words=LF),
    published_anchors=dict(n=len(PUB), kinds=dict(collections.Counter(PUB.values()))),
    overlap=sorted(set(LF) & set(PUB)), same_kind_on_overlap=sum(LF[w] == PUB[w] for w in set(LF) & set(PUB)),
    loo_literature_free=dict(zip(("accuracy", "majority"), loo(LF))), loo_published=dict(zip(("accuracy", "majority"), loo(PUB))),
    lexicon_80plus_published=len(hi_pub), same_kind_in_literature_free_model=agree,
    literature_free_model_on_published_anchors=dict(n=len(lf_on_pub), right=sum(a == b for _, a, b in lf_on_pub),
                                                    by_kind={k: f"{sum(a == b for _, a, b in lf_on_pub if a == k)} of {sum(a == k for _, a, _ in lf_on_pub)}" for k in FX.KINDS},
                                                    majority_kind_share=round(max(collections.Counter(a for _, a, _ in lf_on_pub).values()) / max(len(lf_on_pub), 1), 3)))
json.dump(out, open(ROOT + "/data/litfree.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k != "literature_free_anchors"}, ensure_ascii=False)); print(out["literature_free_anchors"]["kinds"])
