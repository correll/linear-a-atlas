"""Z398 (data/z398_key.json): are Semitic spice names found on spice tablets? For each spice whose Semitic name Greek
borrowed: the nearest word on tablets with a spice sign, against equally large sets of words from other tablets (u), then the
mean u of the spices against that of random Semitic nouns. PART=goods. PART=clean: does the forward test of Z397 work on
Linear B when it is given real goods words, and when names are mixed in? Writes data/z398_<part>_<script>.json."""
import os, sys, json, re, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co"); import z397 as z; m = z.m
SP = ["sesame", "cumin", "cassia", "myrrh", "frankincense", "nard", "saffron", "balsam", "reed", "galbanum", "hyssop", "cinnamon"]
CLEAN = {"spices": "ko-ri-ja-do-no ku-mi-no sa-sa-ma ma-ra-tu-wo ka-na-ko mi-ta ku-pa-ro ko-no se-ri-no ka-ra-ko", "cloth and wool": "ki-to pa-wo tu-na-no we-a₂-no ri-no pa-we-a te-pa", "metal": "ka-ko ku-ru-so mo-ri-wo-do a-ku-ro ku-wa-no"}
def main():
    P, sc = os.environ["PART"], os.environ["SCRIPT"]; rng = np.random.default_rng(398); r = random.Random(398); res = {}; T, A = z.tied(sc); W = z.WA if sc == "LA" else z.WB
    if P == "goods":
        L = m.load()["All Semitic"]; rx = re.compile((z.SLA if sc == "LA" else z.SLB)["spices"]); D = [d for d in z.docs(sc)]; on = sorted({t for d in D if any(rx.search(t) for t in d if not W.match(t)) for t in d if W.match(t) and m.signs(t)}); n = len(on)
        ln = collections.Counter(min(6, len(w.split("-"))) for w in on); by = {k: [i for i, w in enumerate(A) if min(6, len(w.split("-"))) == k] for k in ln}; C = m.index([(w.replace("-", ""), w, False) for w in A]); pos = {e[1]: i for i, E in enumerate(C["ent"]) for e in E}
        by = {k: [pos[A[i]] for i in v if A[i] in pos] for k, v in by.items()}; O = np.array([pos[w] for w in on if w in pos]); ln = collections.Counter(min(6, len(w.split("-"))) for w in on if w in pos)
        R = [np.concatenate([rng.choice(by[k], c, replace=False) for k, c in ln.items()]) for _ in range(300)]
        def u(forms):
            d = np.min([m.dists(m.seq(f), C) for f in forms], 0); o = d[O].min(); q = np.array([d[x].min() for x in R]); j = O[d[O].argmin()]; return float(((q < o - 1e-9).sum() + .5 * (abs(q - o) < 1e-9).sum()) / 300), round(float(o), 2), C["ent"][j][0][1]
        g = {s: u(z.GOODS[s]) for s in SP}; nc = [[min(5, max(2, sum(c != "" for c, _ in m.seq(f)))) for f in z.GOODS[s]] for s in SP]; pool = {c: [L["ent"][i][0][0] for i in np.flatnonzero(L["nc"] == c)] for c in range(2, 6)}
        rnd = [u([r.choice(pool[c]) for c in x])[0] for _ in range(60) for x in nc]; rnd = np.array(rnd).reshape(60, len(SP)); sim = np.array([np.mean([rnd[rng.integers(60), j] for j in range(len(SP))]) for _ in range(5000)]); o = np.mean([v[0] for v in g.values()])
        res = dict(tablet_words=n, goods=g, mean_u=round(float(o), 3), expected=round(float(sim.mean()), 3), p=round(float((1 + (sim <= o).sum()) / 5001), 4))
    else:
        L = m.load()
        for f, s in CLEAN.items():
            G = [w for w in s.split() if m.signs(w)]; other = r.sample([w for w in A if w not in G and len(w.split("-")) in (2, 3, 4, 5)], 450)
            for k in ("Greek", "All Semitic", "Hittite"):
                fl = m.flags(L[k], re.compile(z.FIELD[f], re.I)); U = m.uscore(G + other, L[k], fl, rng); x = dict(words=len(G), clean=m.setp(U, G, other, rng), best=[(w, round(U[w][1], 2), next(y for y in L[k]["ent"][U[w][2]] if re.search(z.FIELD[f], y[1], re.I))[0]) for w in sorted(G, key=lambda w: U[w][1])[:5]])
                for share in (.5, .25): x[f"found in draws when {share:.0%} are goods words"] = float(np.mean([m.setp(U, G + r.sample(other, int(len(G) / share) - len(G)), other, rng, 400)[2] < .05 for _ in range(60)]))
                res[f"{f} | {k}"] = x
    json.dump(res, open(f"{ROOT}/data/z398_{P}_{sc}.json", "w"), indent=1, ensure_ascii=False); [print(k, v) for k, v in res.items()]
if __name__ == "__main__": main()
