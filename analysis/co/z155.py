"""Z155 (pre-registered in data/z155_key.json, commit 188c5f2, before this ran): Linear B with the frozen Mycenaean lore
(data/lore/mycenaean/). Arms: blind em (primary), blind anchors (secondary), informed em (ceiling arm). The Z153 model
code is reused with its concept set, signatures and features swapped (configure). Writes data/_scratch/z155_*.json."""
import os, sys, json, time, math, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z153_lb_scaling as Z
import z153d as D
from z153c import kind_of
ROOT = Z.ROOT; LD = ROOT + "/data/lore/mycenaean/"
KEY = json.load(open(ROOT + "/data/z155_key.json")); CMAP = {k: v for k, v in KEY["concept_scoring_map"].items() if not k.startswith("_")}
CMAP["place"] = "settlement"
MC = json.load(open(LD + "concepts.json"))["concepts"]; RJ = json.load(open(LD + "rules.json")); BF = RJ["blind_families"]
RULES = {r["id"]: r for r in RJ["rules"]}
ARM_RULES = {"blind": ["R1_people_count", "R2_livestock", "R4_equipment", "R5_vessels", "R6_heading", "R7_total", "R9_cloth", "R10_offerings", "R11_both_archives", "R12_many_goods"]}
ARM_RULES["informed"] = [r for r in ARM_RULES["blind"] if r != "R1_people_count"] + ["I3_people_groups", "I1_bronze", "I2_land", "I4_offerings", "I5_perfume"]
BFAMS = ["people", "livestock", "grain", "vine", "cloth", "vehicle", "armour", "vessel", "unidentified", "none"]
def bfam(g):
    if g is None: return "none"
    for f, L in BF.items():
        if isinstance(L, list) and g in L: return f
    return "vessel" if g.endswith("VAS") else "unidentified"
for R in Z.REC_OF.values():
    for r in R: r["bfam"] = bfam(r["goods"])
DOCGOODS = {d: {r["goods"] for r in R if r["goods"]} for d, R in Z.REC_OF.items()}
DOCBF = {d: {bfam(g) for g in G} for d, G in DOCGOODS.items()}
DOCMAX = {d: max([r["v"] for r in R if r["v"] is not None], default=0) for d, R in Z.REC_OF.items()}
FEATS0 = list(Z.FEATS)

def configure(arm):
    Z.CONCEPTS = [c["id"] for c in MC]; Z.CI = {c: i for i, c in enumerate(Z.CONCEPTS)}; Z.C = len(Z.CONCEPTS)
    Z.KOF = np.array([Z.KI[c["kind"]] for c in MC])
    kc = collections.Counter(Z.KOF.tolist()); Z.LP0 = np.array([-math.log(5) - math.log(kc[Z.KOF[c]]) for c in range(Z.C)])
    Z.MATCH = {"sum": ["total"], "after_sum": ["owed"], "head_nosum": ["assessed"],
               "goodsign": ["foodstuff", "animal", "textile", "metal_object", "vessel", "vehicle", "weapon_armour"]}
    Z.SN = list(Z.MATCH); Z.MM = np.zeros((len(Z.SN), Z.C), bool)
    for s_, nm in enumerate(Z.SN): Z.MM[s_, [Z.CI[c] for c in Z.MATCH[nm]]] = True
    Z.FEATS = FEATS0 if arm == "informed" else [FEATS0[0], FEATS0[1], ("bfam", BFAMS)]

def bonus(concepts, w):
    """Kind-normalised rule term: each covered kind gains prior-mass factor e^w."""
    v = np.zeros(Z.C); S = set(concepts)
    for k in {Z.KOF[Z.CI[c]] for c in S}:
        n = int((Z.KOF == k).sum()); m = sum(Z.KOF[Z.CI[c]] == k for c in S)
        v[[Z.CI[c] for c in S if Z.KOF[Z.CI[c]] == k]] = math.log((n * math.exp(w) - n + m) / m)
    return v

