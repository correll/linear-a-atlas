"""Z222 (data/z222_key.json): the libation-formula template as a factor, tested leave-one-inscription-out.
Writes data/z222_result.json and data/z222_readings.json."""
import os, json, collections
import numpy as np
from scipy.stats import wilcoxon
ROOT = os.environ["ATLAS_ROOT"]; rng = np.random.default_rng(222)
M = json.load(open(ROOT + "/data/_scratch/z220_meta.json")); W, CON, KINDS = M["W"], M["concepts"], M["kinds"]; WI = {w: i for i, w in enumerate(W)}; CI = {c: i for i, c in enumerate(CON)}
Z = np.load(ROOT + "/data/_scratch/z220_noknown.npz"); q, lp, kof = Z["q"], Z["lp"], Z["kof"]
KN = json.load(open(ROOT + "/data/lore/known_words_z217.json"))["words"]
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
F = json.load(open(ROOT + "/data/formula.json"))
REG = {"person": 0.2, "place": 0.2, "transaction": 0.05, "religious": 0.5, "goods": 0.05}; REGV = np.array([REG[k] for k in KINDS])
CANON = ["A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE"]; ROLE = dict(zip(CANON, ["OPEN", "F2", "F3", "F4", "F5"]))
HAND = {"SI-RU": "SI-RU-TE", "RA-ME": "JA-SA-SA-RA-ME", "U-NA-RU-KA-NA-TI": "U-NA-KA-NA-SI", "U-NA-RU-KA-JA-SI": "U-NA-KA-NA-SI", "JA-SA-U-NA-KA-NA-SI": "U-NA-KA-NA-SI",
        "A-TA-I-*301-DE-KA": "A-TA-I-*301-WA-JA", "I-PI-NA-MI-NA": "I-PI-NA-MA", "A-TA-I-*301-WA-E": "A-TA-I-*301-WA-JA", "SA-SA-RA-ME": "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA": "JA-SA-SA-RA-ME", "U-NA-KA-NA": "U-NA-KA-NA-SI"}
FIX = dict(HAND)
for r in F:
    if r["dist"] <= 1 and r["canon"] in ROLE: FIX.setdefault(r["form"], r["canon"])

def kind_of(w):
    e = KN.get(w)
    if not e: return None
    if "RELIGIOUS" in e["concepts"]: return "religious"
    ks = {KINDS[kof[CI[c]]] for c in e["concepts"] if c in CI}
    return ks.pop() if len(ks) == 1 else None

def align(ws):
    fx = [i for i, w in enumerate(ws) if w in FIX]; out = []
    for i, w in enumerate(ws):
        if w in FIX: out.append(ROLE[FIX[w]]); continue
        if not fx or i < fx[0]: r = "PRE"
        elif i > fx[-1]: r = "END"
        else: r = "MID"
        if i > 0 and ws[i - 1] in FIX and FIX[ws[i - 1]] == CANON[0]: r = "PLACE"
        out.append(r)
    return out

INS = sorted({r["id"] for r in F}); AL = {i: list(zip(O[i]["words"].split(), align(O[i]["words"].split()))) for i in INS}
VAR = [(i, j, w, r) for i in INS for j, (w, r) in enumerate(AL[i]) if r in ("PLACE", "PRE", "MID", "END") and w in WI]
ITEMS = [(i, j, w, r, kind_of(w)) for i, j, w, r in VAR if kind_of(w)]

def theta(roles, hold):
    """roles: dict (ins, j) -> role; learned from inscriptions != hold, excluding hold's word types."""
    hw = {w for w, _ in AL[hold]} if hold else set(); cnt = collections.defaultdict(lambda: np.zeros(len(KINDS)))
    for i, j, w, r in VAR:
        if i == hold or w in hw: continue
        k = kind_of(w)
        if k: cnt[roles[(i, j)]][KINDS.index(k)] += 1
    return {r: (cnt[r] + 2 * REGV) / (cnt[r].sum() + 2) for r in ("PLACE", "PRE", "MID", "END")}

def post(w, arm, th=None, role=None):
    i = WI[w]; l = np.log(np.maximum(q[i], 1e-300)) if arm[0] == "B" else lp[i].copy()
    if th is not None: l = l + np.log(th[role] / REGV)[kof]
    l -= l.max(); p = np.exp(l); p /= p.sum()
    return np.array([p[kof == k].sum() for k in range(len(KINDS))])

