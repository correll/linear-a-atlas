"""Answerability map (P7 frame): for each question, the known-answer pipeline is run on Linear B cut to f x Linear A's
size (word tokens; whole documents sampled at random from Knossos + Pylos), 20 draws per size; power = share of draws
in which the known answer is recovered. Questions so far:
  grammar   is Greek recognised as suffixing? (more BH-significant suffix signs than prefix signs, >= 2 suffixes;
            affix-pair counts vs position-shuffled pseudo-vocabularies, 200 per draw)
  classes   do word kinds come out of usage? (integrated model, balanced accuracy over 5 kinds, 5-fold on the key
            words present in the sample, beats the best of 20 label shuffles)
  territory are the two Pylian provinces recovered from the tablets that name the 16 towns? (Pylos tablets only, a
            share f x (Linear A tokens / Pylos tokens) of them; spectral split of shared-tablet graph, >= 14 of 16 right)
Writes data/answerability.json."""
import os, sys, json, math, random, collections, itertools
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
src = open(ROOT + "/analysis/net/channel_ablation.py").read().split("COMBOS =")[0]; ns = {"__name__": "ca"}; exec(compile(src, "ca", "exec"), ns)
SIZES = [float(x) for x in os.environ.get("SIZES", "0.5,1,2,4").split(",")]; R = int(os.environ.get("DRAWS", 20)); Q = os.environ.get("Q", "grammar,classes,territory").split(",")
rng = random.Random(17)
LA_TOK = sum(1 for d in aegean.load("lineara") for t in d.tokens if t.kind.value == "word")
LB = [d for d in aegean.load("damos") if d.id[:2] in tuple(os.environ.get("LBARCH", "KN,PY").split(","))]
tok = {d.id: sum(1 for t in d.tokens if t.kind.value == "word") for d in LB}
def sample(docs, target):
    D = docs[:]; rng.shuffle(D); out = []; n = 0
    for d in D:
        if n >= target: break
        if tok.get(d.id, 0): out.append(d); n += tok[d.id]
    return out
# ---- grammar
def vocab(docs):
    V = set()
    for d in docs:
        for t in d.tokens:
            if t.kind.value != "word" or any(c in t.text for c in "[]?⸤⸥⌞⌟̣"): continue
            s = tuple(x.upper() for x in t.text.split("-"))
            if len(s) >= 2 and all(x.isalpha() for x in s): V.add(s)
    return V
def counts(V):
    pre, suf = collections.Counter(), collections.Counter()
    for w in V:
        if len(w) >= 3:
            if w[1:] in V: pre[w[0]] += 1
            if w[:-1] in V: suf[w[-1]] += 1
    return pre, suf
def pseudo(V, r):
    bylen = collections.defaultdict(list)
    for w in sorted(V): bylen[len(w)].append(list(w))
    out = set()
    for L, ws in bylen.items():
        cols = [[w[i] for w in ws] for i in range(L)]
        for c in cols: r.shuffle(c)
        out |= {tuple(c[j] for c in cols) for j in range(len(ws))}
    return out
def nsig(obs, sims, n):
    ps = sorted(((sum(s >= v for s in sims[k]) + (n - len(sims[k])) * (0 >= v) + 1) / (n + 1)) for k, v in obs.items() if v >= 2)
    m = len(ps); return sum(1 for i, p in enumerate(ps) if p <= .05 * (i + 1) / max(m, 1)) if m else 0
def q_grammar(docs, n=200):
    V = vocab(docs); op, os_ = counts(V); sp, ss = collections.defaultdict(list), collections.defaultdict(list); r = random.Random(rng.random())
    for _ in range(n):
        p, s = counts(pseudo(V, r))
        for k, v in p.items(): sp[k].append(v)
        for k, v in s.items(): ss[k].append(v)
    a, b = nsig(op, sp, n), nsig(os_, ss, n)
    return b > a and b >= 2, dict(prefix_sig=a, suffix_sig=b, vocab=len(V))
