"""Z385 (data/z385_key.json): all candidate lexicons at once. Bayes factors for 'Minoan is as close to language X as
Mycenaean is to later Greek' against 'unrelated', from the meaning-constrained matches of co/language_test.py, with a
known-answer check on Linear B. Writes data/z385_result.json."""
import os, sys, json, re, random, math
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
os.environ.setdefault("ATLAS_LEX", os.path.expanduser("~/Downloads/linear-a-lexicons"))
import language_test as LT, language_hyp as LH, language_fine as LF
LT.KEYS["place"] = LF.PLACE
LT.KEYS["commodity, material"] = LT.KEYS["commodity, material"].replace("|red)", "|red|fig|figs|fleece|hair)")
KEYS = dict(LT.KEYS); FIELDS = list(KEYS); LBF = [f for f in FIELDS if f != "place"]
LISTS = [("Greek (Dodson)", LT.greek_index(), 5408), ("Hebrew (Strong)",) + LH.hebrew_index(), ("Akkadian (Oracc)",) + LH.akkadian_index(),
         ("Hittite (Wiktionary)",) + LH.kaikki_index("Hittite"), ("Hittite (HPM glossed texts)",) + LH.hittite_hpm_index(), ("Ugaritic (Wiktionary)",) + LH.kaikki_index("Ugaritic"),
         ("Luwian, Lycian, Lydian, Palaic (eDiAna)",) + LH.ediana_index(), ("Cuneiform Luwian (Melchert CLL 1993)",) + LH.cll_index()] + [(LH.NAMES[c],) + LH.tsv_index(c) for c in ("xhu", "ett", "elx", "sem-pro")]
LISTS = [x for x in LISTS if x[1] is not None]
FAM = json.load(open(ROOT + "/data/z385_key.json"))["data"]["families"]
R = float(os.environ.get("R", 0.5)); NKA = int(os.environ.get("NKA", 200))

def matrix(words, I):
    """form-matched words and their fit over all fields"""
    W = [w for w in words if any(k in I for k in LT.keys_of(w))]
    cand = {w: [gl for k in LT.keys_of(w) for _, gl in I.get(k, [])] for w in W}
    H = np.array([[any(re.search(KEYS[f], gl, re.I) for gl in cand[w]) for f in FIELDS] for w in W], bool).reshape(len(W), len(FIELDS))
    return W, H
def counts(W, H, fld):
    """fits, form-matched, expected fits with fields shuffled among the form-matched terms"""
    if not W: return 0, 0, 0.0
    fi = np.array([FIELDS.index(fld[w]) for w in W]); k = len(W)
    obs = int(H[np.arange(k), fi].sum()); exp = float(H[:, fi].sum() / k)
    return obs, k, exp
def binom(f, k, q):
    q = min(max(q, 1e-9), 1 - 1e-9); return math.comb(k, f) * q ** f * (1 - q) ** (k - f)
def bf(f, k, e, q1, r):
    if k == 0: return 1.0
    q0 = e / k; q1x = r * q1 + (1 - r) * q0
    return binom(f, k, q1x) / binom(f, k, q0)

TB = {w: f for f, s in LT.FIELD.items() for w in s.split()}; LBW = sorted(TB)
TA = dict(LF.TERMS); LAW = sorted(TA)
MB = {n: matrix(LBW, I) for n, I, _ in LISTS}; MA = {n: matrix(LAW, I) for n, I, _ in LISTS}
Wg, Hg = MB["Greek (Dodson)"]; f_, k_, e_ = counts(Wg, Hg, TB); Q1 = f_ / k_
res = {"test": "Z385", "r_primary": 0.5, "q1_linear_b_vs_greek": dict(fits=f_, form_matched=k_, q1=round(Q1, 3), shuffled_expected=round(e_, 2)), "linear_a": {}, "families": {}}
for r in (0.5, 1.0):
    tab = {}
    for n, _, size in LISTS:
        W, H = MA[n]; f, k, e = counts(W, H, TA)
        tab[n] = dict(entries=size, form_matched=k, fits=f, shuffled_expected=round(e, 2), bf=round(bf(f, k, e, Q1, r), 4))
    res["linear_a"][f"r={r}"] = tab
    fam = {}
    for F, ns in FAM.items():
        b = max(tab[x]["bf"] for x in ns if x in tab); fam[F] = dict(bf=b, verdict="EXCLUDED AS CLOSE" if b < 0.1 else ("SUPPORTED" if b > 10 else "UNDECIDED"))
    res["families"][f"r={r}"] = fam

# ---- known answer on Linear B
rng = random.Random(385); gex = 0; gsup = 0; wsup = 0; cells = 0; per = {n: [] for n, _, _ in LISTS}
for s in range(NKA):
    sub = sorted(rng.sample(LBW, 27)); rest = [w for w in LBW if w not in set(sub)]
    fld = {w: (TB[w] if rng.random() < R else rng.choice(LBF)) for w in sub}
    Wr = [w for w in Wg if w in set(rest)]; Hr = Hg[[Wg.index(w) for w in Wr]]; fr, kr, _ = counts(Wr, Hr, TB); q1 = fr / kr
    for n, _, _ in LISTS:
        W, H = MB[n]; keep = [i for i, w in enumerate(W) if w in set(sub)]; Ws = [W[i] for i in keep]; Hs = H[keep]
        f, k, e = counts(Ws, Hs, fld); b = bf(f, k, e, q1, R); per[n].append(b)
        if n == "Greek (Dodson)": gex += b < 0.1; gsup += b > 10
        else: wsup += b > 10; cells += 1
ka = dict(sets=NKA, r=R, greek_excluded_share=round(gex / NKA, 3), greek_supported_share=round(gsup / NKA, 3), wrong_supported_share=round(wsup / cells, 4),
          median_bf={n: round(float(np.median(v)), 4) for n, v in per.items()})
ka["verdict"] = "SAFE" if ka["greek_excluded_share"] < 0.05 and ka["wrong_supported_share"] < 0.05 else "NOT SAFE"
res["known_answer"] = ka
if ka["verdict"] != "SAFE":
    for r in res["families"]: res["families"][r] = {F: dict(v, verdict="NOT USABLE") for F, v in res["families"][r].items()}
P = res["families"]["r=0.5"]
res["predictions"] = dict(P1=ka["verdict"] == "SAFE", P2=not any(v["verdict"] == "SUPPORTED" for v in P.values()), P3=any(v["verdict"] == "EXCLUDED AS CLOSE" for v in P.values()))
json.dump(res, open(ROOT + "/data/z385_result.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))
