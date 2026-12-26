"""Z397 (data/z397_key.json): trade goods words, with the measure of Z395.
Forward: words written directly before a goods sign, against the dictionary words for that kind of goods.
Reverse: goods whose Semitic names Greek borrowed, looked for in the whole corpus.
SCRIPT=LB (known answers) or LA. Writes data/z397_<script>.json."""
import os, sys, json, re, random, collections, unicodedata
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co"); import z395 as m
FIELD = {"spices": r"aromatic|spice|cumin|sesame|coriander|perfume|incense|resin|myrrh|condiment|herb|saffron|cress|\bmint|fennel|cyperus|\bplants?\b", "grain": r"\bgrain|barley|wheat|emmer|flour|cereal|groats|malt", "oil and olives": r"\boil|\bolive", "wine": r"\bwine|\bgrape|\bvine", "figs and fruit": r"\bfigs?\b|fruit",
 "livestock": r"\bsheep|\bgoat|\brams?\b|\bewes?\b|\box(en)?\b|cattle|\bpigs?\b|\bbulls?\b|\blambs?\b", "cloth and wool": r"garment|cloth|textile|\bwool|linen|\bflax|fabric", "metal": r"\bgold|silver|copper|bronze|\bmetal|\btin\b|\blead\b"}
SLB = {"spices": r"^(AROM|CYP|\*12[34]|PYC|KO$|MA$|SA$)", "grain": r"^(GRA|HORD|FAR)", "oil and olives": r"^OL(E|IV)", "wine": r"^VIN", "figs and fruit": r"^(NI|FIC)$", "livestock": r"^(OVIS|CAP|SUS|BOS)", "cloth and wool": r"^(TELA|LANA|\*146|\*158|LIN|TUN)", "metal": r"^(AES|AUR|PL|ARG)"}
SLA = {"spices": r"^cyperus|CYP|AROM|^\*30[1-9]", "grain": r"^grain|^flour|GRA", "oil and olives": r"^oil|^olives?|OLE|OLIV", "wine": r"^wine|VIN|^vinegar", "figs and fruit": r"^figs", "livestock": r"goat|^ram|^ewe|^bull|^bovine|^pig", "cloth and wool": r"cloth|textile|flax|TELA|LANA|wool", "metal": r"^talent|AES|metal"}
WA = re.compile(r"^[A-Z]{1,2}[₂₃]?(-[A-Z]{1,2}[₂₃]?)+$"); WB = re.compile(r"^[a-z]{1,2}[₂₃]?(-[a-z]{1,2}[₂₃]?)+$")
def docs(script):
    if script == "LA": return [[t for t in (o.get("reading") or "").replace("\n", " ").split() if t not in ("𐄁", "𐝫", "—")] for o in json.load(open(ROOT + "/data/objects.json"))]
    import z387; return [[t.text for t in d.tokens if t.kind.value in ("word", "logogram", "numeral")] for d in z387.damos]
def tied(script):
    W, sg = (WA, SLA) if script == "LA" else (WB, SLB); sg = {k: re.compile(v) for k, v in sg.items()}; T = collections.defaultdict(set); allw = set()
    for d in docs(script):
        allw |= {t for t in d if W.match(t) and m.signs(t)}
        for a, b in zip(d, d[1:]):
            if W.match(a) and not W.match(b) and m.signs(a):
                for f, rx in sg.items():
                    if rx.search(b): T[f].add(a)
    n = collections.Counter(w for v in T.values() for w in v); return {f: sorted(w for w in T[f] if n[w] <= 2) for f in FIELD}, sorted(allw)
# goods whose Semitic names Greek borrowed (chrysos, chiton, sesamon, kyminon, kasia, murra, libanos, nardos, krokos, byssos, sakkos, balsamon, kanna, kados,
# galbane, nitron, iaspis, hyssopos, othone, sindon, sukaminos, kinnamomon): fixed list, forms from the dictionaries
GOODS = {"gold": ["ḫurāṣu", "ḥrṣ", "ḥāruṣ"], "linen, tunic": ["kitû", "ktn", "kuttonet"], "sesame": ["šamaššammu", "ššmn", "šumšəmā"], "cumin": ["kamūnu", "kmn", "kammon"], "cassia": ["kasiya", "qṣʿh", "qəṣiʿa"], "myrrh": ["murru", "mr", "mor"], "frankincense": ["labanātu", "lbnt", "ləbona"],
 "nard": ["lardu", "nrd", "nerd"], "saffron": ["kurkānu", "krkm", "karkom"], "fine linen": ["būṣu", "bṣ", "buṣ"], "sack": ["saqqu", "śq", "saq"], "balsam": ["baśāmu", "bšm", "bośem"], "reed": ["qanû", "qn", "qane"], "galbanum": ["ḫelbeneh", "ḥlbn", "ḥelbəna"], "natron": ["nitiru", "ntr", "neter"], "jasper": ["yašpû", "yšp", "yašpe"],
 "hyssop": ["zūpu", "ʾzb", "ʾezob"], "sycamore, mulberry": ["šiqmu", "šqm", "šiqma"], "cinnamon": ["qinnamon", "qnmn", "qinnāmon"], "jar (kados)": ["kandu", "kd", "kad"]}
