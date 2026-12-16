"""Z331 (key data/z331_key.json): the whole ledger on Linear B, cut to the number of words of Linear A. Every clue that has
a Linear B counterpart is computed on the cut corpus with 55 known words, the rows go through the ledger's own code
(analysis/co/evidence.py), and the labels are compared with the key. Argument 'count' prints only case counts and
'dry' only whether the script runs (no answers); otherwise writes data/z331_result.json. Reads the repository (ATLAS_ROOT)."""
import os, sys, json, random, re, math, io, contextlib, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; os.environ["NOLEN"] = "1"; sys.path[:0] = [ROOT + "/analysis", ROOT + "/analysis/co"]; J = lambda n: json.load(open(f"{ROOT}/data/{n}.json"))
COUNT = len(sys.argv) > 1 and sys.argv[1] == "count"; DRY = len(sys.argv) > 1 and sys.argv[1] == "dry"; DRAWS = 5 if COUNT or DRY else 200; FITS = 2000
import aegean
from lb_gold import GOLD
import unit_lists as U, known_noise as KN_
def load(p, cut):
    s = open(ROOT + p).read(); g = {"__name__": "x", "ROOT": ROOT, "__file__": ROOT + p}; exec(s[:s.index(cut)], g); return g
g2 = load("/analysis/co/second_evidence.py", 'if __name__ == "__main__":'); LR, two_rounds = g2["LR"], g2["two_rounds"]; direct = load("/analysis/co/people_counts.py", 'if __name__ == "__main__":')["direct"]
votes = load("/analysis/co/z325.py", "def loo(")["votes"]; K4 = ["person", "place", "transaction", "religious"]; NAME = ("person", "place")
T5 = {w: "person" if k in ("person", "title") else "transaction" if k in ("transaction", "function") else k if k in ("place", "religious") else "other" for w, k in GOLD.items()}; cls = lambda k: "name" if k in NAME else k
# ---- the ledger's own code: constants from evidence.py, then the block that combines the rows
src = open(ROOT + "/analysis/co/evidence.py").read(); EV = {"__name__": "x"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src[:src.index("led = {}\n")], "evidence", "exec"), EV)
blk = src[src.index("_ULW = {"):src.index("FINE = {w: x")]; a = "    if not used:   # only class evidence"; assert blk.count(a) == 1
blk = compile(blk.replace(a, "    FULL[w] = (dict(p), {c: v / sum(cp.values()) for c, v in cp.items()})\n" + a), "ledger", "exec")
def ledger(rows, n, **const):
    G = dict(EV); G.update(const); G.update(rows=rows, n=n, vot=collections.Counter(), ENTRY={}, FULL={}); exec(blk, G); return G["led"], G["FULL"]
