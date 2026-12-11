"""Z153 (pre-registered in CLAUDE.md, 13:11Z 11 Dec; key, grid and scores fixed in data/z153_lb_key.json, commit
ba04c51, before this code ran): the Z147/Z148 lore-prior model on Linear B, a script whose answer is known, and how
its accuracy scales with corpus size c and lore density f. Linear B is a test bed for the METHOD only.

Port of analysis/co/z147_data.py + z148_signatures.py + z147_model.py (mean-field only), with the Linear B changes in
the key file (series letter for the document class, no register, measure signs skipped, four signatures).
Deviation found while porting (recorded here, not in the key): z148_signatures.py lets a logogram head its own entry
even right after a word, so "word GOODS 10" counts as two entries of 10 and sums over the preceding entries double.
Here a logogram heads an entry only when no word stands directly before it, so each entry counts once.

Writes data/z153_lb_scaling.json."""
import os, re, json, math, sys, collections, time
import numpy as np
import aegean
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
KEY = json.load(open(ROOT + "/data/z153_lb_key.json"))
sys.path.insert(0, ROOT + "/analysis")
from lb_gold import GOLD

# ---------------- corpus ----------------
MEAS = set(KEY["corpus"]["measure_signs"]); FAMK = KEY["corpus"]["family"]
def strip(t): return re.split(r"[:;+\[]", t)[0].strip()
def fam(t):
    b = strip(t)
    for f in ("food", "livestock", "people", "wool"):
        if b in FAMK[f]: return f
    return "commodities"
ok = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
def nb(v): return "none" if v is None else "1" if v <= 1 else "2-9" if v < 10 else "10-99" if v < 100 else "100+"
SER = re.compile(r"^(KN|PY)\s+([A-Z])")

def doc_records(d):
    """Occurrences (one per counted word) with features and signature flags for one document."""
    T = [(t.kind.value, t.text) for t in d.tokens if t.kind.value in ("word", "logogram", "numeral")]
    m = SER.match(d.id); ser = m.group(2) if m else "none"
    def read(i, after_word):
        """From token i+1: (goods sign or None, amount or None, index after the amount)."""
        j = i + 1; goods = None
        while j < len(T) and T[j][0] == "logogram" and (after_word or strip(T[j][1]) in MEAS):
            if goods is None and strip(T[j][1]) not in MEAS: goods = T[j][1]
            j += 1
        v = None
        while j < len(T) and T[j][0] == "numeral":
            mm = re.match(r"\d+", T[j][1])
            if mm: v = (v or 0) + int(mm.group())
            j += 1
        return goods, v
    # entries (once each): words, and logograms with no word directly before them
    ent = []
    for i, (k, x) in enumerate(T):
        if k == "word" or (k == "logogram" and strip(x) not in MEAS and not (i > 0 and T[i - 1][0] == "word")):
            g, v = read(i, k == "word")
            if v is not None: ent.append((i, v))
    amt = dict(ent); sums = []; flags = collections.defaultdict(set)
    for n, (i, v) in enumerate(ent):
        prev = [a for _, a in ent[:n]]
        isum = v >= 2 and any(sum(prev[-k:]) == v for k in range(2, len(prev) + 1))
        if not isum and len(sums) >= 2: isum = any(sum(sums[-k:]) == v for k in range(2, len(sums) + 1))
        if isum: flags[i].add("sum")
        elif any(s > v for s in sums): flags[i].add("after_sum")
        if isum: sums.append(v)
    WI = [i for i, (k, x) in enumerate(T) if k == "word" and ok(x)]
    out = []
    for n, i in enumerate(WI):
        w = T[i][1]; g, v = read(i, True)
        lg = fam(g) if g else "none"
        if n == 0 and i in amt and "sum" not in flags[i]: flags[i].add("head_nosum")
        slot = "entry" if v is not None else "heading" if n == 0 else "beforelogo" if lg != "none" else "last" if n == len(WI) - 1 else "other"
        out.append(dict(w=w, doc=d.id, series=ser, slot=slot, v=v, nb=nb(v), fam=lg, goods=strip(g) if g else None, flags=sorted(flags[i])))
    return out

t0 = time.time()
DOCS = [d for d in aegean.load("damos") if d.meta.site in ("Knossos", "Pylos") and d.meta.support == "tablet"]
REC_OF = {d.id: doc_records(d) for d in DOCS}
DOC_IDS = sorted(REC_OF)
SERIES = sorted({r["series"] for rs in REC_OF.values() for r in rs})
print("documents", len(DOCS), "occurrences", sum(len(v) for v in REC_OF.values()), "series", len(SERIES), f"{time.time()-t0:.1f}s", flush=True)

# ---------------- key ----------------
KMAP = KEY["key"]["kind_map"]
GKIND = {w: KMAP[k] for w, k in GOLD.items()}
GCON = dict(KEY["key"]["concept_key"]); GCON.update({w: "place" for w, k in GOLD.items() if k == "place"})

