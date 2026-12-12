"""Z158: the owner's lore idea at the level Linear A actually needs it - which commodity SIGN means which good.
Known answer: Linear B (Knossos, Pylos tablets, DAMOS via pyaegean); the logograms are hidden (treated as unknown signs),
measure signs stay visible (as Linear A's fractions do). Lore: data/lore/mycenaean/goods_inventory.json (informed: written by
someone who knows the logograms - a best-case test). Observed per sign use: measure class that follows (dry T, liquid S,
weight L M N P Q, small volume V Z only, none = counted), size of the number, whether the sign carries a sex mark.
Unary score = mean log LR per use (flat background) + sex term + abundance term; the integer program is an exact assignment
(scipy linear_sum_assignment: each good one sign, each sign at most one good). Relational arm: + lam x cosine of the signs'
tablet-context vectors for goods lore says are recorded together or belong to one family (local search, z157_iter.sa_match).
Gold (scoring only): GOLD map below. Usage: z158.py describe | run"""
import os, sys, re, json, math, random, collections
import numpy as np
from scipy.optimize import linear_sum_assignment
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
LORE = json.load(open(ROOT + "/data/lore/mycenaean/goods_inventory.json"))
PRES = LORE["present"]; ABS = {k: v for k, v in LORE["absent"].items() if not k.startswith("_")}; TOG = [tuple(p) for p in LORE["together"]]
MEASIGN = {"T": "dry", "S": "liquid", "V": "vol_small", "Z": "vol_small", "L": "weight", "M": "weight", "N": "weight", "P": "weight", "Q": "weight"}
MEAS = ["dry", "liquid", "weight", "vol_small", "count"]; SIZES = ["1", "2-9", "10-99", "100+"]; BANDS = ["rare", "common", "staple"]
GOLD = {"GRA": "wheat", "HORD": "barley", "FAR": "flour", "NI": "figs", "OLIV": "olives", "AROM": "spice", "KO": "spice", "CYP": "spice",
        "CROC": "saffron", "OLE": "oil", "VIN": "wine", "ME": "honey", "OVIS": "sheep", "CAP": "goat", "SUS": "pig", "BOS": "cattle",
        "EQU": "horse", "VIR": "man", "MUL": "woman", "LANA": "wool", "TELA": "cloth", "TUN": "tunic", "AES": "bronze", "AUR": "gold",
        "ROTA": "wheel", "BIG": "chariot", "CUR": "chariot", "ARM": "armour"}
def base(t): return re.split(r"[:;+\[\]]", t)[0].strip()
def vessel(b): return "VAS" in b
def gold_of(b): return "vessel" if vessel(b) else GOLD.get(b)
def size(v): return "1" if v <= 1 else "2-9" if v < 10 else "10-99" if v < 100 else "100+"

def build(sites=("Knossos", "Pylos")):
    import aegean
    docs = [d for d in aegean.load("damos") if d.meta.site in sites and d.meta.support == "tablet"]
    occ, ctx = [], {}
    for d in docs:
        T = [(t.kind.value, t.text) for t in d.tokens if t.kind.value in ("word", "logogram", "numeral")]
        tid = d.meta.site + ":" + str(getattr(d.meta, "name", None) or id(d)); bag = []
        for i, (k, x) in enumerate(T):
            if k == "word": bag.append("w:" + x.strip("[]")); continue
            if k != "logogram": continue
            b = base(x)
            if not b or b in MEASIGN: continue
            meas, j = "count", i + 1
            while j < len(T) and T[j][0] == "logogram" and base(T[j][1]) in MEASIGN:
                if meas == "count" or MEASIGN[base(T[j][1])] != "vol_small": meas = MEASIGN[base(T[j][1])] if meas in ("count", "vol_small") else meas
                j += 1
            v = 0
            while j < len(T) and T[j][0] in ("numeral",) or (j < len(T) and T[j][0] == "logogram" and base(T[j][1]) in MEASIGN):
                if T[j][0] == "numeral":
                    try: v += int(re.sub(r"\D", "", T[j][1]) or 0)
                    except ValueError: pass
                elif meas == "count": meas = MEASIGN[base(T[j][1])]
                j += 1
            occ.append(dict(s=b, doc=tid, site=d.meta.site, meas=meas, size=size(v) if v else None, sexed=bool(re.search(r":[mfx]", x))))
            bag.append("s:" + b)
        ctx[tid] = bag
    return occ, ctx

