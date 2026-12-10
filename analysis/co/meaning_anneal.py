"""Plan P10 (owner, 9 Dec 20:07 local): simulated annealing over the meanings of words that occur in several contexts.
Step M4, the Linear B gate. Words with a known meaning class (hand key + series key, finer than kinds: person, title,
place, total, owed, delivery, assessed, land, goods, qualifier, religious) that occur 2+ times on 2+ documents are split:
a share HIDE is hidden, the rest stay visible. From the visible words' occurrences the model learns
  unary:    P(slot | class), P(commodity sign after | class), P(size of its number | class)
  pairwise: P(class of the other word | class of this word) for word pairs on one document (EDGES=document, as the list
            votes that pass G5) or for adjacent words (EDGES=adjacent)
A hidden word's unary score sums its occurrences. Three ways to assign the hidden words:
  (a) unary only;  (b) unary + pairwise with visible neighbours only (local);  (c) simulated annealing of all hidden words
  together (unary + pairwise with visible and hidden neighbours; Metropolis, geometric cooling, RESTARTS restarts).
Reported over NSPLIT random splits: accuracy of (a), (b), (c), the commonest class, and the gain of (c) over (b).
Writes data/meaning_anneal_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, math, random, collections, sys
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD, RARE_OTHER
NSPLIT = int(_os.environ.get("NSPLIT", 20)); HIDE = float(_os.environ.get("HIDE", .3)); RESTARTS = int(_os.environ.get("RESTARTS", 5))
ITERS = int(_os.environ.get("ITERS", 20000)); LAM = float(_os.environ.get("LAM", 1.0)); EDGES = _os.environ.get("EDGES", "document")
TERM = {"to-so": "total", "to-sa": "total", "to-so-de": "total", "to-sa-de": "total", "o-pe-ro": "owed", "o-u-di-do-si": "owed", "a-ta-ra-si-jo": "owed",
        "a-pu-do-si": "delivery", "de-do-me-na": "delivery", "do-so-mo": "delivery", "ta-ra-si-ja": "assessed", "qe-te-o": "assessed", "o-pa": "assessed",
        "o-na-to": "land", "o-na-ta": "land", "e-to-ni-jo": "land", "o-no": "land", "o-na": "land"}
def cls(w, k):
    if w in TERM: return TERM[w]
    return {"person": "person", "title": "title", "place": "place", "goods": "goods", "function": "goods", "qualifier": "qualifier", "religious": "religious"}.get(k)
KEY = {**SERIES_GOLD, **RARE_OTHER, **GOLD}
LAB = {w: cls(w, k) for w, k in KEY.items() if cls(w, k)}
COARSE = {"person": "party", "title": "party", "place": "party", "total": "term", "owed": "term", "delivery": "term", "assessed": "term", "land": "term",
          "goods": "goods", "qualifier": "goods", "religious": "religious"}
if _os.environ.get("CLASSES") == "coarse": LAB = {w: COARSE[c] for w, c in LAB.items()}   # M6 (d): coarse classes first
DOCLOGO = bool(_os.environ.get("DOCLOGO")); STEMTIE = int(_os.environ.get("STEMTIE", 0)); SCORE = _os.environ.get("SCORE_EXCLUDE", "")   # classes left out of the score (e.g. party)   # weight (edge copies) of variant ties   # M6 (c): commonest commodity sign of the whole document as the logogram feature
ok = lambda w: "-" in w and not re.search(r"[\[\]?⟦⟧•̣]", w)
def fam(t): return re.split(r"[+:;]", t.upper())[0]
def nb(v): return "none" if v is None else "1" if v <= 1 else "2-9" if v < 10 else "10-99" if v < 100 else "100+"
def contexts(docs):
    """per word: list of (slot, logogram after, number bucket); adjacency pairs (w1, w2) of consecutive words"""
    C = collections.defaultdict(list); A = []
    for d in docs:
        T = [t for t in d.tokens if t.kind.value not in ("separator", "unknown")]
        W = [i for i, t in enumerate(T) if t.kind.value == "word" and ok(t.text)]
        dl = collections.Counter(fam(x.text) for x in T if x.kind.value == "logogram")
        dlg = dl.most_common(1)[0][0] if dl else "none"
        for n, i in enumerate(W):
            t = T[i]; nx = T[i + 1] if i + 1 < len(T) else None; lg = fam(nx.text) if nx is not None and nx.kind.value == "logogram" else "none"
            if DOCLOGO: lg = dlg
            j = i + 1 + (lg != "none"); v = None
            while j < len(T) and T[j].kind.value == "numeral":
                if T[j].text.isdigit(): v = (v or 0) + int(T[j].text)
                j += 1
            prev_total = n > 0 and T[W[n - 1]].text in ("to-so", "to-sa", "KU-RO")
            after = sum(1 for k in W[n + 1:] if k + 1 < len(T) and T[k + 1].kind.value in ("numeral", "logogram"))
            slot = "heading" if n == 0 and v is None and after >= 2 else "after total" if prev_total else "entry" if v is not None else "before logogram" if lg != "none" else "last" if n == len(W) - 1 else "other"
            C[t.text].append((slot, lg, nb(v)))
        # pairs: EDGES=adjacent (next word within 3 tokens) or EDGES=document (all word pairs on the document, capped)
        if EDGES == "adjacent":
            for n, i in enumerate(W[:-1]):
                if W[n + 1] - i <= 3: A.append((T[i].text, T[W[n + 1]].text))
        else:
            ws = [T[i].text for i in W][:20]
            A += [(a, b) for x, a in enumerate(ws) for b in ws[x + 1:] if a != b]
    return C, A
def learn(C, A, labels, classes, logos):
    sl = collections.defaultdict(lambda: collections.Counter()); lgc = collections.defaultdict(lambda: collections.Counter()); nbc = collections.defaultdict(lambda: collections.Counter())
    pr = collections.Counter(); pw = collections.defaultdict(lambda: collections.Counter())
    for w, c in labels.items():
        pr[c] += 1
        for s, l, b in C.get(w, []): sl[c][s] += 1; lgc[c][l if l in logos else "other"] += 1; nbc[c][b] += 1
    for a, b in A:
        if a in labels and b in labels: pw[labels[a]][labels[b]] += 1
    S = ["heading", "after total", "entry", "before logogram", "last", "other"]; L = sorted(logos) + ["other", "none"]; B = ["none", "1", "2-9", "10-99", "100+"]
    def lp(cnt, key, keys): return math.log((cnt[key] + 1) / (sum(cnt.values()) + len(keys)))
    U = lambda w, c: math.log((pr[c] + 1) / (sum(pr.values()) + len(classes))) + sum(lp(sl[c], s, S) + lp(lgc[c], l if l in logos else "other", L) + lp(nbc[c], b, B) for s, l, b in C.get(w, []))
    P = lambda a, b: math.log((pw[a][b] + .5) / (sum(pw[a].values()) + .5 * len(classes)))
    return U, P, pr
def anneal(hidden, classes, U, P, edges, fixed, rng):
    """edges: list of (u, v) adjacency (u before v); fixed: visible labels; hidden assigned jointly"""
    H = sorted(hidden); idx = {w: i for i, w in enumerate(H)}
    un = {w: {c: U(w, c) for c in classes} for w in H}
    inc = collections.defaultdict(list)
    for u, v in edges:
        if u in idx or v in idx: inc[u].append((u, v)); inc[v].append((u, v))
    def lab(x, A): return A.get(x, fixed.get(x))
    def local(w, A):
        e = un[w][A[w]]
        for u, v in inc[w]:
            a, b = lab(u, A), lab(v, A)
            if a and b: e += LAM * P(a, b)
        return e
    best, bestE = None, -1e18
    for r in range(RESTARTS):
        A = {w: max(classes, key=lambda c: un[w][c]) if r == 0 else rng.choice(classes) for w in H}
        T = 2.0
        for it in range(ITERS):
            w = rng.choice(H); old = A[w]; e0 = local(w, A); A[w] = rng.choice(classes); e1 = local(w, A)
            if e1 < e0 and rng.random() > math.exp((e1 - e0) / T): A[w] = old
            T = max(.02, T * .9995)
        E = sum(un[w][A[w]] for w in H) + LAM * sum(P(lab(u, A), lab(v, A)) for u, v in edges if (u in idx or v in idx) and lab(u, A) and lab(v, A))
        if E > bestE: best, bestE = dict(A), E
    return best
def gate():
    C, A = contexts([d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")])
    docs = collections.Counter()
    for d in aegean.load("damos"):
        if d.id[:2] in ("KN", "PY"):
            for w in {t.text for t in d.tokens if t.kind.value == "word"}: docs[w] += 1
    elig = sorted(w for w in LAB if len(C.get(w, [])) >= 2 and docs[w] >= 2)
    classes = sorted({LAB[w] for w in elig}); logos = {l for w in elig for _, l, _ in C[w] if l != "none"}
    logos = {l for l, n in collections.Counter(l for w in elig for _, l, _ in C[w] if l != "none").items() if n >= 5}
    rng = random.Random(int(_os.environ.get("SEED", 71))); R = collections.defaultdict(list)
    LOG = _os.environ.get("SPLITLOG")   # chunked runs: one JSON line per split appended here; POOL=1 summarises the log
    if _os.environ.get("POOL") and LOG:
        for line in open(LOG):
            for k, v in json.loads(line).items(): R[k].append(v)
        NS = 0
    else: NS = NSPLIT
    for s in range(NS):
        hid = set(rng.sample(elig, int(len(elig) * HIDE))); vis = {w: LAB[w] for w in elig if w not in hid}
        U, P, pr = learn(C, A, vis, classes, logos)
        a = {w: max(classes, key=lambda c: U(w, c)) for w in hid}
        nbr = collections.defaultdict(list)
        for u, v in A:
            if u in hid and v in vis: nbr[u].append(("r", vis[v]))
            if v in hid and u in vis: nbr[v].append(("l", vis[u]))
        b = {w: max(classes, key=lambda c: U(w, c) + LAM * sum(P(c, x) if d == "r" else P(x, c) for d, x in nbr[w])) for w in hid}
        E = [(u, v) for u, v in A if (u in hid or u in vis) and (v in hid or v in vis)]
        if STEMTIE:   # M6 (b): variant ties - words of 3+ signs differing only in the last sign get extra pair edges
            by = collections.defaultdict(list)
            for w in elig:
                sg = w.split("-")
                if len(sg) >= 3: by[tuple(sg[:-1])].append(w)
            V = [(a, b) for g in by.values() for i, a in enumerate(g) for b in g[i + 1:]]
            E += [e for e in V for _ in range(STEMTIE)]
        cc = anneal(hid, classes, U, P, E, vis, rng)
        maj = pr.most_common(1)[0][0]
        SC = [w for w in hid if not SCORE or LAB[w] not in SCORE.split(",")]   # S1: score only the non-party words (Linear A's targets)
        for name, X in (("unary", a), ("local", b), ("annealed", cc)): R[name].append(np.mean([X[w] == LAB[w] for w in SC]))
        R["majority"].append(np.mean([LAB[w] == maj for w in SC]))
        R["majority_among_scored"].append(max(collections.Counter(LAB[w] for w in SC).values()) / max(1, len(SC)))
        print(s, {k: round(v[-1], 3) for k, v in R.items()}, flush=True)
        if LOG: open(LOG, "a").write(json.dumps({k: float(v[-1]) for k, v in R.items()}) + "\n")
    out = dict(eligible=len(elig), classes=classes, hide=HIDE, splits=len(R['unary']), **{k: dict(mean=round(float(np.mean(v)), 3), sd=round(float(np.std(v)), 3)) for k, v in R.items()},
               annealed_minus_local=dict(mean=round(float(np.mean(np.array(R["annealed"]) - np.array(R["local"]))), 3), share_positive=round(float(np.mean(np.array(R["annealed"]) > np.array(R["local"]))), 3)))
    print(json.dumps(out)); json.dump(dict(out, edges=EDGES, lam=LAM, classes_mode=_os.environ.get("CLASSES", "fine"), doc_logogram=DOCLOGO), open(ROOT + _os.environ.get("OUTF", "/data/meaning_anneal_lb.json"), "w"), indent=1)
if __name__ == "__main__": gate()
