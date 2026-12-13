"""Z221 (data/z221_key.json): readings of the 10 long votive inscriptions from the Z220 posteriors (arms K = with known-word
priors, N = without). Writes data/z221_readings.json and data/z221_result.json."""
import os, json, math, collections
import numpy as np
from scipy.stats import mannwhitneyu
ROOT = os.environ["ATLAS_ROOT"]
KEY = json.load(open(ROOT + "/data/z221_key.json"))
M = json.load(open(ROOT + "/data/_scratch/z220_meta.json")); W, CON, KINDS = M["W"], M["concepts"], M["kinds"]; WI = {w: i for i, w in enumerate(W)}
KN = json.load(open(ROOT + "/data/lore/known_words_z217.json"))["words"]
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
Z = {t: np.load(ROOT + f"/data/_scratch/z220_{t}.npz") for t in ("known", "noknown")}
kof = Z["known"]["kof"]; RELK = KINDS.index("religious"); PLK = KINDS.index("place")
FAM = {m: canon for canon, ms in KEY["variant_families"].items() if canon != "note" for m in ms}
FIXED = [c for c in KEY["variant_families"] if c != "note"]
SLOT2 = ["JA-DI-KI-TU", "TU-RU-SA", "A-DI-KI-TE-TE", "A-DI-KI-TE", "O-SU-QA-RE", "A-RE-PI-RE-NA"]

def logpost(word, arm, members):
    """log posterior over concepts for a word or (for a formula family) the pooled family."""
    t = "known" if arm == "K" else "noknown"
    if word in FAM:
        canon = FAM[word]; fam = [x for x in KEY["variant_families"][canon] if x in WI and x in members]
        base = canon if canon in WI else fam[0]
        lq = np.log(np.maximum(Z[t]["q"][WI[base]], 1e-300))
        for x in fam:
            if x == base: continue
            lq = lq + np.log(np.maximum(Z["noknown"]["q"][WI[x]], 1e-300)) - Z["noknown"]["lp"][WI[x]]
    else:
        lq = np.log(np.maximum(Z[t]["q"][WI[word]], 1e-300))
    lq = lq - lq.max(); p = np.exp(lq); p /= p.sum()
    return np.log(np.maximum(p, 1e-300))

def lp_of(word, arm):
    return Z["known" if arm == "K" else "noknown"]["lp"][WI[FAM.get(word, word) if FAM.get(word, word) in WI else word]]

def word_info(word, arm, members):
    lq = logpost(word, arm, members); p = np.exp(lq); lp = lp_of(word, arm); pr = np.exp(lp)
    kp = np.array([p[kof == k].sum() for k in range(len(KINDS))]); kpr = np.array([pr[kof == k].sum() for k in range(len(KINDS))])
    top = np.argsort(-p)[:3]; j = top[0]; k = kof[j]
    wkl = float(np.log(p[j] / kp[k]) - np.log(pr[j] / kpr[k]))
    return dict(word=word, family=FAM.get(word), known=word in KN, kind=KINDS[int(np.argmax(kp))],
                kinds={KINDS[i]: round(float(kp[i]), 3) for i in np.argsort(-kp)[:3]},
                top=[(CON[i], round(float(p[i]), 3)) for i in top], within_kind_lift=round(wkl, 2),
                backed="EVIDENCE" if wkl >= 0.5 else "prior-only"), lq

def kbest(units, k=5, width=3000, top=15):
    """units: list of log-posterior vectors (one per distinct family/word); all-different concepts."""
    beams = [(0.0, ())]
    for lq in units:
        cand = np.argsort(-lq)[:top]; nb = []
        for s, a in beams:
            for c in cand:
                if c in a: continue
                nb.append((s + lq[c], a + (int(c),)))
        nb.sort(key=lambda x: -x[0]); beams = nb[:width]
    return beams[:k]

