"""Z164: Linear A-internal known-answer test of the goods-inventory idea. Linear A commodity signs whose meaning is secure
from Linear B (GRA, NI, OLIV, OLE, VIN, CYP, VIR, *21 sheep, *22 / CAP goat, *23 cattle) are hidden among all Linear A signs
that stand before a numeral 2+ times; Minoan lore (data/lore/minoan/goods_inventory.json) must find them. Observables: measured
(a fraction among the numerals that follow) vs counted, size of the whole-number part, sex mark (F/M in the sign name).
Readings: exact assignment and greedy; lists: M1 top-3. Primary arm without abundance (abundance lore is contaminated)."""
import os, sys, re, json, math, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B
ROOT = B.ROOT; LORE = json.load(open(ROOT + "/data/lore/minoan/goods_inventory.json"))["present"]
GOLD = {"GRA": "wheat", "NI": "figs", "OLIV": "olives", "OLE": "oil", "VIN": "wine", "CYP": "cyperus", "VIR": "man",
        "*21": "sheep", "*22": "goat", "CAP": "goat", "*23": "cattle"}
MEAS = ["measured", "count"]
def build():
    import aegean
    occ = []
    for d in aegean.load("lineara"):
        T = [(t.kind.value, t.text) for t in d.tokens]; did = str(getattr(d.meta, "name", None) or id(d))
        for i, (k, x) in enumerate(T):
            if k != "logogram": continue
            b0 = re.split(r"[+\[ ]", x)[0]; sexed = bool(re.match(r"^(\*\d+[FM]|[A-Z]{2,}[mf])$", b0)); b = b0[:-1] if sexed else b0
            j = i + 1; v = 0.0; frac = False
            while j < len(T) and T[j][0] == "numeral":
                t = T[j][1].replace("≈ ", "")
                if "⁄" in t: frac = True
                else:
                    try: v += int(t)
                    except ValueError: pass
                j += 1
            if j == i + 1: continue
            occ.append(dict(s=b, doc=did, meas="measured" if frac else "count", size=B.size(v) if v >= 1 else None, sexed=sexed))
    by = collections.Counter(o["s"] for o in occ)
    return [o for o in occ if by[o["s"]] >= 2]
def unary(occ, specs, use_abund):
    keep = B.MEAS; B.MEAS = MEAS
    try:
        by = collections.defaultdict(list)
        for o in occ: by[o["s"]].append(o)
        signs = sorted(by); N = len(occ); names = sorted(specs); Sm = np.zeros((len(signs), len(names)))
        for j, c in enumerate(names):
            sp = specs[c]; pm, ps = B.profile(sp)
            for i, s in enumerate(signs):
                L = by[s]; u = np.mean([math.log(pm[o["meas"]] * 2) + (math.log(ps[o["size"]] * len(B.SIZES)) if o["size"] else 0.0) for o in L])
                fs = np.mean([o["sexed"] for o in L]); q = 0.6 if sp["sexed"] else 0.03; u += fs * math.log(q / 0.3) + (1 - fs) * math.log((1 - q) / 0.7)
                if use_abund:
                    share = len(L) / N; band = 2 if share >= 0.10 else 1 if share >= 0.01 else 0; u += math.log([0.7, 0.25, 0.05][abs(band - B.BANDS.index(sp["abundance"]))])
                Sm[i, j] = u
        return signs, names, Sm
    finally: B.MEAS = keep
def scores(signs, names, Sm):
    g = lambda s: GOLD.get(s); avail = [c for c in names if any(g(s) == c for s in signs)]
    x = B.assign(Sm); ex = np.mean([g(signs[int(np.argmax(x[:, names.index(c)]))]) == c for c in avail])
    gr = np.mean([g(signs[int(np.argmax(Sm[:, names.index(c)]))]) == c for c in avail])
    m1 = np.mean([any(g(signs[i]) == c for i in np.argsort(-Sm[:, names.index(c)])[:3]) for c in avail])
    per = {c: signs[int(np.argmax(Sm[:, names.index(c)]))] for c in avail}
    return dict(exact=round(float(ex), 3), greedy=round(float(gr), 3), m1=round(float(m1), 3), n_goods=len(avail), n_signs=len(signs), greedy_choice=per)
if __name__ == "__main__":
    occ = build(); rng = random.Random(164); out = {}
    for ab in (False, True):
        r = scores(*unary(occ, LORE, ab)); sh = []
        for _ in range(500):
            keys = sorted(LORE); specs = [LORE[k] for k in keys]; rng.shuffle(specs); sh.append(scores(*unary(occ, dict(zip(keys, specs)), ab)))
        r["shuffled"] = {k: {"mean": round(float(np.mean([x[k] for x in sh])), 3), "q95": round(float(np.quantile([x[k] for x in sh], .95)), 3),
                             "p": (sum(x[k] >= r[k] for x in sh) + 1) / 501} for k in ("exact", "greedy", "m1")}
        out["with_abundance" if ab else "primary_no_abundance"] = r; print(json.dumps(r, ensure_ascii=False), flush=True)
    json.dump(out, open(ROOT + "/data/z164_la_known_signs.json", "w"), indent=1, ensure_ascii=False)
