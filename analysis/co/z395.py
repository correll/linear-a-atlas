"""Z395 (data/z395_key.json): the vessel words of HT 31 again, with the full Chicago Assyrian Dictionary, Ugaritic, and a
likeness that keeps closing consonants and weighs vowels lightly (Semitic roots are consonants). Per word: how often does a
random set of dictionary entries contain one as near as the nearest vessel name (u)? Then the mean u of the vessel words is
compared with that of other words of the same script and shape. Known answers on Linear B only. Parts A-D (env PART) write data/z395_A.json to data/z395_D.json."""
import os, sys, re, json, random, collections, unicodedata
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path[:0] = [ROOT + "/analysis/co", ROOT + "/analysis/net"]
import z388 as z
LEX = z.LEX; LAM = float(os.environ.get("LAM", .15)); FIN = float(os.environ.get("FIN", .3)); NR = int(os.environ.get("NR", 400))
VES = re.compile(z.VES.pattern[:-3] + r"|containers?|vats?)\b", re.I) if z.VES.pattern.endswith(r")\b") else None
CL = {**{c: "S" for c in "sšṣśzṯẓθ"}, **{c: "P" for c in "pbfφ"}, **{c: "K" for c in "kgqḫḥġxχ"}, **{c: "T" for c in "tṭ"}, "d": "D", "ḏ": "D", "r": "R", "l": "R", "m": "M", "n": "N", "w": "W", "v": "W", "j": "J", "y": "J"}
def seq(w, hk=True):
    """word -> list of (consonant class, following vowel or '')"""
    w = w.lower().replace("ph", "p").replace("th", "t").replace("kh", "k").replace("&&", " ").split(" ")[0]
    w = "".join(c if c in CL else "".join(x for x in unicodedata.normalize("NFD", c) if unicodedata.category(x) != "Mn") for c in unicodedata.normalize("NFC", w))
    o = []
    for c in w:
        if c == "h": c = "ḫ" if hk else ""
        if c in CL:
            k = CL[c]
            if o and o[-1] == [k, ""]: continue
            o.append([k, ""])
        elif c in "aeiou":
            if o and o[-1][1] == "": o[-1][1] = c
            elif not o: o.append(["", c])
    return tuple(map(tuple, o))
def cad(w):      # characters the scan confuses
    w = re.sub(r"(fi|ff|ft|fl)$", "u", w); return "".join("s" if c in "S§$&" else c for c in w).lower().replace("’", "").replace("'", "")
SIGN = {"q": "k"}
def signs(w):
    o = []
    for s in w.lower().translate(str.maketrans("", "", "₂₃23")).split("-"):
        if not re.fullmatch(r"[a-z]{1,2}", s) or s[-1] not in "aeiou": return None
        o.append((CL.get(SIGN.get(s[0], s[0]), "") if len(s) == 2 else "", s[-1]))
    return tuple(o)
V2 = {"a": 0, "e": 1, "i": 2, "o": 3, "u": 4, "": 5}; CI = {c: i for i, c in enumerate(["", "S", "P", "K", "T", "D", "R", "M", "N", "W", "J"])}
CC = np.ones((11, 11)); np.fill_diagonal(CC, 0); CC[CI["T"], CI["D"]] = CC[CI["D"], CI["T"]] = .3
VC = np.full((6, 6), LAM); np.fill_diagonal(VC, 0); VC[5, :] = VC[:, 5] = 0
for a, b in (("e", "i"), ("o", "u")): VC[V2[a], V2[b]] = VC[V2[b], V2[a]] = LAM / 3
def dists(q, E):
    """q against all entries (grouped by length): edit distance over consonant-vowel units / longer length"""
    out = np.empty(E["n"]); m = len(q); gq = [.5 if c == "" else 1 for c, _ in q]
    for n, (ix, C, V) in E["g"].items():
        k = len(ix); gE = np.where(C == 0, .5, 1.0); D = np.zeros((m + 1, n + 1, k)); D[1:, 0] = np.cumsum(gq)[:, None]; D[0, 1:] = np.cumsum(gE, 1).T
        for i in range(1, m + 1):
            c, v = q[i - 1]; cc = CC[CI[c]]; vc = VC[V2[v]]
            for j in range(1, n + 1):
                vv = 0 if i == m and j == n else vc[V[:, j - 1]]
                ge = gE[:, j - 1] if j < n else np.where(V[:, j - 1] == 5, FIN, gE[:, j - 1])
                D[i, j] = np.minimum(np.minimum(D[i - 1, j - 1] + cc[C[:, j - 1]] + vv, D[i - 1, j] + gq[i - 1]), D[i, j - 1] + ge)
        out[ix] = D[m, n] / max(m, n) if n >= m else D[m, n] / m
    return out
