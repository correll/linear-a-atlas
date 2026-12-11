"""Z155 draft check: how many recurring Linear B words each Mycenaean lore rule (data/lore/mycenaean/rules.json) binds,
on the full corpus, from observables only. It does NOT read the answer key: binding counts and overlaps, no kinds, so the
draft lore can be audited and frozen before anything about its accuracy is seen."""
import os, json, re, collections, itertools
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
src = open(ROOT + "/analysis/co/z153_lb_scaling.py").read()
ns = {}; exec(compile(src.split("DOC_IDS = sorted(REC_OF)")[0] + "DOC_IDS = sorted(REC_OF)", "z153", "exec"), ns)   # records only
REC_OF, MEAS, strip = ns["REC_OF"], ns["MEAS"], ns["strip"]
RJ = json.load(open(ROOT + "/data/lore/mycenaean/rules.json")); BF = RJ["blind_families"]
def bfam(g):
    if g is None: return None
    for f, L in BF.items():
        if isinstance(L, list) and g in L: return f
    return "vessel" if g.endswith("VAS") else "unidentified"
# document facts (observables)
docfam, docmax, docgoods = {}, {}, {}
for d, R in REC_OF.items():
    gs = {r["goods"] for r in R if r["goods"]}; docgoods[d] = gs
    docfam[d] = {bfam(g) for g in gs}; vs = [r["v"] for r in R if r["v"] is not None]; docmax[d] = max(vs) if vs else 0
occ = collections.defaultdict(list)
for d, R in REC_OF.items():
    for r in R: occ[r["w"]].append(r)
W = [w for w, O in occ.items() if len({r["doc"] for r in O}) >= 2]
arch = lambda r: r["doc"][:2]
share = lambda O, p: sum(map(p, O)) / len(O)
COND = {
 "R1_people_count": lambda O: share(O, lambda r: bfam(r["goods"]) == "people") >= 0.5,
 "R2_livestock": lambda O: share(O, lambda r: bfam(r["goods"]) == "livestock") >= 0.5,
 "R4_equipment": lambda O: share(O, lambda r: bfam(r["goods"]) in ("vehicle", "armour")) >= 0.5,
 "R5_vessels": lambda O: share(O, lambda r: bfam(r["goods"]) == "vessel") >= 0.5,
 "R6_heading": lambda O: share(O, lambda r: r["slot"] == "heading") >= 0.5,
 "R7_total": lambda O: share(O, lambda r: "sum" in r["flags"]) >= 0.5,
 "R9_cloth": lambda O: share(O, lambda r: bfam(r["goods"]) == "cloth") >= 0.5,
 "R10_offerings": lambda O: share(O, lambda r: r["slot"] == "entry" and len(docfam[r["doc"]] - {None}) >= 3 and docmax[r["doc"]] <= 10) >= 0.5,
 "R11_both_archives": lambda O: len({arch(r) for r in O}) == 2,
 "R12_many_goods": lambda O: len({bfam(r["goods"]) for r in O if r["goods"]}) >= 3,
 "I1_bronze": lambda O: share(O, lambda r: r["goods"] == "AES") >= 0.5,
 "I2_land": lambda O: share(O, lambda r: docgoods[r["doc"]] == {"GRA"}) >= 0.5,
 "I3_people_groups": lambda O: share(O, lambda r: r["goods"] in ("VIR", "MUL")) >= 0.5,
 "I4_offerings": lambda O: share(O, lambda r: r["slot"] == "entry" and len(docgoods[r["doc"]]) >= 3 and docmax[r["doc"]] <= 10) >= 0.5,
 "I5_perfume": lambda O: share(O, lambda r: {"OLE", "AROM"} <= docgoods[r["doc"]]) >= 0.5,
}
B = {k: {w for w in W if f(occ[w])} for k, f in COND.items()}
blind = [k for k in B if k.startswith("R")]
anyb = set().union(*(B[k] for k in blind)); anyi = set().union(*(B[k] for k in B if k != "R1_people_count"))
out = dict(recurring_words=len(W), bound={k: len(v) for k, v in B.items()}, bound_by_any_blind_rule=len(anyb), bound_by_any_informed_rule=len(anyi),
           blind_words_with_2plus_rules=sum(sum(w in B[k] for k in blind) >= 2 for w in W),
           overlaps={f"{a}&{b}": len(B[a] & B[b]) for a, b in itertools.combinations(blind, 2) if B[a] & B[b]},
           unidentified_share_of_goods_occurrences=round(sum(bfam(r["goods"]) == "unidentified" for O in occ.values() for r in O if r["goods"]) / sum(1 for O in occ.values() for r in O if r["goods"]), 3))
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/lore/mycenaean/binding_counts.json", "w"), indent=1)