share = lambda O, p: sum(map(p, O)) / len(O)
COND = {
 "R1_people_count": lambda O: share(O, lambda r: r["bfam"] == "people") >= 0.5,
 "R2_livestock": lambda O: share(O, lambda r: r["bfam"] == "livestock") >= 0.5,
 "R4_equipment": lambda O: share(O, lambda r: r["bfam"] in ("vehicle", "armour")) >= 0.5,
 "R5_vessels": lambda O: share(O, lambda r: r["bfam"] == "vessel") >= 0.5,
 "R6_heading": lambda O: share(O, lambda r: r["slot"] == "heading") >= 0.5,
 "R7_total": lambda O: share(O, lambda r: "sum" in r["flags"]) >= 0.5,
 "R9_cloth": lambda O: share(O, lambda r: r["bfam"] == "cloth") >= 0.5,
 "R10_offerings": lambda O: share(O, lambda r: r["slot"] == "entry" and len(DOCBF[r["doc"]]) >= 3 and DOCMAX[r["doc"]] <= 10) >= 0.5,
 "R11_both_archives": lambda O: len({r["doc"][:2] for r in O}) == 2,
 "R12_many_goods": lambda O: len({r["bfam"] for r in O if r["goods"]}) >= 3,
 "I1_bronze": lambda O: share(O, lambda r: r["goods"] == "AES") >= 0.5,
 "I2_land": lambda O: share(O, lambda r: DOCGOODS[r["doc"]] == {"GRA"}) >= 0.5,
 "I3_people_groups": lambda O: share(O, lambda r: r["goods"] in ("VIR", "MUL")) >= 0.5,
 "I4_offerings": lambda O: share(O, lambda r: r["slot"] == "entry" and len(DOCGOODS[r["doc"]]) >= 3 and DOCMAX[r["doc"]] <= 10) >= 0.5,
 "I5_perfume": lambda O: share(O, lambda r: {"OLE", "AROM"} <= DOCGOODS[r["doc"]]) >= 0.5,
}
def class_rules(docs, W, arm):
    uses = collections.defaultdict(list)
    for d in docs:
        for r in Z.REC_OF[d]: uses[r["w"]].append(r)
    UC = np.zeros((len(W), Z.C)); fired = collections.Counter()
    for rid in ARM_RULES[arm]:
        R = RULES[rid]; b = bonus(R["concepts"], R["weight"])
        for i, w in enumerate(W):
            if COND[rid](uses[w]): UC[i] += b; fired[rid] += 1
    return UC, fired

def gcon(w): return CMAP.get(Z.GCON[w]) if w in Z.GCON else None
def lore_rows(W, WI, lore):
    Q0 = np.zeros((len(W), Z.C))
    for w in lore:
        c = gcon(w)
        if c: Q0[WI[w], Z.CI[c]] = 1
        else: Q0[WI[w], Z.KOF == Z.KI[Z.GKIND[w]]] = 1
        Q0[WI[w]] /= Q0[WI[w]].sum()
    return Q0

def draws(c, seed, f):   # identical to Z153e draws
    rng = np.random.default_rng(1000 * seed + int(round(100 * c)))
    docs = Z.DOC_IDS if c >= 1.0 else sorted(rng.choice(Z.DOC_IDS, int(round(c * len(Z.DOC_IDS))), replace=False).tolist())
    B = Z.build(docs); W = B["W"]; keyw = [w for w in W if w in Z.GKIND]
    lr = np.random.default_rng(10_000 + 1000 * seed + int(round(100 * c)) + int(round(1000 * f)))
    order = lr.permutation(len(keyw)); nl = int(round(f * len(keyw)))
    lore = [keyw[i] for i in order[:nl]]; ls = set(lore)
    return docs, B, keyw, lore, [w for w in keyw if w not in ls]

def score(q, WI, held):
    hn = [w for w in held if gcon(w) and gcon(w) != "settlement"]
    return dict(kind_accuracy=float(np.mean([kind_of(q, WI[w]) == Z.GKIND[w] for w in held])),
                majority_kind=collections.Counter(Z.GKIND[w] for w in held).most_common(1)[0][1] / len(held),
                concept_accuracy_nonplace=float(np.mean([Z.CONCEPTS[q[WI[w]].argmax()] == gcon(w) for w in hn])) if hn else None,
                majority_concept_nonplace=collections.Counter(gcon(w) for w in hn).most_common(1)[0][1] / len(hn) if hn else None,
                predicted_kinds_held={k: sum(kind_of(q, WI[w]) == k for w in held) for k in Z.KINDS})