# ---- the cut corpus
DOC = {d.id: d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")}; clean = lambda t: t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text)
WD = {i: [t.text for t in d.tokens if clean(t)] for i, d in DOC.items()}; IDS = sorted(i for i in WD if WD[i]); NA = sum(clean(t) for d in aegean.load("lineara") for t in d.tokens)
MIX = collections.Counter(k for k, s in __import__("anchors").anchors().values()); H = {k: v["accuracy"] for k, v in J("list_calibration")["Linear B, 42 known neighbours (30 draws)"].items()}
class Cut:
    """aegean.load on the documents of one draw"""
    def __init__(s, ids): s.D = [DOC[i] for i in ids]
    def load(s, c): return s.D
def usage(ids, anc):
    st = collections.defaultdict(lambda: dict(n=0, num=0, log=0, first=0, last=0, ones=0, nums=0, sites=set()))
    for i in ids:
        T = [t for t in DOC[i].tokens if t.kind.value != "separator"]; wi = [j for j, t in enumerate(T) if t.kind.value == "word"]
        for j in wi:
            w = T[j].text
            if w not in GOLD: continue
            s = st[w]; s["n"] += 1; nx = T[j + 1] if j + 1 < len(T) else None
            if nx is not None and nx.kind.value == "numeral": s["num"] += 1; s["nums"] += 1; s["ones"] += nx.text == "1"
            if nx is not None and nx.kind.value == "logogram": s["log"] += 1
            s["first"] += j == wi[0]; s["last"] += j == wi[-1]; s["sites"].add(i[:2])
    f = lambda w: (lambda s: [s["num"] / s["n"], s["log"] / s["n"], s["first"] / s["n"], s["last"] / s["n"], s["ones"] / max(s["nums"], 1), len(s["sites"]) / 2])(st[w])
    A = [w for w in sorted(anc) if st[w]["n"]]; skip = KN_.drawn(anc); took = [w for w in A if w not in skip and st[w]["n"] >= 3]; X = [w for w in sorted(st) if w not in anc and w not in skip and st[w]["n"] >= 3]
    if not X and not took: return {}
    FA = np.array([f(w) for w in A]); mu, sd = FA.mean(0), FA.std(0) + 1e-9; V = votes((FA - mu) / sd, np.array([K4.index(anc[w]) for w in A]), (np.array([f(w) for w in X]) - mu) / sd, FITS, np.random.default_rng(len(A) + len(X)))
    out = {w: (K4[int(v.argmax())], float(v.max())) for w, v in zip(X, V)}
    for w in took:   # a word that has taken a known person's place is scored without itself among the examples (Z352)
        B = [v for v in A if v != w]; FB = np.array([f(v) for v in B]); mu, sd = FB.mean(0), FB.std(0) + 1e-9; v = votes((FB - mu) / sd, np.array([K4.index(anc[x]) for x in B]), ((np.array([f(w)]) - mu) / sd), FITS, np.random.default_rng(len(B)))[0]; out[w] = (K4[int(v.argmax())], float(v.max()))
    return out
import usage_rate as UR   # the smooth rate of the usage clue (Z353)
BIN = lambda t: next(b for b in J_UX if float(b.split("-")[0]) <= t < (float(b.split("-")[1]) if not b.endswith("1.0") else 9)); J_UX = J("z325_result" if os.environ.get("CLEANKNOWN") else "z352_usage")["bins"]
MATCH = []   # known persons of each draw, each with the clues a name match can carry beside it (Z352)
cases = []   # (draw, word, clues) ; clues = list of (factor, kind, key)
sizes = []
for s in range(DRAWS):
    r = random.Random(3310 + s); ids = IDS[:]; r.shuffle(ids); tot = 0; take = []
    for i in ids:
        if tot >= NA: break
        take.append(i); tot += len(WD[i])
    take.sort(); n = collections.Counter(w for i in take for w in WD[i]); pres = sorted(w for w in n if w in GOLD); by = collections.defaultdict(list); anc = {}
    for w in pres: by[T5[w]].append(w)
    for k in K4:
        for w in r.sample(by[k], min(MIX[k], len(by[k]) // 2)): anc[w] = k
    anc = KN_.noisy(anc, {w: T5[w] for w in pres}, 3310 + s, also_person=())   # known words as uncertain as Linear A's (Z352)
    cut = Cut(take); LR_g = LR.__dict__ if hasattr(LR, "__dict__") else LR
    LR_g["aegean"] = cut; U.aegean = cut; direct.__globals__["aegean"] = cut; yes = lambda i: True
    D = LR.lists("damos", yes); r1, _ = two_rounds(D, anc, H); il, _x = U.scan("damos", yes); grp = {w for w, v in direct("damos", yes).items() if max(x for x, _y in v) >= 2}; us = usage(take, anc); lng = collections.defaultdict(int)
    for E in D:
        for w in E: lng[w] = max(lng[w], len(E))
    for w in pres:
        if w in KN_.drawn(anc): continue
        C = []
        if w in us: C.append(("usage", us[w][0], BIN(us[w][1]) if UR.TABLE else float(us[w][1])))
        if w in r1: C.append(("list", r1[w][0], r1[w][1]))
        if w in il: C.append(("unit list", "person", "with list" if w in r1 else "alone"))
        if w in grp: C.append(("people count", "name", ""))
        if w not in r1 and w not in il and lng[w] >= 5: C.append(("entry slot", "name", "6+" if lng[w] >= 6 else "5"))
        cases.append((s, w, n[w], C))
    MATCH.extend([(s, w, n[w], ([("unit list", "person", "alone")] if w in il else []) + ([("people count", "name", "")] if w in grp else [])) for w in sorted(anc) if anc[w] == "person"])
    sizes.append((len(take), tot, len(n), len(pres), len(anc)))
print("documents, tokens, types, key words, known words (median)", np.median(np.array(sizes), 0).tolist()); print("cases", len(cases), "with a clue", sum(bool(c[3]) for c in cases), "words", len({c[1] for c in cases if c[3]}), "clues", dict(collections.Counter(x[0] for c in cases for x in c[3])), "two or more", sum(len(c[3]) > 1 for c in cases))
if COUNT: sys.exit()
# ---- arm 1: the stored rates
XD = J("x2d_entry_outside")["no list vote, no unit list"]["name_class_share"]; ES = J("entry_slot")["rates"]; ULR = EV["_rate"]
STO = {("usage", b): v["incl"] for b, v in J_UX.items()}; STO.update({("list", k): v for k, v in H.items()}); STO.update({("unit list", x): ULR for x in ("with list", "alone")}); STO[("people count", "")] = EV["_PCRATE"]; STO[("entry slot", "6+")] = min(ES["6+"], XD); STO[("entry slot", "5")] = ES["5"]
if not UR.TABLE: STO = UR.Rates({k: v for k, v in STO.items() if k[0] != "usage"})
def mk(w, C, rate, val=lambda f, k: k):
    return [dict(word=w, factor=f, kind=k, value=val(f, key), hit_rate=round(rate[(f, key)], 3), assumed=False, **(dict(coarse_only=True) if k == "name" else {})) for f, k, key in C if (f, key) in rate]
best1 = lambda R: [max(R, key=lambda r: r["hit_rate"])]
# ---- arm 2: the rates measured on the other half of the key words, in the cut corpus, with the ledger's rules
half = {w: i % 2 for i, w in enumerate(random.Random(331).sample(sorted(GOLD), len(GOLD)))}
def US(R):
    """takes the usage cells (one per share) out of R and returns the smooth rate fitted on them"""
    V = collections.defaultdict(list); ks = [k for k in R if k[0] == "usage"]
    for k in ks: [V[w].extend((k[1], o) for o in v) for w, v in R[k].items()]
    for k in ks + [k for k in R if k[0] == "class usage"]: del R[k]
    return UR.fitted(V)
def measure(h):
    R = collections.defaultdict(lambda: collections.defaultdict(list))
    for s, w, nn, C in cases:
        if half[w] == h: continue
        F = {f for f, _k, _y in C}
        for f, k, key in C:
            kk = key + (" | in" if "unit list" in F else " | out") if f == "list" else key
            R[(f, kk)][w].append(float(T5[w] == k if k != "name" else T5[w] in NAME))
            if k in NAME: R[("class " + f, kk)][w].append(float(T5[w] in NAME))
    m = lambda d: (np.mean([x for v in d.values() for x in v]) * len(d) + 1) / (len(d) + 2)   # share over cases, two pseudo-words
    f_ = None if UR.TABLE else US(R)
    return UR.Rates({k: float(m(d)) for k, d in R.items()}, f_) if not UR.TABLE else {k: float(m(d)) for k, d in R.items()}
RT = [measure(0), measure(1)]
def run(arm, single=False):
    out = []
    for s, w, nn, C in cases:
        if not C: continue
        if arm == "stored": R = mk(w, C, STO); const = {}
        else:
            q = RT[half[w]]; un = any(f == "unit list" for f, _k, _y in C); C2 = [(f, k, key + (" | in" if un else " | out")) if f == "list" else (f, k, key) for f, k, key in C]; R = mk(w, C2, q)
            const = dict(SE=dict(coarse_rates=dict(list={k[1]: v for k, v in q.items() if k[0] == "class list"}, unit_list=q.get(("class unit list", "with list"), .5))), SL={}, _XO={}, _XE={"unit list, no list vote | person, title or place": dict(share=q.get(("class unit list", "alone"), .5))}, _XC={"unit only": 1}, _PCRATE=round(q.get(("people count", ""), .5), 3))
        if not R: continue
        if single: R = best1(R)
        L, F = ledger(R, collections.Counter({w: nn}), **const); x = L[w]; p, c = F[w]; t = T5[w]
        out.append(dict(s=s, w=w, lab=x["label"], p=x["label_p"], ok=x["label"] == t or (x["label"] == "name" and t in NAME), fine=-math.log(p[t]), cl=-math.log(c[cls(t)]), k=len(R), f=" + ".join(sorted({f for f, _k, _y in C}))))
    return out
g = np.random.default_rng(331); KW = sorted(GOLD)
def boot(v, w, B=5000):
    W = sorted(set(w)); ix = np.array([W.index(x) for x in w]); S, N = np.bincount(ix, v), np.bincount(ix); return [round(float(np.quantile([(lambda j: S[j].sum() / N[j].sum())(g.integers(0, len(W), len(W))) for _ in range(B)], q)), 3) for q in (.025, .975)]
def rel(P):
    if not P: return dict(cases=0, words=0)
    return dict(cases=len(P), words=len({x["w"] for x in P}), stated=round(float(np.mean([x["p"] for x in P])), 3), right=round(float(np.mean([x["ok"] for x in P])), 3), ci95=boot(np.array([float(x["ok"]) for x in P]), [x["w"] for x in P]), right_mean_over_words=round(float(np.mean([np.mean([x["ok"] for x in P if x["w"] == w]) for w in {x["w"] for x in P}])), 3))
res = {}
for arm in ("stored", "cross-fitted"):
    P = run(arm); O = run(arm, True); hi = [x for x in P if x["p"] >= .8]; o = np.mean([x["ok"] for x in hi]); null = []
    for _ in range(10000): m = dict(zip(KW, g.permutation([T5[w] for w in KW]))); null.append(np.mean([x["lab"] == m[x["w"]] or (x["lab"] == "name" and m[x["w"]] in NAME) for x in hi]))
    r = dict(at_80=rel(hi), shuffled=round(float(np.mean(null)), 3), p=(sum(v >= o for v in null) + 1) / 10001, by_label={k: rel([x for x in hi if x["lab"] == k]) for k in sorted({x["lab"] for x in hi})}, by_number_of_clues={n_: rel([x for x in hi if (x["k"] > 1) == (n_ == "two or more")]) for n_ in ("one", "two or more")}, by_clues={f: rel([x for x in hi if x["f"] == f]) for f in sorted({x["f"] for x in hi})}, between_50_and_80=rel([x for x in P if .5 <= x["p"] < .8]), below_50=rel([x for x in P if x["p"] < .5]),
             share_of_hidden_words_at_80=round(len(hi) / len(cases), 3), wrong_at_80=dict(collections.Counter(f"{x['w']} ({GOLD[x['w']]}) as {x['lab']}" for x in hi if not x["ok"]).most_common(15)))
    assert [(x["s"], x["w"]) for x in P] == [(x["s"], x["w"]) for x in O]; two = [i for i, x in enumerate(P) if x["k"] > 1]
    for lev in ("fine", "cl"):
        d = np.array([P[i][lev] - O[i][lev] for i in two]); r["log loss, " + ("five classes" if lev == "fine" else "pooled classes") + ", words with two or more clues"] = dict(all_clues=round(float(np.mean([P[i][lev] for i in two])), 4), strongest_clue=round(float(np.mean([O[i][lev] for i in two])), 4), difference=round(float(d.mean()), 4), ci95=boot(d, [P[i]["w"] for i in two]), cases=len(two), words=len({P[i]["w"] for i in two}))
    o1 = [x for x in O if x["p"] >= .8]; r["strongest_clue_at_80"] = rel(o1); r["verdict"] = "UNDERPOWERED" if r["at_80"]["words"] < 10 else "HOLDS" if r["at_80"]["right"] >= .8 and r["p"] < .05 else "FAILS"; res[arm] = r
def matched(clue_of_match=True):
    """the known persons themselves: a name match at its measured rate, with the unit list and the people count beside it"""
    P = []
    for s, w, nn, C in MATCH:
        R = mk(w, C, STO) + ([dict(word=w, factor="name match", kind="person", value="", hit_rate=round(KN_.RATE, 3), assumed=False)] if clue_of_match else [])
        if not R: continue
        L, F = ledger(R, collections.Counter({w: nn})); x = L[w]; t = T5[w]; P.append(dict(w=w, p=x["label_p"], ok=x["label"] == t or (x["label"] == "name" and t in NAME), f=" + ".join(sorted(r["factor"] for r in R))))
    return P
_mp = matched(); MATCHED = dict(at_80=rel([x for x in _mp if x["p"] >= .8]), by_clues={f: rel([x for x in _mp if x["f"] == f]) for f in sorted({x["f"] for x in _mp})})
out = dict(test="Z331", known_words="certain" if os.environ.get("CLEANKNOWN") else "known persons right at the measured rate of a name match (Z352)", rate_of_known_persons=round(KN_.RATE, 4), name_matches=MATCHED, draws=DRAWS, median_size=dict(zip(("documents", "tokens", "types", "key_words", "known_words"), np.median(np.array(sizes), 0).tolist())), hidden_cases=len(cases), hidden_words=len({c[1] for c in cases}), cases_with_a_clue=sum(bool(c[3]) for c in cases), arms=res, rates_cross_fitted=[{" | ".join(k): round(v, 3) for k, v in sorted(q.items())} for q in RT])
if DRY: print("dry run complete, nothing written"); sys.exit()
json.dump(out, open(ROOT + "/data/z331_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out["arms"], indent=1, ensure_ascii=False))