def run(roles):
    sc = collections.defaultdict(list); rows = []
    ths = {i: theta(roles, i) for i in INS}
    for i, j, w, r, k in ITEMS:
        rr = roles[(i, j)]; ki = KINDS.index(k); row = dict(ins=i, word=w, role=rr, kind=k)
        for arm in ("B", "BT", "P", "PT"):
            kp = post(w, arm, ths[i] if arm.endswith("T") else None, rr)
            sc[arm].append(float(np.log(max(kp[ki], 1e-300)))); row[arm] = dict(p_true=round(float(kp[ki]), 4), top=KINDS[int(np.argmax(kp))], p_place=round(float(kp[KINDS.index("place")]), 4))
        rows.append(row)
    return {a: np.array(v) for a, v in sc.items()}, rows, ths

roles0 = {(i, j): r for i, j, w, r in VAR}
sc, rows, ths = run(roles0)
res = dict(n_inscriptions=len(INS), n_variable_words=len(VAR), n_items=len(ITEMS), items_by_kind=dict(collections.Counter(k for *_, k in ITEMS)),
           items_by_role=dict(collections.Counter(r for _, _, _, r, _ in ITEMS)))
plc = [x for x in rows if x["role"] == "PLACE" and x["kind"] == "place"]
res["P1"] = dict(place_role_known_places=[(x["ins"], x["word"], x["BT"]["p_place"]) for x in plc], holds=all(x["BT"]["p_place"] < 0.5 for x in plc))
d = sc["PT"] - sc["P"]; w = wilcoxon(d, alternative="greater") if np.any(d != 0) else None
res["P2_check"] = dict(mean_logscore=dict({a: round(float(v.mean()), 3) for a, v in sc.items()}), gain_PT_minus_P=round(float(d.mean()), 3), wilcoxon_p=float(w.pvalue) if w else 1.0,
                       places_top_PT=sum(x["PT"]["top"] == "place" for x in plc), places_top_P=sum(x["P"]["top"] == "place" for x in plc),
                       non_place_items_hurt=[(x["ins"], x["word"], x["role"], x["kind"], x["P"]["p_true"], x["PT"]["p_true"]) for x in rows if x["PT"]["p_true"] < x["P"]["p_true"] - 0.05])
res["P2_check"]["holds"] = res["P2_check"]["wilcoxon_p"] < 0.05 and res["P2_check"]["places_top_PT"] >= 3
full = theta(roles0, None)
res["theta_full"] = {r: {KINDS[k]: round(float(v[k]), 3) for k in range(len(KINDS))} for r, v in full.items()}
res["P3"] = dict(max_dev={r: round(float(np.abs(full[r] - REGV).max()), 3) for r in ("PRE", "MID", "END")}); res["P3"]["holds"] = all(v <= 0.1 for v in res["P3"]["max_dev"].values())
keys = list(roles0); labs = [roles0[k] for k in keys]; gains = []
for _ in range(1000):
    perm = rng.permutation(labs); s, _, _ = run(dict(zip(keys, perm))); gains.append(float((s["PT"] - s["P"]).mean()))
gains = np.array(gains)
res["P4_control"] = dict(true_gain=round(float(d.mean()), 3), shuffled_mean=round(float(gains.mean()), 3), share_below_true=round(float((gains < d.mean()).mean()), 4)); res["P4_control"]["holds"] = res["P4_control"]["share_below_true"] >= 0.95
res["items"] = rows
json.dump(res, open(ROOT + "/data/z222_result.json", "w"), indent=1, ensure_ascii=False)
# readings for the 10 long inscriptions under PT (leave-one-out theta)
LONG = ["PKZa11", "IOZa2", "KOZa1", "PKZa12", "TLZa1", "ZAZb3", "KNZa10", "PKZa8", "PLZf1", "APZa2"]; rd = {}
for i in LONG:
    th = theta(roles0, i); rd[i] = []
    for j, (w, r) in enumerate(AL[i]):
        if w not in WI: rd[i].append(dict(word=w, role=r)); continue
        kp = post(w, "PT", th if r in th else None, r)
        rd[i].append(dict(word=w, role=r, kinds={KINDS[k]: round(float(kp[k]), 3) for k in np.argsort(-kp)[:3]}))
json.dump(dict(note="Z222 kinds per word under arm PT (prior + template, leave-one-inscription-out). Hypotheses.", readings=rd), open(ROOT + "/data/z222_readings.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in res.items() if k != "items"}, indent=1, ensure_ascii=False))