def cell(c, seed, f, arm, model):
    docs, B, keyw, lore, held = draws(c, seed, f); W, WI = B["W"], B["WI"]
    UC, fired = class_rules(docs, W, arm); Q0 = lore_rows(W, WI, lore)
    if model == "em": q = Z.fit(B, (Q0 > 0) * 1.0 + UC, seed)
    else:
        isL = np.zeros(len(W)); isL[[WI[w] for w in lore]] = 1
        q = D.fit(B, Q0, isL, {}, [], avg=False, UC=UC)
    return dict(c=c, seed=seed, f=f, arm=arm, model=model, recurring_occurrences=B["nocc"], held_out=len(held), fired=dict(fired), **score(q, WI, held))

def ceilings(arm):
    docs, B, keyw, _, _ = draws(1.0, 0, 0.0); W, WI = B["W"], B["WI"]
    UC, fired = class_rules(docs, W, arm); Q0 = lore_rows(W, WI, keyw); out = dict(fired_full=dict(fired))
    acc = lambda q, L: round(float(np.mean([kind_of(q, WI[w]) == Z.GKIND[w] for w in L])), 3)
    bykind = lambda q, L: {k: f"{sum(kind_of(q, WI[w]) == k for w in L if Z.GKIND[w] == k)}/{sum(Z.GKIND[w] == k for w in L)}" for k in Z.KINDS}
    q = Z.fit(B, (Q0 > 0) * 1.0 + UC, 0); out["em_oracle"] = dict(kind_accuracy=acc(q, keyw), by_kind=bykind(q, keyw))
    S = Z.LP0[None, :] + UC; qr = np.exp(S - S.max(1, keepdims=True)); qr /= qr.sum(1, keepdims=True)
    bound = [w for w in keyw if UC[WI[w]].any()]
    out["rules_only"] = dict(kind_accuracy=acc(qr, keyw), by_kind=bykind(qr, keyw), bound_key_words=len(bound),
                             accuracy_on_bound=acc(qr, bound) if bound else None,
                             predicted_kinds_all_words={k: int(sum(kind_of(qr, i) == k for i in range(len(W)))) for k in Z.KINDS})
    hits = []
    for w in keyw:
        isL = np.zeros(len(W)); isL[[WI[x] for x in keyw if x != w]] = 1
        hits.append(kind_of(D.fit(B, Q0, isL, {}, [], avg=False, UC=UC), WI[w]) == Z.GKIND[w])
    out["anchors_loo"] = dict(kind_accuracy=round(float(np.mean(hits)), 3))
    out["majority_kind"] = round(collections.Counter(Z.GKIND[w] for w in keyw).most_common(1)[0][1] / len(keyw), 3)
    return out

if __name__ == "__main__":
    t0 = time.time(); CE = {}; cells = []
    for arm in ("blind", "informed"):
        configure(arm); CE[arm] = ceilings(arm); print(arm, "ceilings", json.dumps(CE[arm]), f"{time.time()-t0:.0f}s", flush=True)
    json.dump(CE, open(ROOT + "/data/_scratch/z155_ceiling.json", "w"), indent=1)
    for arm, model, FS in (("blind", "em", (0.0, 0.1, 0.25, 0.5)), ("blind", "anchors", (0.1, 0.25, 0.5)), ("informed", "em", (0.0, 0.1, 0.25, 0.5))):
        configure(arm)
        for c in (0.1, 0.25, 0.5, 1.0):
            for seed in (0, 1, 2):
                for f in FS: cells.append(cell(c, seed, f, arm, model))
        print(arm, model, "done", f"{time.time()-t0:.0f}s", flush=True)
    json.dump(dict(key="data/z155_key.json", cells=cells), open(ROOT + "/data/_scratch/z155_cells.json", "w"), indent=1)
    print(f"done {time.time()-t0:.0f}s")