def index(L):
    d = {}
    for w, g, hk in L:
        s = seq(w, hk)
        if 2 <= sum(c != "" for c, _ in s) <= 6: d.setdefault(s, []).append((w, g))
    K = list(d); g = {}
    for n in sorted({len(s) for s in K}):
        ix = np.array([i for i, s in enumerate(K) if len(s) == n]); g[n] = (ix, np.array([[CI[c] for c, _ in K[i]] for i in ix]), np.array([[V2[v] for _, v in K[i]] for i in ix]))
    nc = np.array([min(5, sum(c != "" for c, _ in s)) for s in K]); return dict(n=len(K), g=g, K=K, ent=[d[s] for s in K], nc=nc)
def kai(lang):
    for l in open(f"{LEX}/kaikki/{lang}.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if r.get("pos") != "noun": continue
        f = [x["form"] for x in r.get("forms", []) if "romanization" in x.get("tags", [])] or [r["word"]]; gl = "; ".join(g for s in r.get("senses", []) for g in s.get("glosses", []))
        if gl: yield f[0], gl, True
GR = dict(zip("αβγδεζηθικλμνξοπρσςτυφχψω", "a b g d e z e th i k l m n ks o p r s s t u ph kh ps o".split()))
def greek():
    for l in open(LEX + "/kaikki/grc_slim.jsonl"):
        x = json.loads(l)
        if x["pos"] == "noun" and x["g"]: yield "".join(GR.get(c, "") for c in unicodedata.normalize("NFD", x["w"].lower())), x["g"], False
def load():
    L = {"Akkadian": [(cad(o[1]), o[4], True) for o in json.load(open(LEX + "/cad/cad_nouns.json"))], "Ugaritic": list(kai("Ugaritic")), "Aramaic": list(kai("Aramaic")),
         "Hebrew": [(w.replace("ç", "s").replace("ᵉ", "e"), g, True) for w, _, g in z.E["Hebrew"]], "Greek": list(greek()), "Hittite": [(w.replace("-", ""), g, True) for w, _, g in z.E["Hittite"]],
         "Luwian, Lycian, Lydian, Palaic": [(w, g, True) for w, _, g in z.E["Luwian, Lycian, Lydian, Palaic"]], "Sumerian": list(kai("Sumerian"))}
    L["All Semitic"] = L["Akkadian"] + L["Ugaritic"] + L["Aramaic"] + L["Hebrew"]; return {k: index(v) for k, v in L.items()}
def uscore(words, E, flag, rng):
    """per word: distance to the nearest flagged entry and u, the share of random entry sets (same consonant counts) as near"""
    fl = np.flatnonzero(flag); cnt = collections.Counter(E["nc"][fl]); pool = {c: np.flatnonzero(E["nc"] == c) for c in cnt}
    R = np.array([np.concatenate([rng.choice(pool[c], n, replace=False) for c, n in cnt.items()]) for _ in range(NR)]); r = {}
    for w in words:
        d = dists(signs(w), E); m = d[fl].min(); q = d[R].min(1); r[w] = (float(m), float(((q < m - 1e-9).sum() + .5 * (abs(q - m) < 1e-9).sum()) / NR), int(fl[d[fl].argmin()]))
    return r
flags = lambda E, rx: np.array([any(rx.search(g) for _, g in e) for e in E["ent"]])
def setp(U, W, ctrl, rng, nd=5000):
    """mean u of the words against sets of control words of the same numbers of signs"""
    n = collections.Counter(len(w.split("-")) for w in W); o = np.mean([U[w][1] for w in W]); C = {k: np.array([U[w][1] for w in ctrl if len(w.split("-")) == k]) for k in n}
    s = sum(C[k][np.argsort(rng.random((nd, len(C[k]))), 1)[:, :v]].sum(1) if len(C[k]) >= v else np.full(nd, np.nan) for k, v in n.items()) / len(W)
    return round(float(o), 3), round(float(np.nanmean(s)), 3), round(float((1 + (s <= o + 1e-9).sum()) / (nd + 1)), 4)
def controls(words, W):
    o = sorted({w for w in words if w not in W and (s := signs(w)) and all(c for c, _ in s)}); return o
LOAN = {"ku-ru-so": r"\bgold\b|\bsilver\b|\bmetal\b|copper|\btin\b", "ki-to": r"garment|cloth|linen|flax|wool|textile", "ku-mi-no": r"spice|cumin|plant|herb|sesame|seed", "sa-sa-ma": r"spice|cumin|plant|herb|sesame|seed"}
# ---- run -----------------------------------------------------------------------------------------------------------
OPEN = re.compile(r"\b(cups?|bowls?|goblets?|platters?|plates?|chalices?|saucers?|beakers?)\b", re.I); CLOSED = re.compile(r"\b(jars?|jugs?|flasks?|vats?|pitchers?|pots?|ewers?|amphorae?|bottles?|pithos)\b", re.I)
def skel(s): return tuple(c for c, _ in s)
def skeletons(E, rx):
    """consonant skeletons of the flagged entries; a last N or T may be left out (as in krpn, karpatu = KA-RO-PA3)"""
    o = {}
    for e, s in zip(E["ent"], E["K"]):
        g = [x for x in e if rx.search(x[1])]
        if g:
            k = skel(s)
            for v in {k} | ({k[:-1]} if len(k) > 2 and k[-1] in "NT" else set()): o.setdefault(v, []).extend(g)
    return o
def main():
    import z387, z393
    T = os.environ.get("PART"); rng = np.random.default_rng(395); r = random.Random(395); LA = z.LA
    LBW = sorted({t.text for d in z387.damos for t in d.tokens if t.kind.value == "word"}); VL = [w for w in z.LB if signs(w)]
    LAW = sorted({w for o in json.load(open(ROOT + "/data/objects.json")) for w in o["words"].split() if "*" not in w and "-" in w}) if True else []
    ctA = [w for w in controls(LAW, LA + ["DA-RO-PA"]) if len(w.split("-")) in (2, 3)]; ctB = r.sample([w for w in LBW if signs(w) and w not in VL and len(w.split("-")) > 1], 700); res = {}
    if T == "A":      # the vowel-sensitive measure of Z393 with the full Akkadian dictionary
        seen = {}
        for o in json.load(open(LEX + "/cad/cad_nouns.json")):
            t = z393.lbspell(cad(o[1]))
            if len(t) >= 2: seen.setdefault(tuple(t), []).append((cad(o[1]), o[4]))
        z393.R["CAD"] = [(z393.syl(t), any(VES.search(g) for _, g in v), v) for t, v in seen.items()]; v = np.array([e[1] for e in z393.R["CAD"]]); D = z393.dm(z.LB, "CAD"); ALL = list(range(len(z.LB)))
        res = dict(entries=[int(v.sum()), len(v)], linear_b_14=z393.test(D, v, ALL, rng, 5000), linear_b_fives=float(np.mean([z393.test(D, v, r.sample(ALL, 5), rng, 200)["p"] < .05 for _ in range(200)])))
        D = z393.dm(LA, "CAD"); iv = np.flatnonzero(v); res["linear_a_HT31"] = z393.test(D, v, list(range(5)), rng, 10000)
        res["nearest"] = {W: [(round(float(D[i, j]), 2), z393.R["CAD"][j][2][0]) for j in iv[np.argsort(D[i, iv])[:4]]] for i, W in enumerate(LA)}
        res["without"] = {LA[i]: z393.test(D, v, [j for j in range(5) if j != i], rng, 5000)["p"] for i in range(5)}
    if T == "B":      # consonants first; HT 31 against other Linear A words and against Linear B's (Greek) vessel names
        for k, E in load().items():
            fl = flags(E, VES); U = uscore(LA + ctA, E, fl, rng); UB = uscore(VL + ctB, E, fl, rng); o = float(np.mean([U[w][1] for w in LA]))
            f = np.array([np.mean([UB[w][1] for w in r.sample(VL, 5)]) for _ in range(2000)])
            res[k] = dict(vessels=int(fl.sum()), entries=E["n"], linear_a=setp(U, LA, ctA, rng), linear_b=setp(UB, VL, ctB, rng), fives_of_linear_b_as_good=round(float((f <= o).mean()), 4),
                          words={w: (round(U[w][0], 2), round(U[w][1], 2), next(x for x in E["ent"][U[w][2]] if VES.search(x[1]))) for w in LA})
    if T == "C":      # the published kind of equation: same consonants, any vowels
        L = load(); res["control_words"] = [len(ctA), len(ctB)]
        for k, E in L.items():
            H = skeletons(E, VES); hit = lambda w: skel(signs(w)) in H; pr = {n: np.mean([hit(w) for w in ctA if len(w.split("-")) == n]) for n in (2, 3)}; o = sum(map(hit, LA)); m = [len(w.split("-")) for w in LA]
            sim = np.zeros(20000, int)
            for n in m: sim += rng.random(20000) < pr[n]
            bB = [w for w in ctB if all(c for c, _ in signs(w)) and len(w.split("-")) in (2, 3)]; vB = [w for w in VL if all(c for c, _ in signs(w)) and len(w.split("-")) in (2, 3)]
            res[k] = dict(HT31=o, expected_other_words=round(float(sum(pr[n] for n in m)), 2), p=round(float((1 + (sim >= o).sum()) / 20001), 4), rate_two_signs=round(float(pr[2]), 2), rate_three_signs=round(float(pr[3]), 2), linear_b_vessels=[sum(map(hit, vB)), len(vB)], linear_b_other=round(float(np.mean([hit(w) for w in bB])), 2), matches={w: sorted({f"{a}: {b[:40]}" for a, b in H[skel(signs(w))]})[:8] for w in LA if hit(w)})
    if T == "D":      # do the drawings (three cups, two jars) agree with open and closed vessels?
        import itertools
        for k, E in load().items():
            if k not in ("Akkadian", "All Semitic", "Greek"): continue
            a, b = (np.flatnonzero(flags(E, x)) for x in (OPEN, CLOSED)); d = {w: dists(signs(w), E) for w in LA}; rk = {w: float(np.sort(d[w][b])[:1].mean() - np.sort(d[w][a])[:1].mean()) for w in LA}
            f = lambda c: sum(rk[w] if w in c else -rk[w] for w in LA); o = f(("QA-PA₃", "SU-PA₃-RA", "PA-TA-QE")); al = [f(c) for c in itertools.combinations(LA, 3)]; res[k] = dict(open=len(a), closed=len(b), open_minus_closed={w: round(x, 3) for w, x in rk.items()}, score=round(o, 3), share_of_10_assignments_as_good=float(np.mean([x >= o - 1e-9 for x in al])))
    json.dump(res, open(f"{ROOT}/data/z395_{T}.json", "w"), indent=1, ensure_ascii=False); print(T, json.dumps(res, ensure_ascii=False, indent=0))
if __name__ == "__main__": main()
