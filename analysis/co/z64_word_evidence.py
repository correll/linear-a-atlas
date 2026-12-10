"""Z64 (pre-registered 16:0xZ): per-word tablet evidence by targeted permutation.
One fill with the strict knowns given (SCRIBE=1) gives a role R for every recurring word. For each of the 58 board
words w (Z58: uses on 2+ tablets): stat = margin of w's best role over the runner-up at its positions, given everyone else's role (deviation
from the pre-registration: the role is re-selected in the null too, else the real data are favoured by construction).
Null: w's tokens exchanged with an equal number of random tokens of other recurring non-known words (layouts kept),
best-role margin recomputed at the new positions (NSWAP, default 200). p = (1 + #null >= real)/(1 + NSWAP); BH over 58.
Writes data/z64_word_evidence.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
_os.environ.setdefault("SCRIBE", "1")
import sys, json, random, collections
src = open(ROOT + "/analysis/co/z27_joint.py").read().split("rng = random.Random")[0]
g = {"__name__": "z64", "_os": _os}; exec(compile(src, "z27", "exec"), g)
D, U0, rec, ROLES, TRUTH = g["D"], None, g["rec"], g["ROLES"], g["TRUTH"]
uses_of, unary, tab_pen, search, scribe_groups, scribe_pen = g["uses_of"], g["unary"], g["tab_pen"], g["search"], g["scribe_groups"], g["scribe_pen"]
TAB, TD = g["TAB"], g["TD"]
rng = random.Random(64)
if _os.environ.get("MERGE"):   # Z65 (pre-registered 15:4xZ): Z41 stem + 1 variants read as their stem (one unit per family)
    _V = {v: x[0][2] for v, x in json.load(open(ROOT + "/data/z40_hapax_splits.json"))["Z41"]["words"].items() if len(x) == 1}
    _n = 0
    for t in D:
        for p in t["phrases"]:
            nw = [_V.get(x, x) for x in p["words"]]; _n += sum(a != b for a, b in zip(nw, p["words"])); p["words"] = nw
            p["entry"] = p["words"][-1] if p["numbered"] else None; p["heads"] = p["words"][:-1] if p["numbered"] else p["words"]
    TAB.clear()
    for t in D:
        for p in t["phrases"]:
            for w in p["words"]: TAB.setdefault(w, set()).add(t["id"])
    print("merged tokens", _n, flush=True)
PLANT = _os.environ.get("PLANT")   # Z66 power check: a known word relabelled as a fresh unknown
if PLANT:
    NEW = PLANT + "*"; TRUTH.pop(PLANT, None); rec.add(NEW)
    for t in D:
        for p in t["phrases"]:
            p["words"] = [NEW if x == PLANT else x for x in p["words"]]
            p["entry"] = p["words"][-1] if p["numbered"] else None; p["heads"] = p["words"][:-1] if p["numbered"] else p["words"]
    if PLANT in TAB: TAB[NEW] = TAB.pop(PLANT)
U = uses_of(D); R = search(D, U, dict(TRUTH), rng, starts=int(_os.environ.get("STARTS", 5)), iters=int(_os.environ.get("ITERS", 2000)))[1]
B = json.load(open(ROOT + "/data/z63_board_fill.json"))["board"]
if PLANT: B = [PLANT + "*"]
POS = collections.defaultdict(list)
for ti, t in enumerate(D):
    for pi, p in enumerate(t["phrases"]):
        for wi, w in enumerate(p["words"]): POS[w].append((ti, pi, wi))
def fix(ti, pi):
    p = D[ti]["phrases"][pi]; p["entry"] = p["words"][-1] if p["numbered"] else None; p["heads"] = p["words"][:-1] if p["numbered"] else p["words"]
def margin(w):
    Uw = uses_of(D); S = unary(Uw)
    if w not in S: return None
    tabs = {D[ti]["id"] for ti, pi, wi in POS_now(w)}; ts = [next(t for t in D if t["id"] == i) for i in tabs]
    TABw = {u: {D[ti]["id"] for ti, _, _ in POS_now(u)} for u in set(Uw)}; MATES = scribe_groups(TABw, list(Uw))
    sc = {}; cur = R[w]
    for r in ROLES:
        R[w] = r; sc[r] = S[w][r] + sum(tab_pen(t, R) for t in ts) + 2 * scribe_pen(w, R, MATES)
    R[w] = cur; v = sorted(sc.values(), reverse=True)
    if _os.environ.get("STAT") == "role": return max(sc, key=sc.get)   # Z67: which role wins at these positions
    return v[0] - v[1]   # best role re-selected at the positions (fair to the null)
def POS_now(w): return [(ti, pi, wi) for ti, t in enumerate(D) for pi, p in enumerate(t["phrases"]) for wi, x in enumerate(p["words"]) if x == w]
pool = [(ti, pi, wi) for ti, t in enumerate(D) for pi, p in enumerate(t["phrases"]) for wi, x in enumerate(p["words"]) if x in rec and x not in TRUTH]
NS = int(_os.environ.get("NSWAP", 200)); out = {}
only = _os.environ.get("ONLY"); todo = [w for w in B if w in R] if not only else only.split(",")
for w in todo:
    real = margin(w); mine = POS[w]; null = []
    cand = [q for q in pool if D[q[0]]["phrases"][q[1]]["words"][q[2]] != w]
    for _ in range(NS):
        other = rng.sample(cand, len(mine)); saved = []
        for a, b in zip(mine, other):
            wa = D[a[0]]["phrases"][a[1]]["words"][a[2]]; wb = D[b[0]]["phrases"][b[1]]["words"][b[2]]
            D[a[0]]["phrases"][a[1]]["words"][a[2]] = wb; D[b[0]]["phrases"][b[1]]["words"][b[2]] = wa; saved.append((a, b, wa, wb))
            fix(a[0], a[1]); fix(b[0], b[1])
        m = margin(w); null.append(m if m is not None else (None if _os.environ.get("STAT") == "role" else -1e9))
        for a, b, wa, wb in reversed(saved):
            D[a[0]]["phrases"][a[1]]["words"][a[2]] = wa; D[b[0]]["phrases"][b[1]]["words"][b[2]] = wb; fix(a[0], a[1]); fix(b[0], b[1])
    if _os.environ.get("STAT") == "role":   # p = chance that random positions pick the same role as the real ones
        p = (1 + sum(x == real for x in null)) / (1 + NS); out[w] = dict(role=real, null_roles=dict(collections.Counter(null)), p=round(p, 4))
    else:
        p = (1 + sum(x >= real for x in null)) / (1 + NS)
        out[w] = dict(role=R[w], real_margin=real, null_mean=sum(null) / NS, p=round(p, 4))
    print(w, out[w], flush=True)
tag = _os.environ.get("TAG", "")
json.dump(dict(roles={w: R[w] for w in B if w in R}, words=out), open(ROOT + f"/data/_scratch/z64_part{tag}.json", "w"), indent=1, ensure_ascii=False)
