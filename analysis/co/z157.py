"""Z157: lore as a concept inventory, words matched to concepts by integer programming (owner 11 Dec 2026: 'if I know that
they traded oil, then oil is a likely word. If there is no oil, then not').

Known-answer test on Early Dynastic IIIb Sumerian (ORACC epsd2/admin/ed3b, CC0; local copy outside the repo).
The commodity nouns are NOT treated as goods signs here: every noun is an unknown written form. Lore
(data/lore/sumerian/goods_inventory.json) lists the goods that were traded, how each is measured and how common it is.
Observed per occurrence of a written form: whether it is the first word on an amount line (the goods slot), the class
of the measure unit on that line (capacity / weight / length / area / none = counted), and the size of the amount.
Score(word, concept) = summed log likelihood ratio of the word's occurrences under the concept's lore profile against
the corpus background (word-blind), plus a slot term and an abundance term. The integer program gives every traded
good at least one word ('they traded oil, so there is an oil word'), each word at most one good, each good at most K
words; words may stay unassigned (score 0). Lemmas from ORACC are read ONLY by gold() for scoring.
Usage: z157.py describe | run [archives=dev|test|all] [arms] ; env Z157_OUT for the output file."""
import os, sys, json, math, random, collections
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z156_sux_corpus as S
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
LORE = json.load(open(ROOT + "/data/lore/sumerian/goods_inventory.json"))
UNIT = {"sila": "cap_S", "ban": "cap_S", "niŋbanda": "cap_S", "gur": "cap_L", "mana": "wt_L", "giŋ": "wt_S",
        "kuš": "length", "zipah": "length", "šudua": "length", "umbin": "length", "dana": "length", "uš": "length", "iku": "area"}
MEAS = ["cap_S", "cap_L", "wt_S", "wt_L", "length", "area", "count", "other"]
SIZES = ["lt1", "1", "2-9", "10-99", "100+"]
BANDS = ["rare", "common", "staple"]
K = 3                     # words per concept at most (spelling variants)
P_IN, P_SLOT = 0.85, 0.6  # weight of the lore profile against a flat spread; share of a goods word's uses in the goods slot
# gold: ORACC citation form (and guide word where a form is ambiguous) -> concept; used for scoring only
GOLD_CF = {"še": "barley", "ziz": "emmer", "zid": "flour", "dabin": "flour", "munu": "malt", "kaš": "beer", "ninda": "bread",
           "i": "oil", "zulum": "dates", "gaʾar": "cheese", "kud": "fish", "šum": "garlic", "udu": "sheep", "maš": "goat",
           "uzud": "goat", "gud": "cattle", "ab": "cattle", "šah": "pig", "anše": "donkey", "kunga": "donkey", "siki": "wool",
           "tug": "garment", "bardul": "garment", "kug": "silver", "urudu": "copper", "gi": "reed", "ŋeš": "timber",
           "dug": "pot", "ašag": "field", "lu": "man", "guruš": "man", "nita": "man", "munus": "woman", "geme": "woman",
           "dumu": "child", "dumumunus": "child", "dumunita": "child"}
GOLD_CFGW = {("sila", "lamb"): "lamb", ("kuš", "skin"): "hide"}
NSYS = {"ban₂": "cap_S", "barig": "cap_S", "iku": "area", "eše₃": "area", "eše": "area", "bur₃": "area", "burʾu": "area"}
def numsys(form):
    """measure class carried inside an ED numeral (e.g. 2(barig@c) is capacity, 3(iku@c) area); None = plain counting"""
    import re
    m = re.match(r"[\d/n+]+\(([^)@]+)", form or "")
    return NSYS.get(m.group(1)) if m else None
def size(v): return "lt1" if v < 1 else "1" if v == 1 else "2-9" if v < 10 else "10-99" if v < 100 else "100+"
def unitclass(cf): return UNIT.get(cf, "other")

def build():
    """tablets -> list of occurrences dict(w, doc, archive, gslot, meas, size); plus lemma counts per form"""
    cat = json.load(open(S.SRC + "/catalogue.json"))["members"]; occ = []; lem = collections.defaultdict(collections.Counter)
    for f in sorted(os.listdir(S.SRC + "/corpusjson")):
        J = json.load(open(S.SRC + "/corpusjson/" + f)); tid = J["textid"]; m = cat.get(tid, {})
        if m.get("object_type") != "tablet": continue
        arch = m.get("provenience") or "uncertain"; lines, cur = [], []
        for t in S.walk({"cdl": J["cdl"]}, []):
            if t == "LINE":
                if cur: lines.append(cur)
                cur = []; continue
            x = t["f"]; p = x.get("pos") or ""
            if p == "n":
                cur.append(("num", S.numval(x.get("form")))); ns = numsys(x.get("form"))
                if ns: cur.append(("nsys", ns))
            elif p == "N" and x.get("gw") == "unit": cur.append(("unit", unitclass(x.get("cf"))))
            elif p in S.WORDPOS or p.startswith("V"):
                w = x.get("form"); cur.append(("word", w)); lem[w][(x.get("cf"), x.get("gw"))] += 1
        if cur: lines.append(cur)
        for L in lines:
            nums = [v for k, v in L if k == "num" and v is not None]
            units = [v for k, v in L if k == "unit"]; nsys = [v for k, v in L if k == "nsys"]
            if not units and nsys: units = ["area"] if "area" in nsys else ["cap_S"]
            first = True
            for k, v in L:
                if k != "word": continue
                g = bool(nums) and first; first = False
                occ.append(dict(w=v, doc=tid, archive=arch, gslot=g, meas=(units[0] if units else "count") if g else None,
                                size=size(sum(nums)) if g else None))
    return occ, lem