def profile(spec):
    pm = {m: 0.15 / len(MEAS) + 0.85 * spec["measured"].get(m, 0.0) for m in MEAS}
    ps = {s: 0.4 / len(SIZES) + (0.6 / len(spec["sizes"]) if s in spec["sizes"] else 0.0) for s in SIZES}
    return pm, ps

def unary(occ, concepts, use_abund=True):
    by = collections.defaultdict(list)
    for o in occ: by[o["s"]].append(o)
    signs = sorted(s for s, L in by.items() if len({o["doc"] for o in L}) >= 2); N = len(occ)
    names = sorted(concepts); Sm = np.zeros((len(signs), len(names))); prof = {c: profile(concepts[c]) for c in names}
    for i, s in enumerate(signs):
        L = by[s]; share = len(L) / N; band = 2 if share >= 0.10 else 1 if share >= 0.01 else 0; fs = np.mean([o["sexed"] for o in L])
        for j, c in enumerate(names):
            pm, ps = prof[c]; sp = concepts[c]
            u = np.mean([math.log(pm[o["meas"]] * len(MEAS)) + (math.log(ps[o["size"]] * len(SIZES)) if o["size"] else 0.0) for o in L])
            q = 0.6 if sp.get("sexed") else 0.03
            u += fs * math.log(q / 0.3) + (1 - fs) * math.log((1 - q) / 0.7)
            if use_abund and "abundance" in sp: u += math.log([0.7, 0.25, 0.05][abs(band - BANDS.index(sp["abundance"]))])
            Sm[i, j] = u
    return signs, names, Sm

