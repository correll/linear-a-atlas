"""Z213: do archaeological finds at a site or room predict which commodity signs its tablets carry? Key: data/z213_key.json
(and its amendment, written before any catalogue existed). Reads the frozen catalogues data/lore/clues/frozen/*.jsonl."""
import os, sys, json, re, glob, math, random, itertools, collections
import numpy as np
from scipy.optimize import linear_sum_assignment
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
import z158 as B, z164 as A
K = json.load(open(ROOT + "/data/z213_key.json")); G2S = K["goods_to_signs"]
S2G = {s: g for g, ss in G2S.items() for s in ss}
LA_GOOD = {"wheat": "grain", "oil": "olive_oil", "wine": "wine", "figs": "figs", "olives": "olives", "cyperus": "aromatics",
           "man": "people_labour", "sheep": "sheep", "goat": "goat", "cattle": "cattle"}
STOP = {"room", "rooms", "house", "houses", "the", "of", "and", "on", "floor", "building", "buildings", "area", "py", "kn", "th", "my", "ti", "kh",
        "palace", "main", "magazine", "magazines", "storeroom", "space", "corridor", "court", "deposit", "quarter", "lower", "upper",
        "odos", "street", "plot", "excavation", "trench", "north", "south", "east", "west", "western", "eastern", "northern", "southern"}
ROMAN = re.compile(r"^[ivxl]+$")
def _toks(x):
    x = re.sub(r"(\d+)\s*-\s*(\d+)", lambda m: " ".join(str(i) for i in range(int(m.group(1)), int(m.group(2)) + 1)) if int(m.group(2)) - int(m.group(1)) < 15 else m.group(0), (x or "").lower())
    return re.sub(r"[^a-z0-9 ]", " ", x).split()
def words(x): return {w for w in _toks(x) if len(w) >= 3 and w not in STOP and not w.isdigit() and not ROMAN.match(w)}
def nums(x): return {w for w in _toks(x) if w.isdigit() or (ROMAN.match(w) and len(w) <= 4 and w not in ("i",))}
def fs_key(site, f):
    f = (f or "").split(" — ")[0]; f = re.sub(r"^[A-Z]{2}, ", "", f); return f.strip()
def matches(clue, fs):
    """Amendment 2 (written before freezing or scoring): the findspot's distinctive words must all occur in the clue's building + room
    text, and if both carry room numbers (ranges expanded, roman numerals counted) they must share one; a findspot with no
    distinctive word matches only on a shared number."""
    fw, fn = words(fs), nums(fs); t = (clue.get("building") or "") + " " + (clue.get("room") or ""); cw, cn = words(t), nums(t)
    if fw: return fw <= cw and (not fn or not cn or bool(fn & cn))
    return bool(fn & cn)
MYC = {"pylos", "mycenaean_sites"}
def load_clues():
    C = []
    for f in sorted([f for f in glob.glob(os.environ.get("CLUEDIR", ROOT + "/data/lore/clues/frozen") + "/*.jsonl") if not os.path.basename(f).startswith("words_")]):
        for line in open(f):
            line = line.strip()
            if line:
                c = json.loads(line); c["_script"] = "Linear B" if os.path.basename(f)[:-6] in MYC else "Linear A"
                if c.get("contemporaneous", "unclear") != "no": C.append(c)
    return C
SITE_ALIAS = {"hagia triada": "Haghia Triada", "ayia triada": "Haghia Triada", "agia triada": "Haghia Triada", "chania": "Khania", "kato zakros": "Zakros",
              "zakro": "Zakros", "mallia": "Malia", "archanes": "Arkhanes", "arkhanes": "Arkhanes", "phaestos": "Phaistos", "palace of nestor": "Pylos", "ano englianos": "Pylos"}
def site_of(c):
    s = (c.get("site") or "").strip(); return SITE_ALIAS.get(s.lower(), s)
def occurrences():
    lb = []
    import aegean
    fsd = {}
    for d in aegean.load("damos"):
        if d.meta.support == "tablet": fsd[d.meta.site + ":" + str(getattr(d.meta, "name", None) or id(d))] = fs_key(d.meta.site, d.meta.findspot)
    occ, _ = B.build(("Knossos", "Pylos", "Thebes", "Mycenae", "Tiryns", "Khania"))
    for o in occ:
        g = B.gold_of(o["s"]); lb.append(dict(s=o["s"], site=o["site"], fs=fsd.get(o["doc"], ""), good=S2G.get(g)))
    O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}; la = []
    for o in A.build():
        ob = O.get(o["doc"], {}); site = ob.get("site", ""); fs = ob.get("findspot") or ""
        la.append(dict(s=o["s"], site=site, fs=fs, good=LA_GOOD.get(A.GOLD.get(o["s"]))))
    return lb, la
def units(occ, clues, level, script=None):
    """unit -> (uses of mapped goods Counter, set of clue goods)"""
    U = collections.defaultdict(collections.Counter)
    for o in occ:
        if o["good"] is None: continue
        u = (o["site"],) if level == "site" else (o["site"], o["fs"])
        if level == "findspot" and not o["fs"]: continue
        U[u][o["good"]] += 1
    U = {u: c for u, c in U.items() if sum(c.values()) >= 20}
    Acl = {}
    for u in U:
        gs = set()
        for c in clues:
            if site_of(c) != u[0] or (script and c["_script"] != script): continue
            if level == "findspot" and not matches(c, u[1]): continue
            gs |= set(c.get("goods", []))
        Acl[u] = gs
    return U, Acl