def gold(lem):
    out = {}
    for w, C in lem.items():
        (cf, gw), n = C.most_common(1)[0]
        if n / sum(C.values()) < 0.5: continue
        c = GOLD_CFGW.get((cf, gw)) or (GOLD_CF.get(cf) if (cf, gw) not in (("sila", "unit"), ("kuš", "unit")) and not (cf == "sila" and gw != "lamb") and not (cf == "kuš" and gw != "skin") else None)
        if c: out[w] = c
    return out

def profile(spec):
    pm = {m: (1 - P_IN) / len(MEAS) + P_IN * spec["measured"].get(m, 0.0) for m in MEAS}
    ps = {s: 0.4 / len(SIZES) + (0.6 / len(spec["sizes"]) if s in spec["sizes"] else 0.0) for s in SIZES}
    return pm, ps

def scores(occ, concepts, use_profile=True, use_abund=True):
    """concepts: name -> lore spec. Returns words, names, matrix S[w, c]"""
    g = [o for o in occ if o["gslot"]]
    bg = collections.Counter((o["meas"], o["size"]) for o in g); nbg = sum(bg.values())
    pbg = lambda m, s: (bg[(m, s)] + 1) / (nbg + len(MEAS) * len(SIZES))
    pcs = len(g) / max(1, len(occ))
    by = collections.defaultdict(list)
    for o in occ: by[o["w"]].append(o)
    docs = {w: len({o["doc"] for o in L}) for w, L in by.items()}
    gs = {w: sum(o["gslot"] for o in L) for w, L in by.items()}
    words = sorted(w for w in by if docs[w] >= 2 and gs[w] >= 2)
    names = sorted(concepts); Sm = np.zeros((len(words), len(names)))
    prof = {c: profile(concepts[c]) for c in names}
    for i, w in enumerate(words):
        L = by[w]; ng = gs[w]; nn = len(L) - ng
        slot = ng * math.log(P_SLOT / pcs) + nn * math.log((1 - P_SLOT) / (1 - pcs)) if pcs < 1 else 0.0
        share = ng / max(1, len(g)); band = 2 if share >= 0.02 else 1 if share >= 0.002 else 0
        for j, c in enumerate(names):
            pm, ps = prof[c]; s = slot
            if use_profile:
                s += sum(math.log(pm[o["meas"]] * ps[o["size"]] / pbg(o["meas"], o["size"])) for o in L if o["gslot"])
            if use_abund and "abundance" in concepts[c]:
                d = abs(band - BANDS.index(concepts[c]["abundance"])); s += math.log([0.7, 0.25, 0.05][d])
            Sm[i, j] = s
    return words, names, Sm

def solve(Sm, require, k=K):
    """max sum S x; each word <= 1 concept; each concept <= k words; concepts in 'require' >= 1 word"""
    nw, nc = Sm.shape; n = nw * nc; c = -Sm.ravel()
    A = lil_matrix((nw + 2 * nc, n)); lo = np.zeros(nw + 2 * nc); hi = np.zeros(nw + 2 * nc)
    for i in range(nw):
        A[i, i * nc:(i + 1) * nc] = 1; lo[i] = 0; hi[i] = 1
    for j in range(nc):
        A[nw + j, j::nc] = 1; lo[nw + j] = 1 if require[j] else 0; hi[nw + j] = k
    res = milp(c, constraints=LinearConstraint(A.tocsr(), lo, hi), integrality=np.ones(n), bounds=Bounds(0, 1),
               options=dict(time_limit=60))
    x = np.round(res.x).reshape(nw, nc) if res.x is not None else np.zeros((nw, nc))
    return x, res.status

def evaluate(words, names, Sm, x, G, fam, present):
    """hit@1 per present concept with a gold word among the candidates; family hit; precision"""
    avail = {c for c in present if any(G.get(w) == c for w in words)}
    hits, fh, per = 0, 0, {}
    for j, c in enumerate(names):
        if c not in avail: continue
        idx = [i for i in range(len(words)) if x[i, j] > 0.5]
        if not idx: per[c] = None; continue
        i = max(idx, key=lambda i: Sm[i, j]); w = words[i]
        ok = G.get(w) == c; hits += ok; fh += fam.get(G.get(w)) == fam[c]; per[c] = (w, G.get(w))
    asg = [(words[i], names[j]) for i, j in zip(*np.nonzero(x > 0.5))]
    prec = sum(G.get(w) == c for w, c in asg) / max(1, len(asg))
    fprec = sum(fam.get(G.get(w)) == fam.get(c) for w, c in asg) / max(1, len(asg))
    return dict(n_avail=len(avail), hit=hits / max(1, len(avail)), fam_hit=fh / max(1, len(avail)), n_assigned=len(asg),
                prec=round(prec, 3), fam_prec=round(fprec, 3), per=per)

