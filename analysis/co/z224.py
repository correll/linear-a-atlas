"""Z224 (data/z224_key.json): the Z148 dedication-slot template.
'python z224.py fit'    -> data/_scratch/z224_noslot35.npz (Z223 amended model without the slot3-5 signatures; run with NO_SOFTREG=1)
'python z224.py report' -> data/z224_result.json"""
import os, sys, json, collections
os.environ["Z147_DATA"] = "/data/_scratch/z217_data.json"; os.environ["Z147_FACTORS"] = "/data/_scratch/z217_factors.json"
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
if sys.argv[1] == "fit":
    assert os.environ.get("NO_SOFTREG") == "1"
    import z218_model as Q, z219_model as V, z147_model as m
    Q.setup(False, True, "clues"); V.install("wide")
    p = m.ROOT + "/data/_scratch/z148_signatures.json"; S = json.load(open(p))
    for s in ("slot3", "slot4", "slot5"):
        S["match"].pop(s, None)
        for w in S["counts"]: S["counts"][w].pop(s, None)
    json.dump(S, open(p, "w"))
    relig = frozenset(o["doc"] for o in m.D["occ"] if o["reg"] == "relig")
    r = m.fit(sig=True, no_pairs=True, gibbs=False, drop_docs=relig)
    np.savez(ROOT + "/data/_scratch/z224_noslot35.npz", q=r["q"], kof=m.KOF, sigpath=p); sys.exit()
import formula_template as T
O, F = T.O, T.F
FAMS = {c: {m for m, k in T.FIX.items() if k == c} | {c} for c in T.CANON}
famof = lambda w: next((c for c, s in FAMS.items() if w in s), None)
EXPECT = {3: {"JA-SA-SA-RA-ME"}, 4: {"U-NA-KA-NA-SI"}, 5: {"I-PI-NA-MA", "SI-RU-TE"}}
slots = collections.defaultdict(list)
for i in T.INS:
    ws = O[i]["words"].split(); verb = None
    for n, w in enumerate(ws):
        if "I-*301" in w and verb is None: verb = n; continue
        if verb is not None and 2 <= n - verb + 1 <= 6: slots[min(n - verb + 1, 5)].append((i, w, famof(w)))
res = {"slot_fill": {k: [(i, w, f) for i, w, f in v] for k, v in sorted(slots.items())}}
t1 = {}
for k, exp in EXPECT.items():
    ins = {}
    for i, w, f in slots[k]: ins.setdefault(i, set()).add(f)
    t1[k] = dict(inscriptions=len(ins), with_expected=sum(bool(s & exp) for s in ins.values()), share=round(sum(bool(s & exp) for s in ins.values()) / max(len(ins), 1), 3))
res["T1_consistency"] = t1; res["P1"] = dict(holds=any(v["share"] < 0.8 for v in t1.values()))
# T2: site spread of the commonest slot-3 family vs personal-name candidates
c3 = collections.Counter(f or w for i, w, f in slots[3]); top3 = c3.most_common(1)[0][0] if c3 else None
sites_of = collections.defaultdict(set)
for o in O.values():
    for w in (o.get("words") or "").split(): sites_of[w].add(o["site"])
fam_sites = set().union(*[sites_of[w] for w in FAMS.get(top3, {top3})])
cribs = set()
for k, v in json.load(open(ROOT + "/data/name_cribs.json")).items():
    if isinstance(v, dict):
        for p in v.get("pairs", []):
            if (p[2] or "person") == "person": cribs.add(p[0])
fg = json.load(open(ROOT + "/data/fg_calibrated_la.json"))["words"]
fgn = {w for w, e in fg.items() if e.get("cls") == "person" and e.get("p_cal", 0) >= 0.8}
def share(names):
    n = [len(sites_of[w]) for w in names if w in sites_of]
    return dict(n=len(n), share_at_or_above=round(float(np.mean([x >= len(fam_sites) for x in n])), 4) if n else None, max_sites=max(n) if n else None,
                at_3plus=int(sum(x >= 3 for x in n)))
res["T2_offerer_spread"] = dict(slot3_commonest=top3, slot3_counts=dict(c3), family_sites=sorted(fam_sites), n_sites=len(fam_sites),
                                fg_names_0_8=share(fgn), crib_persons=share(cribs), fg_caveat="fg_calibrated_la classes rest partly on word length (G14 retraction); the crib list is the cleaner set")
res["P2"] = dict(holds=all(s["share_at_or_above"] is not None and s["share_at_or_above"] < 0.05 for s in (share(fgn), share(cribs))), code_fix="first report run treated a share of 0.0 as missing (0.0 or 1); fixed, nothing else changed")
# T3: ablation
A = np.load(ROOT + "/data/_scratch/z224_noslot35.npz"); B = np.load(ROOT + "/data/_scratch/z223_R_a1.npz"); kof = A["kof"]
def desc(q, w):
    p = q[T.WI[w]]; top = np.argsort(-p)[:2]; kp = {T.KINDS[k]: round(float(p[kof == k].sum()), 3) for k in range(len(T.KINDS))}
    return dict(top=[(T.CON[c], round(float(p[c]), 3)) for c in top], place=kp["place"], kind=max(kp, key=kp.get))
t3 = {}
for w in ["JA-SA-SA-RA-ME", "U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE", "A-TA-I-*301-WA-JA", "JA-DI-KI-TU", "TU-RU-SA", "A-DI-KI-TE", "A-DI-KI-TE-TE", "I-DA-MI", "O-SU-QA-RE"]:
    t3[w] = dict(with_slots=desc(B["q"], w), without=desc(A["q"], w))
fixed = ["JA-SA-SA-RA-ME", "U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE"]; places = ["JA-DI-KI-TU", "TU-RU-SA", "A-DI-KI-TE", "A-DI-KI-TE-TE", "I-DA-MI"]
res["T3_ablation"] = t3
res["P3"] = dict(fixed_max_concept_without=max(t3[w]["without"]["top"][0][1] for w in fixed), place_change_max=round(max(abs(t3[w]["with_slots"]["place"] - t3[w]["without"]["place"]) for w in places), 3))
res["P3"]["holds"] = res["P3"]["fixed_max_concept_without"] <= 0.5 and res["P3"]["place_change_max"] < 0.05
json.dump(res, open(ROOT + "/data/z224_result.json", "w"), indent=1, ensure_ascii=False, default=lambda x: bool(x) if isinstance(x, np.bool_) else str(x))
print(json.dumps({k: v for k, v in res.items() if k != "slot_fill"}, indent=1, ensure_ascii=False, default=lambda x: bool(x) if isinstance(x, np.bool_) else str(x)))
for k, v in res["slot_fill"].items(): print(k, [w for _, w, _ in v])