# ---------------- model ----------------
CON = json.load(open(ROOT + "/data/lore_statements.json"))["concepts"]
CONCEPTS = CON["accounts"] + CON["religious"]; CI = {c: i for i, c in enumerate(CONCEPTS)}; C = len(CONCEPTS)
def kind(c):   # as analysis/co/z147_model.py
    if c in ("person", "official", "workers", "townsfolk", "offerer"): return "person"
    if c in ("place", "origin:place", "origin:sanctuary"): return "place"
    if c.startswith("food:") or c in ("animal", "cloth/wool", "vessel", "metal", "aromatic"): return "goods"
    if c.startswith("deity:") or c.startswith("offering:") or c == "epithet": return "religious"
    return "transaction"
KINDS = ["person", "place", "transaction", "religious", "goods"]; KI = {k: i for i, k in enumerate(KINDS)}
KOF = np.array([KI[kind(c)] for c in CONCEPTS])
OFFER = [c for c in CON["religious"] if c.startswith("offering:")]
GOODSC = [c for c in CON["accounts"] if c.startswith("food:")] + ["animal", "cloth/wool", "vessel", "metal", "aromatic"]
MATCH = {"sum": ["total"], "after_sum": ["owed"], "head_nosum": ["assessment", "balance"], "goodsign": GOODSC}
SN = list(MATCH); MM = np.zeros((len(SN), C), bool)
for s_, nm in enumerate(SN): MM[s_, [CI[c] for c in MATCH[nm]]] = True
FEATS = [("slot", ["entry", "heading", "beforelogo", "last", "other"]), ("nb", ["none", "1", "2-9", "10-99", "100+"]),
         ("fam", ["food", "livestock", "commodities", "people", "wool", "none"]), ("series", SERIES)]
# log prior: uniform over the 5 kinds, then over the kind's concepts
kc = collections.Counter(KOF.tolist()); LP0 = np.array([-math.log(len(KINDS)) - math.log(kc[KOF[c]]) for c in range(C)])

def build(docs):
    occ = [r for d in docs for r in REC_OF[d]]
    tdocs = collections.defaultdict(set)
    for r in occ: tdocs[r["w"]].add(r["doc"])
    W = sorted(w for w in tdocs if len(tdocs[w]) >= 2); WI = {w: i for i, w in enumerate(W)}
    occ = [r for r in occ if r["w"] in WI]
    OW = np.array([WI[r["w"]] for r in occ]); OV = [np.array([vals.index(r[f]) for r in occ]) for f, vals in FEATS]
    N = len(W); NS = np.zeros((N, len(SN))); TR = np.zeros((N, len(SN)))
    signdocs = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in occ:
        i = WI[r["w"]]
        for s_, nm in enumerate(SN[:3]):
            TR[i, s_] += 1; NS[i, s_] += nm in r["flags"]
        if r["goods"]: signdocs[r["w"]][r["goods"]].add(r["doc"])
    TR[:, 3] = 1; NS[:, 3] = [1.0 if any(len(v) >= 2 for v in signdocs[w].values()) else 0.0 for w in W]
    OA = np.array([0 if r["doc"].startswith("KN") else 1 for r in occ])   # archive of each use (Z153c)
    return dict(W=W, WI=WI, OW=OW, OV=OV, OA=OA, NS=NS, TR=TR, nocc=len(occ))