# ---- classes
MAP_LB = ns["MAP_LB"]; KINDS = ns["KINDS"]; CH = ns["CH"]; FE = [f for c in "SNGC" for f in CH[c]]
def q_classes(docs):
    F, NB = ns["extract"](docs, lambda d: d.id[:2], lambda s: ns["LBXY"].get(s), lambda d: " Z" in d.id, lambda d: "palace")
    gold = {w: MAP_LB[k] for w, k in {**SERIES_GOLD, **GOLD}.items() if k in MAP_LB and w in F}
    if len(gold) < 25: return False, dict(gold=len(gold))
    def bal(lab):
        W = sorted(lab); rr = random.Random(5); rr.shuffle(W); folds = [W[i::5] for i in range(5)]; rows = []
        for k in range(5):
            te = set(folds[k]); tr = {w: lab[w] for w in lab if w not in te}; ns["add_listnb"](F, NB, tr)
            vals = {f: sorted({F[w][f] for w in F}) for f in FE}; T, n = ns["tables"](F, tr, FE); P = ns["probs"](T, n, None, None, 0, vals, FE)
            pr = {kk: (n[kk] + 1) / (sum(n.values()) + 5) for kk in KINDS}
            for w in te:
                p = ns["post"](F[w], P, pr, FE); rows.append((lab[w], max(p, key=p.get)))
        rec = [sum(a == b for a, b in rows if a == k) / sum(a == k for a, _ in rows) for k in KINDS if any(a == k for a, _ in rows)]
        return sum(rec) / len(rec)
    o = bal(gold); ks = list(gold.values()); sh = []
    for i in range(20):
        random.Random(i).shuffle(ks); sh.append(bal(dict(zip(gold, ks))))
    return o > max(sh), dict(bal=round(o, 3), shuffled_max=round(max(sh), 3), gold=len(gold))
# ---- territory
tsrc = open(ROOT + "/analysis/net/territory_py.py").read().split("tabs = collections")[0]; tns = {"__name__": "t"}; exec(compile(tsrc, "t", "exec"), tns)
PYD = [d for d in LB if d.id.startswith("PY")]; PY_TOK = sum(tok[d.id] for d in PYD)
def q_territory(docs):
    tabs = collections.defaultdict(set)
    for d in docs:
        for w in (t.text for t in d.tokens if t.kind.value == "word"):
            x = tns["town"](w)
            if x: tabs[x].add(d.id)
    towns = sorted(t for t in tns["TRUE"] if tabs[t]); n = len(towns)
    if n < 10: return False, dict(towns=n)
    M = np.zeros((n, n))
    for i, j in itertools.combinations(range(n), 2): M[i, j] = M[j, i] = len(tabs[towns[i]] & tabs[towns[j]])
    W = M.copy(); d_ = W.sum(1); d_[d_ == 0] = 1e-9; L = np.eye(n) - W / np.sqrt(np.outer(d_, d_)); f = np.linalg.eigh(L)[1][:, 1]
    lab = (f > np.median(f)).astype(int); y = np.array([tns["TRUE"][t] for t in towns]); a = max((lab == y).mean(), 1 - (lab == y).mean())
    right = round(a * 16); return right >= 14, dict(towns=n, right_share=round(float(a), 3))
# ---- polity: do deposits of the same state share more vocabulary (relative to shuffles) than deposits of different
# states? Knossos and Pylos findspot groups as 'sites'; per pair z of shared word types against 200 shuffles of
# document labels within series; success if same-state pairs outrank cross-state pairs (AUC) beyond 200 shuffles of
# the state labels among deposits (p < 0.05).
def dep(d):
    fs = (d.meta.findspot or "").split(",")[-1].strip(); fs = fs.split(" — ")[0].split(":")[0].strip()
    return (d.id[:2] + " " + fs) if fs else None