def S1(U, Acl, goods):
    us = sorted(U); N = sum(sum(U[u][g] for g in goods) for u in us); ng = {g: sum(U[u][g] for u in us) for g in goods}; Gn = len(goods)
    L = {(u, g): math.log((U[u][g] + .5) / (sum(U[u][x] for x in goods) + .5 * Gn)) - math.log((ng[g] + .5) / (N + .5 * Gn)) for u in us for g in goods}
    def stat(prof):
        a = [L[u, g] for u in us for g in goods if g in prof[u]]; b = [L[u, g] for u in us for g in goods if g not in prof[u]]
        return (np.mean(a) - np.mean(b)) if a and b else float("nan")
    obs = stat(Acl); rows = [Acl[u] for u in us]
    if len(us) <= 8: perms = list(itertools.permutations(range(len(us))))
    else: r = random.Random(213); perms = [r.sample(range(len(us)), len(us)) for _ in range(10000)]
    null = [stat({u: rows[p[i]] for i, u in enumerate(us)}) for p in perms]; null = [x for x in null if x == x]
    return dict(units=len(us), attested_pairs=sum(len(Acl[u] & set(goods)) for u in us), S1=round(float(obs), 3) if obs == obs else None,
                p=(sum(x >= obs for x in null)) / len(null) if obs == obs and null else None, n_perm=len(null), clue_goods={"|".join(u): sorted(Acl[u] & set(goods)) for u in us})
def S2(occ, U, Acl, goods, truth, min_uses=10, seed=213):
    us = sorted(U); key = (lambda o: (o["site"],)) if len(us[0]) == 1 else (lambda o: (o["site"], o["fs"]))
    sc = collections.defaultdict(collections.Counter)
    for o in occ:
        k = key(o)
        if k in U: sc[o["s"]][k] += 1
    signs = sorted(s for s, c in sc.items() if sum(c.values()) >= min_uses)
    P = np.array([[sc[s][u] / sum(sc[s].values()) for u in us] for s in signs])
    def assign(cols):
        Q = np.array([[1.0 if g in cols[u] else 0.0 for u in us] for g in goods])
        cos = (Q @ P.T) / (np.linalg.norm(Q, axis=1, keepdims=True) * np.linalg.norm(P, axis=1)[None, :] + 1e-12)
        r, c = linear_sum_assignment(-cos); m = {goods[i]: signs[j] for i, j in zip(r, c)}
        ev = [g for g in goods if truth.get(g) and any(t in signs for t in truth[g])]
        return (np.mean([m[g] in truth[g] for g in ev]) if ev else float("nan")), m, ev
    ex, m, ev = assign(Acl); rng = random.Random(seed); null = []
    for _ in range(1000):
        perm = goods[:]; rng.shuffle(perm); tr = dict(zip(goods, perm))
        null.append(assign({u: {tr[g] for g in Acl[u] if g in tr} for u in us})[0])
    return dict(signs=len(signs), goods_scored=ev, exact=round(float(ex), 3), q95=round(float(np.quantile(null, .95)), 3), p=sum(x >= ex for x in null) / len(null), assignment={g: m[g] for g in ev})
if __name__ == "__main__":
    clues = load_clues(); lb, la = occurrences(); out = dict(n_clues=len(clues))
    gl = sorted({o["good"] for o in lb if o["good"]}); ga = sorted({o["good"] for o in la if o["good"]})
    tb = collections.defaultdict(set)
    for o in lb:
        if o["good"]: tb[o["good"]].add(o["s"])
    ta = collections.defaultdict(set)
    for s, g in A.GOLD.items():
        if LA_GOOD.get(g): ta[LA_GOOD[g]].add(s)
    for script, occ, goods, truth in (("Linear B", lb, gl, tb), ("Linear A", la, ga, ta)):
        for level in ("site", "findspot"):
            U, Acl = units(occ, clues, level, script)
            if len(U) < 3: out[f"{script} {level}"] = dict(units=len(U), note="fewer than 3 units"); continue
            r = S1(U, Acl, goods)
            try: r["S2"] = S2(occ, U, Acl, goods, truth)
            except Exception as e: r["S2"] = dict(error=str(e))
            out[f"{script} {level}"] = r; print(script, level, {k: v for k, v in r.items() if k != "clue_goods"}, flush=True)
    b1, b2 = out.get("Linear B site", {}), out.get("Linear B findspot", {})
    gate = all((x.get("S1") or -1) > 0 and (x.get("p") if x.get("p") is not None else 1) < .05 for x in (b1, b2)) and (b2.get("S2", {}).get("exact", 0) > b2.get("S2", {}).get("q95", 1))
    out["gate"] = "PASSES" if gate else "FAILS"; print("gate", out["gate"])
    json.dump(out, open(ROOT + "/data/z213_clues_test.json", "w"), indent=1, ensure_ascii=False)
