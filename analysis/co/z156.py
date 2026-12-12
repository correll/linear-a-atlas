"""Z156 (pre-registered in data/z156_key.json, commit d34ea07, before this ran): the Z155 method on ED IIIb Sumerian
administrative tablets with the Sumerian lore repository (data/lore/sumerian/). Arms: blind em (primary), blind anchors,
informed em. Writes data/_scratch/z156_*.json."""
import os, sys, json, time, math, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import z153_lb_scaling as Z
import z153d as D
from z153c import kind_of
import z156_sux_corpus as S
import sux_gold as G
ROOT = Z.ROOT; LD = ROOT + "/data/lore/sumerian/"
DOCS, LEM = S.load(); REC = {t: S.records(t, d) for t, d in DOCS.items()}
Z.REC_OF = REC; Z.DOC_IDS = sorted(REC)
_td = collections.defaultdict(set)
for R in REC.values():
    for r in R: _td[r["w"]].add(r["doc"])
GK, GC = G.build_key(LEM, [w for w in _td if len(_td[w]) >= 2]); Z.GKIND = GK
MC = json.load(open(LD + "concepts.json"))["concepts"]; RULES = {r["id"]: r for r in json.load(open(LD + "rules.json"))["rules"]}
ARM_RULES = {"blind": ["R1_people_count", "R2_livestock", "R5_vessels", "R6_heading", "R7_total", "R9_cloth", "R10_offerings", "R11_several_archives", "R12_many_goods", "R13_after_goods"]}
ARM_RULES["informed"] = ARM_RULES["blind"] + ["I1_closing_line", "I3_rations", "I4_offerings"]
FAMS = ["grain", "food", "livestock", "people", "wool", "cloth", "metal", "vessel", "wood", "reed", "none"]
DOCF = {d: {r["bfam"] for r in R if r["goods"]} for d, R in REC.items()}
DOCMAX = {d: max([r["v"] for r in R if r["v"] is not None], default=0) for d, R in REC.items()}

def configure():
    Z.CONCEPTS = [c["id"] for c in MC]; Z.CI = {c: i for i, c in enumerate(Z.CONCEPTS)}; Z.C = len(Z.CONCEPTS)
    Z.KOF = np.array([Z.KI[c["kind"]] for c in MC])
    kc = collections.Counter(Z.KOF.tolist()); Z.LP0 = np.array([-math.log(5) - math.log(kc[Z.KOF[c]]) for c in range(Z.C)])
    Z.MATCH = {"sum": ["total"], "after_sum": ["owed"], "head_nosum": ["assessed"],
               "goodsign": ["foodstuff", "animal", "textile", "metal_object", "vessel", "vehicle", "weapon_armour"]}
    Z.SN = list(Z.MATCH); Z.MM = np.zeros((len(Z.SN), Z.C), bool)
    for s_, nm in enumerate(Z.SN): Z.MM[s_, [Z.CI[c] for c in Z.MATCH[nm]]] = True
    Z.FEATS = [("slot", ["heading", "entry_line", "goods_adjacent", "attached", "last"]), ("nb", ["none", "1", "2-9", "10-99", "100+"]), ("bfam", FAMS)]

def bonus(concepts, w):
    v = np.zeros(Z.C); Sx = set(concepts)
    for k in {Z.KOF[Z.CI[c]] for c in Sx}:
        n = int((Z.KOF == k).sum()); m = sum(Z.KOF[Z.CI[c]] == k for c in Sx)
        v[[Z.CI[c] for c in Sx if Z.KOF[Z.CI[c]] == k]] = math.log((n * math.exp(w) - n + m) / m)
    return v