def q_polity(docs, nperm=200):
    D = [(dep(d), d.id.split()[1][:1] if len(d.id.split()) > 1 else "?", {t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text}) for d in docs]
    D = [x for x in D if x[0] and x[2]]; cnt = collections.Counter(x[0] for x in D); S = sorted(s for s, n in cnt.items() if n >= 5)
    D = [x for x in D if x[0] in S]
    if len({s[:2] for s in S}) < 2 or len(S) < 4: return False, dict(sites=len(S))
    V = sorted({w for x in D for w in x[2]}); ix = {w: i for i, w in enumerate(V)}; X = np.zeros((len(D), len(V)), np.float32)
    for i, x in enumerate(D):
        for w in x[2]: X[i, ix[w]] = 1
    si = {s: i for i, s in enumerate(S)}; lab0 = np.array([si[x[0]] for x in D]); iu = np.triu_indices(len(S), 1)
    def shared(lab):
        M = np.zeros((len(S), len(D)), np.float32); M[lab, np.arange(len(D))] = 1; P = (M @ X > 0).astype(np.float32); return (P @ P.T)[iu]
    o = shared(lab0); grp = collections.defaultdict(list)
    for i, x in enumerate(D): grp[x[1]].append(i)
    grp = [np.array(v) for v in grp.values()]; r = np.random.default_rng(rng.randrange(10 ** 9)); A = []
    for _ in range(nperm):
        lab = lab0.copy()
        for g in grp: lab[g] = lab0[r.permutation(g)]
        A.append(shared(lab))
    A = np.array(A); z = (o - A.mean(0)) / (A.std(0) + 1e-9)
    state = np.array([s[:2] for s in S]); same = (state[iu[0]] == state[iu[1]])
    def auc(sm):
        a, b = z[sm], z[~sm]
        return np.mean([(x > y) + .5 * (x == y) for x in a for y in b]) if len(a) and len(b) else .5
    ao = auc(same); null = []
    for _ in range(200):
        st = r.permutation(state); null.append(auc(st[iu[0]] == st[iu[1]]))
    p = (1 + sum(x >= ao for x in null)) / 201
    return p < .05, dict(sites=len(S), auc=round(float(ao), 3), p=round(p, 3))
def q_polity_int(docs, nperm=200):
    """as q_polity, but each pair's score is the mean z over three channels: shared word types, rarity-weighted shared
    signs, cosine of commodity profiles (the integration used on Linear A, site_channels.py)"""
    D = []
    for d in docs:
        sp = dep(d)
        if not sp: continue
        ws = {t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text}
        sg = {x for w in ws for x in w.split("-")} | {t.text for t in d.tokens if t.kind.value == "logogram"}
        gd = collections.Counter(t.text.split("+")[0] for t in d.tokens if t.kind.value == "logogram")
        if ws: D.append((sp, d.id.split()[1][:1] if len(d.id.split()) > 1 else "?", ws, sg, gd))
    cnt = collections.Counter(x[0] for x in D); S = sorted(s for s, n in cnt.items() if n >= 5); D = [x for x in D if x[0] in S]
    if len({s[:2] for s in S}) < 2 or len(S) < 4: return False, dict(sites=len(S))
    def M_(idx, key, binary=True):
        V = sorted({w for x in D for w in x[idx]}); ix = {w: i for i, w in enumerate(V)}; X = np.zeros((len(D), len(V)), np.float32)
        for i, x in enumerate(D):
            for w in x[idx]: X[i, ix[w]] = 1 if binary else x[idx][w]
        return X
    XW, XS, XG = M_(2, 0), M_(3, 0), M_(4, 0, False)
    si = {s: i for i, s in enumerate(S)}; lab0 = np.array([si[x[0]] for x in D]); iu = np.triu_indices(len(S), 1)
    def stats(lab):
        M = np.zeros((len(S), len(D)), np.float32); M[lab, np.arange(len(D))] = 1
        PW = (M @ XW > 0).astype(np.float32); PS = (M @ XS > 0).astype(np.float32); G = M @ XG
        ns_ = PS.sum(0); ns_[ns_ == 0] = 1; nr = np.linalg.norm(G, axis=1); nr[nr == 0] = 1e-9
        return np.stack([(PW @ PW.T)[iu], ((PS / ns_) @ PS.T)[iu], ((G @ G.T) / np.outer(nr, nr))[iu]])
    o = stats(lab0); grp = collections.defaultdict(list)
    for i, x in enumerate(D): grp[x[1]].append(i)
    grp = [np.array(v) for v in grp.values()]; r = np.random.default_rng(rng.randrange(10 ** 9)); A = []
    for _ in range(nperm):
        lab = lab0.copy()
        for g in grp: lab[g] = lab0[r.permutation(g)]
        A.append(stats(lab))
    A = np.array(A); Zc = (o - A.mean(0)) / (A.std(0) + 1e-9); z = np.nanmean(Zc, 0)
    state = np.array([s[:2] for s in S])
    def auc(sm):
        a, b = z[sm], z[~sm]
        return np.mean([(x > y) + .5 * (x == y) for x in a for y in b]) if len(a) and len(b) else .5
    ao = auc(state[iu[0]] == state[iu[1]]); null = []
    for _ in range(200):
        st = r.permutation(state); null.append(auc(st[iu[0]] == st[iu[1]]))
    p = (1 + sum(x >= ao for x in null)) / 201
    return p < .05, dict(sites=len(S), auc=round(float(ao), 3), p=round(float(p), 3))
