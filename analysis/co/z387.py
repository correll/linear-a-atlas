"""Z387 (data/z387_key.json), scenario 'the names gave it away': do Linear A words of name type recur, as whole names or
as name stems, in the onomasticon of any known people more than words of the same sound pattern would by chance?
Needs no meanings, so it is not limited by the 27 glossed words. Writes data/z387_result.json."""
import os, sys, json, re, csv, random, collections, zipfile, unicodedata
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path[:0] = [ROOT + "/analysis", ROOT + "/analysis/co", ROOT + "/analysis/net"]
from lbspell import lbspell
import aegean
from corpus_corrections import load_lineara
LEX = os.path.expanduser("~/Downloads/linear-a-lexicons/"); NN = int(os.environ.get("NN", 1000)); ND = int(os.environ.get("ND", 100))
C = {"D": "T", "Q": "K", "Z": "S"}; V = {"A": "A", "E": "I", "I": "I", "O": "U", "U": "U"}
def cls(s):
    s = s.upper().translate(str.maketrans("", "", "₂₃23")); v = s[-1:]; c = s[:-1]
    if s == "AU": return ("", "A")
    if v not in V or c not in ("", *"DTPKQMNRSWJZ"): return None
    return (C.get(c, c), V[v])
def norm(syl):
    t = [cls(x) for x in syl]
    return tuple(t) if len(t) >= 3 and all(t) else None
def whole(t): return t[:-1] + ((t[-1][0], ""),)
def stem(t): return t[:2] + ((t[2][0], ""),)
# ---- onomastica
def orac(z, p):
    E = json.load(zipfile.ZipFile(LEX + "names/" + z if not z.startswith("/") else z).open(p))["entries"]
    return [e["cf"] for e in E if e.get("pos") in ("PN", "RN") and e.get("cf")]
G = [json.loads(l) for l in open(LEX + "kaikki/grc_slim.jsonl")]
GR = {"α":"a","β":"b","γ":"g","δ":"d","ε":"e","ζ":"z","η":"e","θ":"th","ι":"i","κ":"k","λ":"l","μ":"m","ν":"n","ξ":"ks","ο":"o","π":"p","ρ":"r","σ":"s","ς":"s","τ":"t","υ":"u","φ":"ph","χ":"kh","ψ":"ps","ω":"o"}
def grk(w): return "".join(GR.get(c, "") for c in unicodedata.normalize("NFD", w.lower()))
grc = [grk(x["w"]) for x in G if x["pos"] == "name" and re.search(r"given name|mytholog|son of|daughter of|king of", x["g"]) and not re.search(r"Hebrew|Latin|Biblical|Egypt|Persian|Aramaic|Roman", x["g"])]
R = [r[2] for r in csv.reader(open(LEX + "names/bonus_Names_in_texts.csv", encoding="utf-8")) if len(r) > 2]
ett = [l.split("\t")[0].split()[0] for l in open(LEX + "larth/ETPNames.txt", encoding="utf-8") if l.strip() and not l.startswith("\t")] if os.path.exists(LEX + "larth/ETPNames.txt") else []
ett += [r["Etruscan"] for r in csv.DictReader(open(LEX + "larth/ETP_POS.csv", encoding="utf-8")) if re.search(r"\b(prae|nomen|cogn)\b", r["POS"] or "") and not re.search(r"[\[\].<>{}]", r["Etruscan"])]
ORY = os.path.expanduser("~/Downloads/linear-a-corpora/oracc_royal/")
heb = []
for l in open(LEX + "kaikki/Hebrew.jsonl", encoding="utf-8"):
    r = json.loads(l)
    if r.get("pos") == "name" and any("given name" in g for s in r.get("senses", []) for g in s.get("glosses", [])):
        f = [x["form"] for x in r.get("forms", []) if "romanization" in x.get("tags", [])]
        if f: heb.append(f[0])
NAMES = {"Greek": grc, "Hittite archives (Luwian, Hittite, Hurrian)": R, "Ugarit archives (Semitic, Hurrian)": orac("aemw-ugarit.zip", "aemw/ugarit/gloss-qpn.json"),
         "Neo-Assyrian archives": orac("atae.zip", "atae/gloss-qpn.json"), "Late Babylonian": orac("hbtin.zip", "hbtin/gloss-qpn.json"),
         "Urartian": orac("/" + LEX.strip("/") + "/ecut/ecut.zip", "ecut/gloss-qpn.json"), "Sumerian": orac(ORY + "etcsri.zip", "etcsri/gloss-qpn.json"),
         "Achaemenid Persian and Elamite": orac(ORY + "ario.zip", "ario/gloss-qpn.json"), "Etruscan": ett, "Hebrew": heb}