def embed(ctx, docs, signs, dim=20):
    cnt = collections.defaultdict(collections.Counter)
    for t in docs:
        bag = ctx[t]
        for a in bag:
            if not a.startswith("s:"): continue
            for b in bag:
                if b != a: cnt[a[2:]][b] += 1
    F = [k for k, _ in collections.Counter(k for s in signs for k in cnt[s]).most_common(2000)]; fi = {k: i for i, k in enumerate(F)}
    M = np.zeros((len(signs), len(F)))
    for i, s in enumerate(signs):
        for k, v in cnt[s].items():
            if k in fi: M[i, fi[k]] = v
    if M.sum() == 0: return np.zeros((len(signs), 1))
    P = M / M.sum(); pw = P.sum(1, keepdims=True); pf = P.sum(0, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        pm = np.maximum(0, np.log(P / (pw @ pf))); pm[~np.isfinite(pm)] = 0
    U, s, _ = np.linalg.svd(pm, full_matrices=False); k = min(dim, len(s)); E = U[:, :k] * s[:k]
    return E / (np.linalg.norm(E, axis=1, keepdims=True) + 1e-9)

def assign(Sm, optional=False):
    """exact: each concept one sign (or none if optional), signs distinct"""
    nw, nc = Sm.shape
    if optional: Sm = np.vstack([Sm, np.zeros((nc, nc))])   # dummy 'no sign' rows score 0
    r, c = linear_sum_assignment(-Sm.T)
    x = np.zeros((nw, nc))
    for j, i in zip(r, c):
        if i < nw: x[i, j] = 1
    return x

def evaluate(signs, names, Sm, x, fam):
    avail = {gold_of(s) for s in signs if gold_of(s) in PRES}; hits = fh = 0; per = {}
    for j, c in enumerate(names):
        if c not in avail: continue
        idx = [i for i in range(len(signs)) if x[i, j] > 0.5]
        if not idx: per[c] = None; continue
        s = signs[idx[0]]; g = gold_of(s); per[c] = (s, g); hits += g == c; fh += fam.get(g) == fam[c]
    return dict(n_avail=len(avail), hit=round(hits / max(1, len(avail)), 3), fam_hit=round(fh / max(1, len(avail)), 3), per=per)

FAM = {c: v["family"] for c, v in {**PRES, **ABS}.items()}
def arm(occ, ctx, name, rng=None, lam=1.0):
    from z157_iter import sa_match
    C = PRES
    if name == "nopres": C = {**PRES, **ABS}
    if name == "shuffled":
        keys = sorted(PRES); specs = [PRES[k] for k in keys]; rng.shuffle(specs); C = {k: dict(s, family=PRES[k]["family"]) for k, s in zip(keys, specs)}
    signs, names, Sm = unary(occ, C, use_abund=name != "nopres")
    if name in ("full", "shuffled"): x = assign(Sm)
    elif name == "nopres": x = assign(Sm, optional=True)
    elif name == "greedy":
        x = np.zeros_like(Sm); x[Sm.argmax(0), np.arange(len(names))] = 1
    elif name == "relational":
        docs = sorted({o["doc"] for o in occ}); V = embed(ctx, docs, signs); jn = {c: j for j, c in enumerate(names)}
        fams = collections.defaultdict(list)
        for c in names: fams[C[c]["family"]].append(c)
        P = sorted({tuple(sorted((jn[a], jn[b]))) for L in fams.values() for a in L for b in L if a < b} |
                   {tuple(sorted((jn[a], jn[b]))) for a, b in TOG if a in jn and b in jn})
        if Sm.shape[0] < Sm.shape[1]: x = assign(Sm)
        else:
            a, _ = sa_match(Sm, V, P, lam, restarts=10, iters=10000); x = np.zeros_like(Sm); x[a, np.arange(len(names))] = 1
    r = evaluate(signs, names, Sm, x, FAM); r["n_signs"] = len(signs); return r

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "describe"; occ, ctx = build()
    if mode == "describe":
        for site in ("Knossos", "Pylos"):
            O = [o for o in occ if o["site"] == site]; s, n, Sm = unary(O, PRES)
            print(site, "documents", len({o["doc"] for o in O}), "sign uses", len(O), "candidate signs", len(s),
                  "goods with a gold sign", len({gold_of(x) for x in s if gold_of(x) in PRES}), "of", len(PRES))
            print("  measures", collections.Counter(o["meas"] for o in O).most_common())
        sys.exit()
    NSH = int(os.environ.get("Z158_NSH", 200)); out = []
    for site in ("Pylos", "Knossos"):
        O = [o for o in occ if o["site"] == site]; docs = sorted({o["doc"] for o in O})
        for n in (None, 250, 100):
            for seed in ([0] if n is None else range(5)):
                rng = random.Random(7 * (n or 0) + seed); keep = set(docs) if n is None else set(rng.sample(docs, min(n, len(docs))))
                Os = [o for o in O if o["doc"] in keep]; row = dict(site=site, size=n or len(docs), seed=seed)
                for a in ("full", "nopres", "greedy", "relational"):
                    r = arm(Os, ctx, a); row[a] = {k: v for k, v in r.items() if k != "per"}
                    if a == "full": row["full_per"] = {c: list(v) if v else None for c, v in r["per"].items()}
                sh = [arm(Os, ctx, "shuffled", rng)["hit"] for _ in range(NSH if n is None else 40)]
                row["shuffled"] = dict(mean=round(float(np.mean(sh)), 3), q95=round(float(np.quantile(sh, 0.95)), 3), p=(sum(s >= row["full"]["hit"] for s in sh) + 1) / (len(sh) + 1))
                out.append(row); print(site, row["size"], seed, {a: (row[a]["hit"], row[a]["fam_hit"]) for a in ("full", "nopres", "greedy", "relational")}, row["shuffled"], flush=True)
    json.dump(out, open(os.environ.get("Z158_OUT", ROOT + "/data/_scratch/z158.json"), "w"), indent=1, ensure_ascii=False)