# ---- departments: do scribes keep to their own goods? (hand-commodity kappa above 100 hand shuffles, p < 0.05)
_sp = open(ROOT + "/analysis/net/specialisation.py").read().split("def tab_kind")[0]; _sns = {"__name__": "sp"}; exec(compile(_sp, "sp", "exec"), _sns)
def q_depart(docs):
    T = collections.defaultdict(lambda: [None, set()])
    for d in docs:
        h = (d.meta.scribe or "").replace("?", "").strip()
        if not h: continue
        k = re.sub(r"[a-e]$", "", d.id.split("+")[0].strip()); T[k][0] = h; T[k][1] |= {_sns["coarse"](x.text) for x in d.tokens if x.kind.value == "logogram"} - {None}
    G = [(h, g) for h, g in T.values() if g]
    if len({h for h, _ in G}) < 3: return False, dict(tablets=len(G))
    r = random.Random(rng.random())
    def kap(G, reps=5):
        ks = []
        for _ in range(reps):
            pick = [r.choice(sorted(g)) for _, g in G]; same, diff = [], []
            for i, j in itertools.combinations(range(len(G)), 2): (same if G[i][0] == G[j][0] else diff).append(pick[i] == pick[j])
            pd = np.mean(diff); ks.append((np.mean(same) - pd) / (1 - pd) if pd < 1 else 0)
        return np.mean(ks)
    o = kap(G); hs = [h for h, _ in G]; null = []
    for _ in range(100):
        r.shuffle(hs); null.append(kap(list(zip(hs, [g for _, g in G])), 1))
    p = (1 + sum(x >= o for x in null)) / 101
    return p < .05, dict(tablets=len(G), kappa=round(float(o), 3), p=round(p, 3))
import re
out = dict(linear_a_word_tokens=LA_TOK, draws=R, sizes=SIZES, questions={})
for q in Q:
    out["questions"][q] = {}
    for f in SIZES:
        rng.seed(f"{q}:{f}:{os.environ.get('LBARCH', 'KN,PY')}" + (f":{os.environ['STREAM']}" if os.environ.get('STREAM') else ''))   # own stream per question, size and archive (STREAM=x adds an independent chunk for slow points): results do not depend on what else runs
        res = []
        for r in range(R):
            if q == "territory": docs = sample(PYD, f * LA_TOK)
            else: docs = sample(LB, f * LA_TOK)
            ok, info = {"grammar": q_grammar, "classes": q_classes, "territory": q_territory, "polity": q_polity, "polity_integrated": q_polity_int, "departments": q_depart}[q](docs); res.append((ok, info))
        out["questions"][q][str(f)] = dict(power=round(sum(o for o, _ in res) / R, 2), example=res[0][1])
        print(q, f, out["questions"][q][str(f)], flush=True)
    OUTF = os.environ.get("OUTF") or ROOT + "/data/answerability.json"; old = json.load(open(OUTF)) if os.path.exists(OUTF) else {}
    for qq, v in out["questions"].items():
        old.setdefault("questions", {}).setdefault(qq, {}).update({k: dict(x, draws=R) for k, x in v.items()})
    old["linear_a_word_tokens"] = LA_TOK
    old["sizes"] = sorted(set(old.get("sizes", [])) | set(SIZES))  # union, so a one-size re-run does not relabel the file
    old.setdefault("draws", R)
    json.dump(old, open(OUTF, "w"), indent=1)