def greedy(Sm):
    x = np.zeros_like(Sm)
    for j in range(Sm.shape[1]): x[int(np.argmax(Sm[:, j])), j] = 1
    return x

PRES = LORE["present"]; ABS = {k: v for k, v in LORE["absent"].items() if not k.startswith("_")}
FAM = {c: v["family"] for c, v in {**PRES, **ABS}.items()}
def arm(occ, G, name, rng=None):
    if name == "full":
        C = PRES; w, n, Sm = scores(occ, C); x, st = solve(Sm, [True] * len(n))
    elif name == "profile_only":
        C = PRES; w, n, Sm = scores(occ, C, use_abund=False); x, st = solve(Sm, [True] * len(n))
    elif name == "abund_only":
        C = PRES; w, n, Sm = scores(occ, C, use_profile=False); x, st = solve(Sm, [True] * len(n))
    elif name == "nopres":   # no lore about what was traded: look-alike absent goods added, nothing required, no abundance
        C = {**PRES, **ABS}; w, n, Sm = scores(occ, C, use_abund=False); x, st = solve(Sm, [False] * len(n))
    elif name == "greedy":
        C = PRES; w, n, Sm = scores(occ, C); x, st = greedy(Sm), 0
    elif name == "shuffled":  # profiles and abundance permuted among the present goods
        keys = sorted(PRES); specs = [PRES[k] for k in keys]; rng.shuffle(specs)
        C = {k: dict(s, family=PRES[k]["family"]) for k, s in zip(keys, specs)}
        w, n, Sm = scores(occ, C); x, st = solve(Sm, [True] * len(n))
    r = evaluate(w, n, Sm, x, G, FAM, set(PRES)); r["status"] = int(st); r["n_words"] = len(w); return r

if __name__ == "__main__":
    occ, lem = build(); G = gold(lem); mode = sys.argv[1] if len(sys.argv) > 1 else "describe"
    DEV = lambda o: o["archive"] == "Girsu"; TEST = lambda o: o["archive"] != "Girsu"
    if mode == "describe":
        for nm, f in (("dev", DEV), ("test", TEST)):
            O = [o for o in occ if f(o)]; w, n, Sm = scores(O, PRES)
            av = sorted({G[x] for x in w if x in G}); print(nm, "tablets", len({o["doc"] for o in O}), "occurrences", len(O),
                  "goods-slot", sum(o["gslot"] for o in O), "candidates", len(w), "present goods with a gold form among candidates", len(av), "of", len(PRES))
            print("  missing:", sorted(set(PRES) - set(av)))
            print("  measures:", collections.Counter(o["meas"] for o in O if o["gslot"]).most_common())
        sys.exit()
    # run: archive set x size x seed; arms; shuffled control
    which = sys.argv[2] if len(sys.argv) > 2 else "test"; arms = (sys.argv[3] if len(sys.argv) > 3 else "full,profile_only,abund_only,nopres,greedy").split(",")
    NSH_FULL, NSH_SUB = int(os.environ.get("Z157_NSH", 100)), int(os.environ.get("Z157_NSH_SUB", 20))
    sizes = [int(s) if s != "all" else None for s in os.environ.get("Z157_SIZES", "34,100,300,all").split(",")]
    O = [o for o in occ if (DEV if which == "dev" else TEST)(o)]; docs = sorted({o["doc"] for o in O}); out = []
    for n in sizes:
        for seed in ([0] if n is None else range(5)):
            rng = random.Random(1000 * (n or 0) + seed)
            keep = set(docs) if n is None else set(rng.sample(docs, n)); Os = [o for o in O if o["doc"] in keep]
            row = dict(size=n or len(docs), seed=seed)
            for a in arms:
                r = arm(Os, G, a); row[a] = {k: v for k, v in r.items() if k != "per"}
                if a == "full": row["full_per"] = {c: list(v) if v else None for c, v in r["per"].items()}
            nsh = NSH_FULL if n is None else NSH_SUB
            sh = [arm(Os, G, "shuffled", rng)["hit"] for _ in range(nsh)]
            row["shuffled"] = dict(n=nsh, mean=round(float(np.mean(sh)), 3), q95=round(float(np.quantile(sh, 0.95)), 3),
                                   p_ge_full=(sum(s >= row["full"]["hit"] for s in sh) + 1) / (nsh + 1))
            out.append(row); print(json.dumps({k: (v if k in ("size", "seed", "shuffled") else {kk: vv for kk, vv in v.items() if kk in ("hit", "fam_hit", "prec", "n_avail", "n_assigned")} if isinstance(v, dict) and k != "full_per" else None) for k, v in row.items() if k != "full_per"}), flush=True)
    json.dump(dict(archives=which, rows=out), open(os.environ.get("Z157_OUT", ROOT + "/data/_scratch/z157_%s.json" % which), "w"), indent=1, ensure_ascii=False)