LBK = {"gold": "ku-ru-so", "linen, tunic": "ki-to", "sesame": "sa-sa-ma", "cumin": "ku-mi-no"}
def main():
    sc = os.environ["SCRIPT"]; rng = np.random.default_rng(397); r = random.Random(397); T, A = tied(sc); res = {"script": sc, "corpus_words": len(A), "tied_words": T, "forward": {}}; L = m.load()
    for k in ("Akkadian", "All Semitic", "Greek", "Hittite"):
        res["forward"][k] = {}
        for f, W in T.items():
            fl = m.flags(L[k], re.compile(FIELD[f], re.I))
            if len(W) < 3 or fl.sum() < 5: continue
            W = W if len(W) <= 60 else r.sample(W, 60); n = collections.Counter(len(w.split("-")) for w in W); C = [w for w in A if w not in T[f] and len(w.split("-")) in n]; C = r.sample(C, min(450, len(C))); U = m.uscore(W + C, L[k], fl, rng)
            b = sorted(W, key=lambda w: U[w][1])[:4]; res["forward"][k][f] = dict(words=len(W), entries=int(fl.sum()), mean_u_expected_p=m.setp(U, [w for w in W if sum(len(c.split("-")) == len(w.split("-")) for c in C) >= n[len(w.split("-"))]], C, rng), best=[(w, round(U[w][0], 2), round(U[w][1], 3), next(x for x in L[k]["ent"][U[w][2]] if re.search(FIELD[f], x[1], re.I))) for w in b])
    # reverse: nearest corpus word to each good, against random Semitic nouns with the same consonant count
    C = m.index([(w.replace("-", ""), w, False) for w in A]); g = {}
    S = L["All Semitic"]; fl = [i for i in range(S["n"])]; sq = {n: [S["K"][i] for i in fl if S["nc"][i] == n] for n in range(1, 6)}
    def near(s): d = m.dists(s, C); j = int(d.argmin()); return float(d[j]), C["ent"][j][0][1]
    base = {n: np.array([near(s)[0] for s in r.sample(sq[n], min(500, len(sq[n])))]) for n in (2, 3, 4, 5)}
    for good, F in GOODS.items():
        s = [m.seq(f) for f in F]; h = [near(x) for x in s]; nc = [min(5, max(2, sum(c != "" for c, _ in x))) for x in s]; p = [float((base[n] <= d + 1e-9).mean()) for (d, _), n in zip(h, nc)]; j = int(np.argmin(p[:1] + p[2:])) ; j = j if j == 0 else j + 1
        g[good] = dict(akkadian=(F[0], h[0][1], round(h[0][0], 2), round(p[0], 3)), hebrew_or_aramaic=(F[2], h[2][1], round(h[2][0], 2), round(p[2], 3)), best_p=round(min(p[0], p[2]), 3))
        if sc == "LB" and good in LBK: g[good]["true_word"] = (LBK[good], [round(float(m.dists(x, C)[C["K"].index(m.signs(LBK[good]))]), 2) if m.signs(LBK[good]) in C["K"] else None for x in s])
    q = [v["akkadian"][3] for v in g.values()]; nb = [min(5, max(2, sum(c != "" for c, _ in m.seq(F[0])))) for F in GOODS.values()]
    sim = np.array([np.mean([(base[n] <= r.choice(base[n]) + 1e-9).mean() for n in nb]) for _ in range(2000)]); res["reverse"] = dict(goods=g, mean_p_akkadian=round(float(np.mean(q)), 3), expected=round(float(sim.mean()), 3), p=round(float((1 + (sim <= np.mean(q)).sum()) / 2001), 4))
    json.dump(res, open(f"{ROOT}/data/z397_{sc}.json", "w"), indent=1, ensure_ascii=False)
    print({f: len(v) for f, v in T.items()})
    for k, v in res["forward"].items():
        for f, x in v.items(): print(k, "|", f, x["words"], x["entries"], x["mean_u_expected_p"], [(a[0], a[2], a[3][0], a[3][1][:25]) for a in x["best"]])
    print({a: {k: v for k, v in b.items()} for a, b in g.items()}); print({k: v for k, v in res["reverse"].items() if k != "goods"})
if __name__ == "__main__": main()