def fit(B, U, seed, iters=40, avg=False, mode=None):
    """avg=True: exploratory only (not pre-registered), each word's emission log-likelihood and signature term averaged over its uses.
    mode (Z153b, data/z153b_key.json): None = Z153 (lore as a +1 term); 'clamp' = lore words fixed to their lore set every
    iteration; 'anchors' = emission tables and signature rates from lore words only, no EM over unlabelled words."""
    W, OW, OV, NS, TR = B["W"], B["OW"], B["OV"], B["NS"], B["TR"]; N = len(W)
    base = LP0[None, :] + U
    rng = np.random.default_rng(seed)
    q = np.ones((N, C)) * (1 + 0.01 * rng.random((N, C))); q /= q.sum(1, keepdims=True)
    isL = U.sum(1) > 0; Q0 = np.where(isL[:, None], U / np.maximum(U.sum(1, keepdims=True), 1e-12), 0)
    wt = isL.astype(float) if mode == "anchors" else np.ones(N)
    if mode in ("clamp", "anchors"): q[isL] = Q0[isL]
    if mode == "anchors": base = LP0[None, :] + np.zeros_like(U); iters = 2
    A_, B_ = np.full(len(SN), 0.5), np.full(len(SN), 0.05)
    for it in range(iters):
        if mode in ("clamp", "anchors"): q[isL] = Q0[isL]
        qk = np.stack([q[:, KOF == k].sum(1) for k in range(len(KINDS))], 1) * wt[:, None]
        th = [np.full((len(KINDS), len(v)), 1.0) for _, v in FEATS]
        for f in range(len(FEATS)): np.add.at(th[f].T, OV[f], qk[OW])
        th = [t / t.sum(1, keepdims=True) for t in th]
        E = np.zeros((N, len(KINDS)))
        for f in range(len(FEATS)): np.add.at(E, OW, np.log(th[f][:, OV[f]]).T)
        if avg: E = E / np.maximum(np.bincount(OW, minlength=N), 1)[:, None]
        if it > 0 or mode == "anchors":
            for s_ in range(len(SN)):
                qm = q[:, MM[s_]].sum(1); A_[s_] = ((qm * wt) @ NS[:, s_] + 1) / ((qm * wt) @ TR[:, s_] + 2)
                B_[s_] = (((1 - qm) * wt) @ NS[:, s_] + 1) / (((1 - qm) * wt) @ TR[:, s_] + 2)
        SIGT = np.zeros((N, C))
        for s_ in range(len(SN)):
            v = NS[:, s_] * np.log(A_[s_] / B_[s_]) + (TR[:, s_] - NS[:, s_]) * np.log((1 - A_[s_]) / (1 - B_[s_]))
            SIGT[:, MM[s_]] += v[:, None]
        if avg: SIGT = SIGT / np.maximum(np.bincount(OW, minlength=N), 1)[:, None]
        S = base + E[:, KOF] + SIGT
        q = np.exp(S - S.max(1, keepdims=True)); q /= q.sum(1, keepdims=True)
    return q

def cell(c, seed, f, avg=False, mode=None):
    rng = np.random.default_rng(1000 * seed + int(round(100 * c)))
    docs = DOC_IDS if c >= 1.0 else sorted(rng.choice(DOC_IDS, int(round(c * len(DOC_IDS))), replace=False).tolist())
    B = build(docs); W, WI = B["W"], B["WI"]
    keyw = [w for w in W if w in GKIND]
    lr = np.random.default_rng(10_000 + 1000 * seed + int(round(100 * c)) + int(round(1000 * f)))
    order = lr.permutation(len(keyw)); nl = int(round(f * len(keyw)))
    lore = {keyw[i] for i in order[:nl]}; held = [w for w in keyw if w not in lore]
    U = np.zeros((len(W), C))
    for w in lore:
        m = np.zeros(C, bool)
        if w in GCON: m[CI[GCON[w]]] = True
        else: m[KOF == KI[GKIND[w]]] = True
        U[WI[w], m] += 1.0
    q = fit(B, U, seed, avg=avg, mode=mode)
    qk = np.stack([q[:, KOF == k].sum(1) for k in range(len(KINDS))], 1)
    ka = [KINDS[qk[WI[w]].argmax()] == GKIND[w] for w in held]
    maj = collections.Counter(GKIND[w] for w in held).most_common(1)[0][1] / len(held) if held else None
    hc = [w for w in held if w in GCON]; hn = [w for w in hc if GCON[w] != "place"]
    def cacc(L): return (float(np.mean([CONCEPTS[q[WI[w]].argmax()] == GCON[w] for w in L])) if L else None)
    def cmaj(L): return (collections.Counter(GCON[w] for w in L).most_common(1)[0][1] / len(L) if L else None)
    pred = {w: CONCEPTS[q[WI[w]].argmax()] for w in hn}
    return dict(c=c, seed=seed, f=f, mode=mode, documents=len(docs), recurring=len(W), recurring_occurrences=B["nocc"],
                key_words=len(keyw), lore_words=nl, held_out=len(held), kind_accuracy=float(np.mean(ka)) if ka else None,
                majority_kind=maj, concept_n=len(hc), concept_accuracy=cacc(hc), majority_concept=cmaj(hc),
                concept_nonplace_n=len(hn), concept_accuracy_nonplace=cacc(hn), majority_concept_nonplace=cmaj(hn),
                nonplace_predictions=pred,
                predicted_kinds_all=dict(collections.Counter(KINDS[k] for k in qk.argmax(1))))

if __name__ == "__main__":
    G = KEY["grid"]; cells = []
    for c in G["c"]:
        for seed in G["seeds"]:
            for f in G["f"]:
                r = cell(c, seed, f); cells.append(r)
                print(f"c={c:<5} s={seed} f={f:<4} occ={r['recurring_occurrences']:6d} held={r['held_out']:4d} kind={r['kind_accuracy']:.3f} "
                      f"maj={r['majority_kind']:.3f} conc={r['concept_accuracy']} np={r['concept_accuracy_nonplace']} (n={r['concept_nonplace_n']}) "
                      f"{time.time()-t0:.0f}s", flush=True)
    json.dump(dict(key="data/z153_lb_key.json", cells=cells), open(ROOT + "/data/_scratch/z153_cells.json", "w"), indent=1)