share = lambda O, p: sum(map(p, O)) / len(O)
COND = {
 "R1_people_count": lambda O: share(O, lambda r: r["bfam"] == "people") >= 0.5,
 "R2_livestock": lambda O: share(O, lambda r: r["bfam"] == "livestock") >= 0.5,
 "R5_vessels": lambda O: share(O, lambda r: r["bfam"] == "vessel") >= 0.5,
 "R6_heading": lambda O: share(O, lambda r: r["slot"] == "heading") >= 0.5,
 "R7_total": lambda O: share(O, lambda r: "sum" in r["flags"]) >= 0.5,
 "R9_cloth": lambda O: share(O, lambda r: r["bfam"] in ("cloth", "wool")) >= 0.5,
 "R10_offerings": lambda O: share(O, lambda r: r["v"] is not None and len(DOCF[r["doc"]]) >= 3 and DOCMAX[r["doc"]] <= 10) >= 0.5,
 "R11_several_archives": lambda O: len({r["archive"] for r in O} - {"uncertain"}) >= 2,
 "R12_many_goods": lambda O: len({r["bfam"] for r in O if r["goods"]}) >= 3,
 "R13_after_goods": lambda O: share(O, lambda r: r["slot"] == "goods_adjacent") >= 0.5,
 "I1_closing_line": lambda O: share(O, lambda r: r["slot"] == "last") >= 0.5,
 "I3_rations": lambda O: share(O, lambda r: r["bfam"] in ("grain", "food") and "people" in DOCF[r["doc"]]) >= 0.5,
 "I4_offerings": lambda O: share(O, lambda r: r["v"] is not None and {"livestock", "food"} <= DOCF[r["doc"]] and DOCMAX[r["doc"]] <= 10) >= 0.5,
}
def class_rules(docs, W, arm):
    uses = collections.defaultdict(list)
    for d in docs:
        for r in REC[d]: uses[r["w"]].append(r)
    UC = np.zeros((len(W), Z.C)); fired = collections.Counter()
    for rid in ARM_RULES[arm]:
        b = bonus(RULES[rid]["concepts"], RULES[rid]["weight"])
        for i, w in enumerate(W):
            if COND[rid](uses[w]): UC[i] += b; fired[rid] += 1
    return UC, fired

def lore_rows(W, WI, lore):
    Q0 = np.zeros((len(W), Z.C))
    for w in lore:
        if w in GC: Q0[WI[w], Z.CI[GC[w]]] = 1
        else: Q0[WI[w], Z.KOF == Z.KI[GK[w]]] = 1
        Q0[WI[w]] /= Q0[WI[w]].sum()
    return Q0

def draws(c, seed, f):
    rng = np.random.default_rng(1000 * seed + int(round(1000 * c)))
    docs = Z.DOC_IDS if c >= 1.0 else sorted(rng.choice(Z.DOC_IDS, max(2, int(round(c * len(Z.DOC_IDS)))), replace=False).tolist())
    B = Z.build(docs); W = B["W"]; keyw = [w for w in W if w in GK]
    lr = np.random.default_rng(10_000 + 100_000 * seed + 7 * int(round(1000 * c)) + int(round(1000 * f)))
    order = lr.permutation(len(keyw)); nl = int(round(f * len(keyw)))
    lore = [keyw[i] for i in order[:nl]]; ls = set(lore)
    return docs, B, keyw, lore, [w for w in keyw if w not in ls]

def balanced(q, WI, L):
    rec = collections.defaultdict(list)
    for w in L: rec[GK[w]].append(kind_of(q, WI[w]) == GK[w])
    return float(np.mean([np.mean(v) for v in rec.values()])) if rec else None

def score(q, WI, held):
    if not held: return dict(kind_accuracy=None, majority_kind=None, balanced_accuracy=None, concept_accuracy_nonplace=None, majority_concept_nonplace=None)
    hn = [w for w in held if w in GC and GC[w] != "settlement"]
    return dict(kind_accuracy=float(np.mean([kind_of(q, WI[w]) == GK[w] for w in held])),
                majority_kind=collections.Counter(GK[w] for w in held).most_common(1)[0][1] / len(held), balanced_accuracy=balanced(q, WI, held),
                concept_accuracy_nonplace=float(np.mean([Z.CONCEPTS[q[WI[w]].argmax()] == GC[w] for w in hn])) if hn else None,
                majority_concept_nonplace=collections.Counter(GC[w] for w in hn).most_common(1)[0][1] / len(hn) if hn else None,
                predicted_kinds_held={k: sum(kind_of(q, WI[w]) == k for w in held) for k in Z.KINDS})

