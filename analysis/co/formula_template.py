"""Libation-formula template (Z222 roles), shared by Z223: alignment of the 41 formula inscriptions and per-role kind distributions."""
import os, json, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
M = json.load(open(ROOT + "/data/_scratch/z220_meta.json")); W, CON, KINDS = M["W"], M["concepts"], M["kinds"]; WI = {w: i for i, w in enumerate(W)}; CI = {c: i for i, c in enumerate(CON)}
KOF = np.load(ROOT + "/data/_scratch/z220_noknown.npz")["kof"]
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
VROLES = ("PLACE", "PRE", "MID", "END")

def kind_of(w):
    e = KN.get(w)
    if not e: return None
    if "RELIGIOUS" in e["concepts"]: return "religious"
    ks = {KINDS[KOF[CI[c]]] for c in e["concepts"] if c in CI}
    return ks.pop() if len(ks) == 1 else None

def align(ws):
    fx = [i for i, w in enumerate(ws) if w in FIX]; out = []
    for i, w in enumerate(ws):
        if w in FIX: out.append(ROLE[FIX[w]]); continue
        r = "PRE" if not fx or i < fx[0] else "END" if i > fx[-1] else "MID"
        if i > 0 and ws[i - 1] in FIX and FIX[ws[i - 1]] == CANON[0]: r = "PLACE"
        out.append(r)
    return out

INS = sorted({r["id"] for r in F}); AL = {i: list(zip(O[i]["words"].split(), align(O[i]["words"].split()))) for i in INS}
VAR = [(i, j, w, r) for i in INS for j, (w, r) in enumerate(AL[i]) if r in VROLES and w in WI]
ITEMS = [(i, j, w, r, kind_of(w)) for i, j, w, r in VAR if kind_of(w)]
ROLES0 = {(i, j): r for i, j, w, r in VAR}

def theta(roles, hold=None):
    hw = {w for w, _ in AL[hold]} if hold else set(); cnt = collections.defaultdict(lambda: np.zeros(len(KINDS)))
    for i, j, w, r in VAR:
        if i == hold or w in hw: continue
        k = kind_of(w)
        if k: cnt[roles[(i, j)]][KINDS.index(k)] += 1
    return {r: (cnt[r] + 2 * REGV) / (cnt[r].sum() + 2) for r in VROLES}

def unary(th, roles=ROLES0, only=None):
    """N x C log factor: sum over variable-role occurrences of log(theta_r(kind) / register prior(kind))."""
    U = np.zeros((len(W), len(CON)))
    for i, j, w, r in VAR:
        if only is not None and (i, j) not in only: continue
        U[WI[w]] += np.log(th[roles[(i, j)]] / REGV)[KOF]
    return U
