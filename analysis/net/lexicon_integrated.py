"""Literature-free integrated lexicon: every Linear A word gets a calibrated kind (person / place / transaction /
religious / other) from all channels (text statistics, network, geography, context, scribal hands), likelihoods
learned on Linear B and shrunk toward Linear A's literature-free anchors (data/litfree.json), temperature 1.5.
Reliability: on Linear B (5-fold, same model) the share right among words given p >= 0.8 / 0.9.
Writes data/lexicon_integrated.json."""
import os, sys, json, re, math, random, collections
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
src = open(ROOT + "/analysis/net/channel_ablation.py").read().split("COMBOS =")[0]; ns = {"__name__": "ca"}; exec(compile(src, "ca", "exec"), ns)
import aegean
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
KINDS, CH = ns["KINDS"], ns["CH"]; FE = [f for c in "SNGCP" for f in CH[c]]; T_ = 1.5
def temper(p): q = {k: v ** (1 / T_) for k, v in p.items()}; z = sum(q.values()); return {k: v / z for k, v in q.items()}
lb_docs = [d for d in aegean.load("damos") if d.id[:2] in ns["LBXY"]]
FB, NBB = ns["extract"](lb_docs, lambda d: d.id[:2], lambda s: ns["LBXY"].get(s), lambda d: " Z" in d.id, lambda d: "palace")
gold = {w: ns["MAP_LB"][k] for w, k in {**SERIES_GOLD, **GOLD}.items() if k in ns["MAP_LB"] and w in FB}
# reliability on Linear B
W = sorted(gold); random.Random(4).shuffle(W); folds = [W[i::5] for i in range(5)]; rows = []
for k in range(5):
    te = set(folds[k]); tr = {w: gold[w] for w in gold if w not in te}; ns["add_listnb"](FB, NBB, tr)
    vals = {f: sorted({FB[w][f] for w in FB}) for f in FE}; T, n = ns["tables"](FB, tr, FE); P = ns["probs"](T, n, None, None, 0, vals, FE)
    pr = {kk: (n[kk] + 1) / (sum(n.values()) + 5) for kk in KINDS}
    for w in te:
        p = temper(ns["post"](FB[w], P, pr, FE)); b = max(p, key=p.get); rows.append((p[b], b == gold[w], gold[w], b))
rel = {}
for lo in (.5, .7, .8, .9):
    R = [r for r in rows if r[0] >= lo]; rel[f">={lo}"] = dict(share=round(len(R) / len(rows), 3), accuracy=round(sum(r[1] for r in R) / max(len(R), 1), 3))
nonperson = [r for r in rows if r[3] != "person" and r[0] >= .8]; rel["non-person calls >=0.8"] = dict(n=len(nonperson), accuracy=round(sum(r[1] for r in nonperson) / max(len(nonperson), 1), 3))
print("Linear B reliability", rel)
# Linear A
ns["add_listnb"](FB, NBB, gold); SITES = ns["SITES"]
la_docs = list(aegean.load("lineara"))
FA, NBA = ns["extract"](la_docs, lambda d: d.meta.site, lambda s: (SITES[s]["lat"], SITES[s]["lon"]) if s in SITES and SITES[s].get("lat") is not None else None,
                         lambda d: re.search(r"[A-Z]Z[a-g]", d.id) is not None, lambda d: ns["ctype"](SITES.get(d.meta.site, {}).get("site_type")))
for w in FB: FB[w]["context"] = "palace"
ANC = {w: k for w, k in json.load(open(ROOT + "/data/litfree.json"))["literature_free_anchors"]["words"].items() if w in FA}
ns["add_listnb"](FA, NBA, ANC); vals = {f: sorted({F[x][f] for F in (FA, FB) for x in F}) for f in FE}
Tb, nb_ = ns["tables"](FB, gold, FE); Ta, na = ns["tables"](FA, ANC, FE); P = ns["probs"](Tb, nb_, Ta, na, 10, vals, FE)
nn = collections.Counter(ANC.values()); prior = {k: (nn[k] + 1) / (len(ANC) + 5) for k in KINDS}
lex = {}
for w in FA:
    p = temper(ns["post"](FA[w], P, prior, FE)); b = max(p, key=p.get)
    lex[w] = dict(kind=b, p=round(p[b], 3), anchor=ANC.get(w), features=FA[w])
hi = {w: v for w, v in lex.items() if v["p"] >= .8 and not v["anchor"]}
out = dict(linear_b_reliability=rel, anchors=len(ANC), words=len(lex), at_80=len(hi), kinds_at_80=dict(collections.Counter(v["kind"] for v in hi.values())),
           non_person_at_80=sorted([(w, v["kind"], v["p"]) for w, v in hi.items() if v["kind"] != "person"], key=lambda x: -x[2]), lexicon=lex)
json.dump(out, open(ROOT + "/data/lexicon_integrated.json", "w"), indent=1, ensure_ascii=False)
print(out["words"], out["at_80"], out["kinds_at_80"]); print(out["non_person_at_80"][:30])