def cell(c, seed, f, arm, model):
    docs, B, keyw, lore, held = draws(c, seed, f); W, WI = B["W"], B["WI"]
    UC, fired = class_rules(docs, W, arm); Q0 = lore_rows(W, WI, lore)
    if model == "em": q = Z.fit(B, (Q0 > 0) * 1.0 + UC, seed)
    else:
        isL = np.zeros(len(W)); isL[[WI[w] for w in lore]] = 1
        q = D.fit(B, Q0, isL, {}, [], avg=False, UC=UC)
    return dict(c=c, seed=seed, f=f, arm=arm, model=model, documents=len(docs), recurring_occurrences=B["nocc"], held_out=len(held), fired=dict(fired), **score(q, WI, held))

def ceilings(arm):
    docs, B, keyw, _, _ = draws(1.0, 0, 0.0); W, WI = B["W"], B["WI"]
    UC, fired = class_rules(docs, W, arm); Q0 = lore_rows(W, WI, keyw); out = dict(fired_full=dict(fired))
    acc = lambda q, L: round(float(np.mean([kind_of(q, WI[w]) == GK[w] for w in L])), 3)
    bykind = lambda q, L: {k: f"{sum(kind_of(q, WI[w]) == k for w in L if GK[w] == k)}/{sum(GK[w] == k for w in L)}" for k in Z.KINDS}
    q = Z.fit(B, (Q0 > 0) * 1.0 + UC, 0); out["em_oracle"] = dict(kind_accuracy=acc(q, keyw), balanced=round(balanced(q, WI, keyw), 3), by_kind=bykind(q, keyw))
    Sx = Z.LP0[None, :] + UC; qr = np.exp(Sx - Sx.max(1, keepdims=True)); qr /= qr.sum(1, keepdims=True)
    bound = [w for w in keyw if UC[WI[w]].any()]
    out["rules_only_bound"] = dict(n=len(bound), kind_accuracy=acc(qr, bound), balanced=round(balanced(qr, WI, bound), 3), by_kind=bykind(qr, bound),
                                   majority=round(collections.Counter(GK[w] for w in bound).most_common(1)[0][1] / len(bound), 3))
    rng = np.random.default_rng(156); sample = [keyw[i] for i in rng.choice(len(keyw), 300, replace=False)]; hits = []
    for w in sample:
        isL = np.zeros(len(W)); isL[[WI[x] for x in keyw if x != w]] = 1
        q = D.fit(B, Q0, isL, {}, [], avg=False, UC=UC); hits.append((GK[w], kind_of(q, WI[w]) == GK[w]))
    per = collections.defaultdict(list)
    for k, h in hits: per[k].append(h)
    out["anchors_loo_300"] = dict(kind_accuracy=round(float(np.mean([h for _, h in hits])), 3), balanced=round(float(np.mean([np.mean(v) for v in per.values()])), 3),
                                  by_kind={k: f"{sum(v)}/{len(v)}" for k, v in per.items()})
    out["majority_kind"] = round(collections.Counter(GK[w] for w in keyw).most_common(1)[0][1] / len(keyw), 3)
    return out

if __name__ == "__main__":
    t0 = time.time(); configure(); CE = {}; cells = []
    for arm in ("blind", "informed"):
        CE[arm] = ceilings(arm); print(arm, "ceilings", json.dumps(CE[arm]), f"{time.time()-t0:.0f}s", flush=True)
    json.dump(CE, open(ROOT + "/data/_scratch/z156_ceiling.json", "w"), indent=1)
    KEYG = json.load(open(ROOT + "/data/z156_key.json"))["grid"]
    for arm, model, FS in (("blind", "em", KEYG["f_em"]), ("blind", "anchors", KEYG["f_anchors"]), ("informed", "em", KEYG["f_em"])):
        for c in KEYG["c"]:
            for seed in KEYG["seeds"]:
                for f in FS: cells.append(cell(c, seed, f, arm, model))
        print(arm, model, "done", f"{time.time()-t0:.0f}s", flush=True)
    json.dump(dict(key="data/z156_key.json", cells=cells), open(ROOT + "/data/_scratch/z156_cells.json", "w"), indent=1, ensure_ascii=False)
    print(f"done {time.time()-t0:.0f}s")
