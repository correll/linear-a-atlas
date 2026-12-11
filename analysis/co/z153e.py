"""Z153e (pre-registered in data/z153e_key.json, commit 62874ed, before this ran): Linear A class-level lore
(z147_factors.py: U3, L47, G02, U10; same conditions, concepts and weights) applied to Linear B inside each subsample.
Primary model: the Z153 EM model with word lore + class lore; secondary: anchors-only with class lore as a prior.
Ceilings at c = 1.0 (em oracle, anchors leave-one-out, rules only). Writes data/_scratch/z153e_*.json."""
import os, sys, json, time, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z153_lb_scaling as Z
from z153c import lore_rows, kind_of
import z153d as D
ROOT = Z.ROOT; NK = len(Z.KINDS)
CON = json.load(open(ROOT + "/data/lore_statements.json"))["concepts"]; ACC = CON["accounts"]
GOODS = [c for c in ACC if c.startswith("food:")] + ["animal", "cloth/wool", "vessel", "metal", "aromatic"]
PARTY = ["person", "official", "workers", "place", "townsfolk"]
TX = ["received", "delivered", "allotted", "owed", "of which", "contributed", "total", "assessment", "balance"]
RULES = [("U3_entries", PARTY + GOODS, 1.0), ("L47_heading", TX, 0.5), ("G02_travels", ["official"] + TX, 0.5),
         ("G02_local", ["person", "place", "townsfolk"], 0.5), ("U10_wool", ["cloth/wool", "person", "workers", "official", "place"], 1.0)]

def class_lore(docs, W):
    uses = collections.defaultdict(list)
    for d in docs:
        for r in Z.REC_OF[d]: uses[r["w"]].append(r)
    UC = np.zeros((len(W), Z.C)); fired = collections.Counter()
    for i, w in enumerate(W):
        O = uses[w]; n = len(O); sites = {r["doc"][:2] for r in O}
        cond = {"U3_entries": sum(r["slot"] == "entry" for r in O) / n >= 0.5,   # all Linear B documents here are tablets
                "L47_heading": sum(r["slot"] == "heading" for r in O) / n >= 0.5,
                "G02_travels": len(sites) >= 2, "G02_local": len(sites) == 1,
                "U10_wool": sum(r["fam"] == "wool" for r in O) / n >= 0.5}
        for name, cs, wt in RULES:
            if cond[name]: UC[i, [Z.CI[c] for c in cs]] += wt; fired[name] += 1
    return UC, fired

def draws(c, seed, f):
    rng = np.random.default_rng(1000 * seed + int(round(100 * c)))
    docs = Z.DOC_IDS if c >= 1.0 else sorted(rng.choice(Z.DOC_IDS, int(round(c * len(Z.DOC_IDS))), replace=False).tolist())
    B = Z.build(docs); W = B["W"]; keyw = [w for w in W if w in Z.GKIND]
    lr = np.random.default_rng(10_000 + 1000 * seed + int(round(100 * c)) + int(round(1000 * f)))
    order = lr.permutation(len(keyw)); nl = int(round(f * len(keyw)))
    lore = [keyw[i] for i in order[:nl]]; ls = set(lore)
    return docs, B, keyw, lore, [w for w in keyw if w not in ls]

def score(q, WI, held):
    hn = [w for w in held if w in Z.GCON and Z.GCON[w] != "place"]
    return dict(kind_accuracy=float(np.mean([kind_of(q, WI[w]) == Z.GKIND[w] for w in held])),
                majority_kind=collections.Counter(Z.GKIND[w] for w in held).most_common(1)[0][1] / len(held),
                concept_accuracy_nonplace=float(np.mean([Z.CONCEPTS[q[WI[w]].argmax()] == Z.GCON[w] for w in hn])) if hn else None,
                majority_concept_nonplace=collections.Counter(Z.GCON[w] for w in hn).most_common(1)[0][1] / len(hn) if hn else None)

def cell(c, seed, f, model):
    docs, B, keyw, lore, held = draws(c, seed, f); W, WI = B["W"], B["WI"]
    UC, fired = class_lore(docs, W); Q0 = lore_rows(W, WI, lore)
    if model == "em":
        q = Z.fit(B, Q0 * 0 + (Q0 > 0) * 1.0 + UC, seed)     # +1 on each lore word's lore set, as Z153, plus class lore
    else:
        isL = np.zeros(len(W)); isL[[WI[w] for w in lore]] = 1
        q = D.fit(B, Q0, isL, {}, [], avg=False, UC=UC)
    return dict(c=c, seed=seed, f=f, model=model, recurring_occurrences=B["nocc"], held_out=len(held), fired=dict(fired), **score(q, WI, held))

def ceilings():
    docs, B, keyw, _, _ = draws(1.0, 0, 0.0); W, WI = B["W"], B["WI"]
    UC, fired = class_lore(docs, W); Q0 = lore_rows(W, WI, keyw); out = dict(fired_full=dict(fired))
    acc = lambda q, L: round(float(np.mean([kind_of(q, WI[w]) == Z.GKIND[w] for w in L])), 3)
    def bykind(q, L): return {k: f"{sum(kind_of(q, WI[w]) == k for w in L if Z.GKIND[w] == k)}/{sum(Z.GKIND[w] == k for w in L)}" for k in Z.KINDS}
    q = Z.fit(B, (Q0 > 0) * 1.0 + UC, 0); out["em_oracle"] = dict(kind_accuracy=acc(q, keyw), by_kind=bykind(q, keyw))
    S = Z.LP0[None, :] + UC; qr = np.exp(S - S.max(1, keepdims=True)); qr /= qr.sum(1, keepdims=True)
    out["rules_only"] = dict(kind_accuracy=acc(qr, keyw), by_kind=bykind(qr, keyw))
    hits = []
    for w in keyw:
        isL = np.zeros(len(W)); isL[[WI[x] for x in keyw if x != w]] = 1
        hits.append(kind_of(D.fit(B, Q0, isL, {}, [], avg=False, UC=UC), WI[w]) == Z.GKIND[w])
    out["anchors_loo"] = dict(kind_accuracy=round(float(np.mean(hits)), 3))
    out["majority_kind"] = round(collections.Counter(Z.GKIND[w] for w in keyw).most_common(1)[0][1] / len(keyw), 3)
    return out

if __name__ == "__main__":
    t0 = time.time()
    CE = ceilings(); print("ceilings", json.dumps(CE), flush=True)
    json.dump(CE, open(ROOT + "/data/_scratch/z153e_ceiling.json", "w"), indent=1)
    cells = []
    for model, FS in (("em", (0.0, 0.1, 0.25, 0.5)), ("anchors", (0.1, 0.25, 0.5))):
        for c in (0.1, 0.25, 0.5, 1.0):
            for seed in (0, 1, 2):
                for f in FS: cells.append(cell(c, seed, f, model))
    json.dump(dict(key="data/z153e_key.json", cells=cells), open(ROOT + "/data/_scratch/z153e_cells.json", "w"), indent=1)
    print(f"done {time.time()-t0:.0f}s")