out, perword = {}, collections.defaultdict(dict)
for ins in KEY["inscriptions"]:
    o = O[ins]; words = o["words"].split(); members = set(words); rec = dict(site=o["site"], object=o["object"], words=words)
    for arm in ("K", "N"):
        infos, units, uidx = [], [], {}
        for w in words:
            inf, lq = word_info(w, arm, members); infos.append(inf); perword[arm][(ins, w)] = inf
            key = FAM.get(w, w)
            if key not in uidx: uidx[key] = len(units); units.append(lq)
        best = kbest(units)
        tot = None
        readings = []
        for s, a in best:
            readings.append(dict(logp=round(float(s), 2), gloss=[CON[a[uidx[FAM.get(w, w)]]] for w in words]))
        rec[arm] = dict(words=infos, kbest=readings)
    out[ins] = rec
json.dump(dict(note="Z221 hypotheses for the 10 long votive inscriptions. Arm K uses known-word priors (published proposals); arm N does not. "
               "'prior-only' = the concept is the within-kind prior's choice, not supported by evidence. Not findings.", readings=out),
          open(ROOT + "/data/z221_readings.json", "w"), indent=1, ensure_ascii=False)

# ---- predictions
res = {}
def fam_rel(arm):
    r = {}
    for c in FIXED:
        v = [inf["kinds"].get("religious", 0.0) for (ins, w), inf in perword[arm].items() if inf["family"] == c]
        r[c] = round(float(np.mean(v)), 3) if v else None
    return r
k_rel, n_rel = fam_rel("K"), fam_rel("N")
res["P1"] = dict(rel=k_rel, holds=all(v is not None and v >= 0.8 for v in k_rel.values()))
res["P2"] = dict(rel=n_rel, holds=sum(v is not None and v >= 0.5 for v in n_rel.values()) >= 4)
backed = {c: [inf["backed"] for (ins, w), inf in perword["K"].items() if inf["family"] == c] for c in FIXED}
nb = sum(any(b == "EVIDENCE" for b in v) for v in backed.values())
res["P3"] = dict(evidence_backed_families=nb, detail={c: sorted(set(v)) for c, v in backed.items()},
                 top_concepts={c: sorted({inf["top"][0][0] for (ins, w), inf in perword["K"].items() if inf["family"] == c}) for c in FIXED}, holds=nb <= 1)
s2, other = [], []
for (ins, w), inf in perword["N"].items():
    if inf["family"]: continue
    pl = None
    lq = logpost(w, "N", set()); p = np.exp(lq); pl = float(p[kof == PLK].sum())
    (s2 if w in SLOT2 else other).append((w, pl))
u = mannwhitneyu([x for _, x in s2], [x for _, x in other], alternative="greater")
res["P4_check"] = dict(slot2=[(w, round(x, 3)) for w, x in s2], other_mean=round(float(np.mean([x for _, x in other])), 3), n_other=len(other),
                       slot2_mean=round(float(np.mean([x for _, x in s2])), 3), p=float(u.pvalue), holds=u.pvalue < 0.05)
nf = [(ins, w) for (ins, w), inf in perword["K"].items() if not inf["family"]]
agree = sum(perword["K"][x]["kind"] == perword["N"][x]["kind"] for x in nf)
res["P5"] = dict(non_formula_words=len(nf), same_kind=agree, holds=agree <= len(nf) / 2,
                 changes=[(ins, w, perword["K"][(ins, w)]["kind"], perword["N"][(ins, w)]["kind"]) for ins, w in nf if perword["K"][(ins, w)]["kind"] != perword["N"][(ins, w)]["kind"]])
json.dump(res, open(ROOT + "/data/z221_result.json", "w"), indent=1, ensure_ascii=False, default=lambda x: bool(x) if isinstance(x, np.bool_) else float(x))
print(json.dumps(res, indent=1, ensure_ascii=False, default=lambda x: bool(x) if isinstance(x, np.bool_) else float(x))[:5000])