def index(names):
    T = {norm(lbspell(re.sub(r"[\d_(){}\[\]?]", "", n))) for n in names}; T.discard(None)
    return {whole(t) for t in T}, {stem(t) for t in T}, len(T)
IDX = {k: index(v) for k, v in NAMES.items()}
# ---- queries
ok = lambda w: "-" in w and not re.search(r"[\[\]?⟦⟧•̣*]", w)
def types(ws): return sorted({t for t in (norm(w.split("-")) for w in ws if ok(w)) if t})
import lb_gold, lb_gold_series
key = {**lb_gold_series.SERIES_GOLD, **lb_gold.GOLD}
LBP = types([w for w, k in key.items() if k == "person"])
damos = list(aegean.load("damos")); LBW = types([t.text for d in damos if d.id[:2] in ("KN", "PY") for t in d.tokens if t.kind.value == "word"])
OB = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}; LED = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
adm = ("Tablet", "Nodule", "Roundel", "Page", "Lame", "Sealing", "Bar", "Label")
law = [t.text for d in load_lineara() if any(a.lower() in str(OB.get(d.id, {}).get("object", "")).lower() for a in adm) for t in d.tokens if t.kind.value == "word"]
LAW = types([w for w in law if not (LED.get(w, {}).get("label") in ("transaction", "religious", "other", "place") and LED[w]["label_p"] >= .8)])
LAN = types([w for w, v in LED.items() if (v.get("name_class") or 0) >= .8])
def gen(Q, rng):
    """pseudo-words with the sign-to-sign transitions and lengths of Q"""
    T = collections.defaultdict(list); I = []
    for t in Q:
        I.append(t[0])
        for a, b in zip(t, t[1:]): T[a].append(b)
    allv = [x for t in Q for x in t]; out = set(); L = [len(t) for t in Q]; i = 0; g = 0
    while len(out) < len(Q) and g < 50 * len(Q):
        g += 1; n = L[i % len(L)]; w = [rng.choice(I)]
        while len(w) < n: w.append(rng.choice(T.get(w[-1]) or allv))
        if tuple(w) not in out: out.add(tuple(w)); i += 1
    return out
def score(Q): return {k: (sum(whole(t) in W for t in Q), sum(stem(t) in S for t in Q)) for k, (W, S, _) in IDX.items()}
def test(Q, nn, seed):
    rng = random.Random(seed); o = score(Q); N = [score(gen(Q, rng)) for _ in range(nn)]; r = {}
    for k in IDX:
        r[k] = {}
        for j, nm in enumerate(("whole", "stem")):
            z = np.array([x[k][j] for x in N]); r[k][nm] = dict(obs=o[k][j], exp=round(float(z.mean()), 2), p=round(float((1 + (z >= o[k][j]).sum()) / (nn + 1)), 4))
        r[k]["p_family"] = round(min(1, 2 * min(r[k]["whole"]["p"], r[k]["stem"]["p"])), 4)
    return r
if __name__ == "__main__":
    n = len(LAN) if os.environ.get("SETN") == "names" else len(LAW); B = len(IDX)
    res = {"test": "Z387", "onomastica": {k: v[2] for k, v in IDX.items()}, "sizes": dict(LA_account_words=len(LAW), LA_ledger_names=len(LAN), LB_persons=len(LBP), LB_words=len(LBW))}
    rng = random.Random(387); hits = collections.Counter(); m = min(len(LBP), len(LAW))
    for s in range(ND):
        q = sorted(rng.sample(LBP, min(m, int(.9 * len(LBP))))); t = test(q, 199, s)
        for k in t: hits[k] += t[k]["p_family"] < .05
    res["known_answer_LB_persons"] = dict(n=min(m, int(.9 * len(LBP))), draws=ND, share_significant={k: hits[k] / ND for k in IDX}, full=test(LBP, NN, 1))
    g = res["known_answer_LB_persons"]["share_significant"]; w = max(v for k, v in g.items() if k != "Greek")
    res["gate"] = dict(greek=g["Greek"], worst_wrong=w, verdict="PASS" if g["Greek"] >= .8 and w <= .2 else "FAIL")
    print(json.dumps(res["gate"]), res["sizes"], res["onomastica"], g, flush=True)
    res["linear_a_account_words"] = test(LAW, NN, 2); res["linear_a_ledger_names"] = test(LAN, NN, 3)
    for nm in ("linear_a_account_words", "linear_a_ledger_names"):
        res[nm + "_supported"] = [k for k, v in res[nm].items() if v["p_family"] < .05 / B]
        for k, v in res[nm].items(): print(nm, k, v)
    res["matches"] = {k: ["-".join(a + b for a, b in t) for t in LAW if whole(t) in IDX[k][0]] for k in IDX}
    json.dump(res, open(ROOT + "/data/z387_result.json", "w"), indent=1, ensure_ascii=False)
