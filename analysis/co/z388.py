"""Z388 (data/z388_key.json), scenario 'the picture dictionary': HT 31 writes words over pictures of vessels. Do these
words match vessel names of a known language better than they match that language's other nouns? Known answer: Linear B
vessel names (Pylos Ta, Knossos, Mycenae Ue) against Greek. Writes data/z388_result.json."""
import os, sys, json, re, random, itertools, collections, unicodedata
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co"); os.environ.setdefault("ATLAS_LEX", os.path.expanduser("~/Downloads/linear-a-lexicons"))
import language_test as LT, language_hyp as LH
LEX = os.environ["ATLAS_LEX"]; ND = int(os.environ.get("ND", 10000))
VES = re.compile(r"\b(cups?|vessels?|pots?|jars?|jugs?|bowls?|goblets?|pitchers?|basins?|cauldrons?|kettles?|flasks?|vases?|amphorae?|tripods?|chalices?|ewers?|buckets?|ladles?|pithos|beakers?)\b", re.I)
def entries(I):
    """word -> (set of keys, gloss)"""
    E = {}
    for k, L in I.items():
        for w, g in L: E.setdefault((w, g), set()).add(k)
    return [(w, ks, g) for (w, g), ks in E.items()]
def grc():
    I = collections.defaultdict(list)
    for l in open(LEX + "/kaikki/grc_slim.jsonl"):
        x = json.loads(l)
        if x["pos"] != "noun" or not x["g"]: continue
        w = "".join(c for c in unicodedata.normalize("NFD", x["w"].lower()) if unicodedata.category(c) != "Mn")
        for k in LT.key_list(LT.render("".join(LT.GREEK.get(c, "") for c in w))): I[k].append((x["w"], x["g"]))
    return I
def kai(lang):
    I = collections.defaultdict(list)
    for l in open(f"{LEX}/kaikki/{lang}.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if r.get("pos") != "noun": continue
        f = [x["form"] for x in r.get("forms", []) if "romanization" in x.get("tags", [])] or [r["word"]]
        x = f[0].lower()
        for a, b in (("š","s"),("ṣ","s"),("ṯ","s"),("ś","s"),("ṭ","t"),("ḫ","k"),("ḥ","k"),("ġ","g"),("ẓ","s"),("ḏ","d"),("q","k"),("y","j"),("h","")): x = x.replace(a, b)
        s = "".join(c for c in unicodedata.normalize("NFD", x).upper() if c.isascii() and c.isalpha()); gl = "; ".join(g for z in r.get("senses", []) for g in z.get("glosses", []))
        if len(s) < 2 or not gl: continue
        for k in LT.key_list(LT.render(s)): I[k].append((f[0], gl))
    return I
import importlib.util
L = {"Greek": grc(), "Akkadian": LH.akkadian_index()[0], "Hebrew": LH.hebrew_index()[0], "Aramaic": kai("Aramaic"), "Hittite": LH.hittite_hpm_index()[0],
     "Luwian, Lycian, Lydian, Palaic": LH.ediana_index()[0], "Sumerian": kai("Sumerian"), "Egyptian": kai("Egyptian")}
E = {k: entries(v) for k, v in L.items() if v}
def near(a, b):
    """same key, or the longer consonant skeleton has one extra final consonant"""
    if a == b: return True
    ca, cb = a[1], b[1]
    return min(len(ca), len(cb)) >= 3 and abs(len(ca) - len(cb)) == 1 and ca[:min(len(ca), len(cb))] == cb[:min(len(ca), len(cb))]
def setup(words):
    """per language: vessel flags and word-by-entry hit matrix"""
    out = {}
    for k, ent in E.items():
        KW = [LT.keys_of(w) for w in words]
        H = np.array([[any(near(a, b) for a in kw for b in ks) for _, ks, _ in ent] for kw in KW], bool); v = np.array([bool(VES.search(g)) for _, _, g in ent]); out[k] = (H, v, ent)
    return out
def pval(H, v, rows, rng, nd):
    """words hitting a vessel entry, against the vessel label moved to random entries"""
    h = H[rows]; o = int(h[:, v].any(1).sum()); n = int(v.sum()); cols = np.flatnonzero(h.any(0)); N = h.shape[1]
    if not len(cols): return o, 0.0, 1.0
    sub = h[:, cols]; pr = n / N; z = np.zeros(nd, int)
    for i in range(nd): z[i] = sub[:, rng.random(len(cols)) < pr].any(1).sum()
    return o, float(z.mean()), float((1 + (z >= o).sum()) / (nd + 1))
LB = "ti-ri-po di-pa a-pi-po-re-we a-po-re-we ka-ra-te-ra u-do-ro i-po-no ke-ni-qa pi-je-ra₃ qe-to ka-ti ku-ru-su-pa₃ qe-ra-na a-ta-ra".split()
LA = "QA-PA₃ SU-PU KA-RO-PA₃ SU-PA₃-RA PA-TA-QE".split(); LA6 = LA + ["DA-RO-PA"]
if __name__ == "__main__":
    rng = np.random.default_rng(388); res = {"test": "Z388", "vessel_entries": {k: [int(sum(bool(VES.search(g)) for _, _, g in e)), len(e)] for k, e in E.items()}}
    S = setup(LB); usable = [i for i, w in enumerate(LB) if LT.keys_of(w)]; res["lb_usable"] = [LB[i] for i in usable]
    res["known_answer_all"] = {k: dict(zip(("obs", "exp", "p"), pval(H, v, usable, rng, ND))) for k, (H, v, _) in S.items()}
    r = random.Random(388); sig = collections.Counter(); D = 200
    for _ in range(D):
        rows = r.sample(usable, 5)
        for k, (H, v, _) in S.items(): sig[k] += pval(H, v, rows, rng, 200)[2] < .05
    pw = {k: sig[k] / D for k in E}; worst = max(v for k, v in pw.items() if k != "Greek"); res["power_five_words"] = pw
    res["gate"] = dict(greek=pw["Greek"], worst_wrong=worst, verdict="PASS" if pw["Greek"] >= .6 and worst <= .2 else ("SAFE, LOW POWER" if worst <= .2 and res["known_answer_all"]["Greek"]["p"] < .05 else "FAIL"))
    print(res["vessel_entries"], res["known_answer_all"], pw, res["gate"], flush=True)
    for nm, W in (("linear_a_HT31", LA), ("linear_a_with_DA-RO-PA", LA6)):
        S = setup(W); res[nm] = {}
        for k, (H, v, ent) in S.items():
            o, e, p = pval(H, v, list(range(len(W))), rng, ND)
            res[nm][k] = dict(obs=o, exp=round(e, 2), p=round(p, 4), hits={W[i]: sorted({ent[j][0] + ": " + ent[j][2][:50] for j in np.flatnonzero(H[i] & v)})[:5] for i in range(len(W)) if (H[i] & v).any()})
            print(nm, k, res[nm][k])
        res[nm + "_supported"] = [k for k in E if res[nm][k]["p"] < .05 / len(E)]
    json.dump(res, open(ROOT + "/data/z388_result.json", "w"), indent=1, ensure_ascii=False)
