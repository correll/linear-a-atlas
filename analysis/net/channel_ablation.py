"""P7 core method check: does combining evidence channels beat every single channel on known answers?
Channels (each a set of categorical features of a word, likelihoods P(value | kind) learned on labelled words):
  S  text statistics   quantity after the word, position on the document, length in signs
  N  network           number of documents; kinds of the labelled words listed with it (list neighbours)
  G  geography         one site or several; reach (largest distance between its findspots: 0, <50, 50+ km)
  C  context           object type (accounts only / other objects); type of findspot (palace, villa, town, sanctuary)
Known answer 1: Linear B (Knossos + Pylos + Thebes + Mycenae + Tiryns + Khania), 5-fold over the key (hand key +
series key), all channels learned from the training folds only. Known answer 2: Linear A's literature-free anchors
(data/litfree.json), leave-one-out, Linear B tables as a prior (shrinkage m = 10, as in the store).
Writes data/channel_ablation.json: accuracy for each single channel, each leave-one-channel-out, and all."""
import os, sys, re, json, math, random, itertools, collections
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from tokens import sign_class
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
from support import support as SUPPORT
KINDS = ["person", "place", "transaction", "religious", "other"]
MAP_LB = {"person": "person", "title": "person", "function": "person", "place": "place", "transaction": "transaction", "religious": "religious", "qualifier": "other", "goods": "other"}
CH = {"S": ["quantity", "position", "length"], "N": ["spread", "listnb"], "G": ["sites", "reach"], "C": ["support", "context"]}
LBXY = {"KN": (35.298, 25.163), "KH": (35.517, 24.02), "PY": (37.028, 21.695), "TH": (38.32, 23.319), "MY": (37.731, 22.756), "TI": (37.6, 22.8)}
SITES = {s["site"]: s for s in json.load(open(ROOT + "/data/sites.json"))}
def km(a, b):
    p = math.pi / 180; x = math.sin((b[0] - a[0]) * p / 2) ** 2 + math.cos(a[0] * p) * math.cos(b[0] * p) * math.sin((b[1] - a[1]) * p / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(x))
def qclass(t):
    if t is None: return "nothing"
    if t.kind.value == "logogram": return "commodity sign"
    if t.kind.value == "numeral":
        n = int(re.sub(r"\D", "", t.text) or 0); return "1" if n == 1 else "2-9" if n < 10 else "10-99" if n < 100 else "100+"
    return "nothing"
def ctype(st):
    st = st or "unknown"
    return "sanctuary" if "sanctuary" in st else st if st in ("palace", "villa", "town") else "other"
def extract(docs, site_of, xy_of, nonadmin, ctx_of):
    occ = collections.defaultdict(list); lists = []
    for d in docs:
        toks = [t for t in d.tokens if t.kind.value in ("word", "logogram", "numeral")]
        first = next((i for i, t in enumerate(toks) if t.kind.value == "word"), None); E = []
        for i, t in enumerate(toks):
            if t.kind.value != "word" or "-" not in t.text or sign_class(t.text): continue
            nxt = toks[i + 1] if i + 1 < len(toks) else None
            if nxt is not None and nxt.kind.value in ("numeral", "logogram"): E.append(t.text)
            occ[t.text].append(dict(doc=d.id, site=site_of(d), first=i == first, q=qclass(nxt), z=nonadmin(d), c=ctx_of(d)))
        if len(E) >= 2: lists.append(E)
    F = {}
    for w, oc in occ.items():
        q = collections.Counter(o["q"] for o in oc).most_common(1)[0][0]; fs = sum(o["first"] for o in oc) / len(oc); nd = len({o["doc"] for o in oc})
        ss = {o["site"] for o in oc}; pts = [xy_of(s) for s in ss if xy_of(s)]; rc = max((km(a, b) for a, b in itertools.combinations(pts, 2)), default=0)
        F[w] = dict(quantity=q, position="never" if fs == 0 else "mostly" if fs >= .5 else "sometimes", length=str(min(len(w.split("-")), 4)),
                    spread="1" if nd == 1 else "2-3" if nd <= 3 else "4-9" if nd <= 9 else "10+", sites="one" if len(ss) == 1 else "several",
                    reach="0" if rc == 0 else "<50" if rc < 50 else "50+", support="other objects" if any(o["z"] for o in oc) else "accounts only",
                    context=collections.Counter(o["c"] for o in oc).most_common(1)[0][0])
    nb = collections.defaultdict(list)
    for E in lists:
        for w in set(E): nb[w].append([v for v in E if v != w])
    return F, nb
def add_listnb(F, nb, labels):
    for w in F:
        c = collections.Counter(labels[v] for L in nb.get(w, []) for v in L if v in labels and labels[v] != "transaction")
        F[w]["listnb"] = c.most_common(1)[0][0] if c else "none"
def tables(F, lab, feats):
    T = {f: collections.defaultdict(collections.Counter) for f in feats}; n = collections.Counter()
    for w, k in lab.items():
        if w in F:
            n[k] += 1
            for f in feats: T[f][k][F[w][f]] += 1
    return T, n
def probs(Tb, nb_, Ta, na, m, vals, feats):
    P = {}
    for f in feats:
        P[f] = {}
        for k in KINDS:
            lb = {v: (Tb[f][k][v] + .5) / (nb_[k] + .5 * len(vals[f])) for v in vals[f]}
            P[f][k] = {v: (Ta[f][k][v] + m * lb[v]) / (na[k] + m) if (na[k] + m) > 0 else lb[v] for v in vals[f]} if Ta is not None else lb
    return P
def post(Fw, P, prior, feats):
    lp = {k: math.log(prior[k]) + sum(math.log(max(P[f][k].get(Fw[f], 1e-6), 1e-6)) for f in feats) for k in KINDS}
    mx = max(lp.values()); z = sum(math.exp(v - mx) for v in lp.values()); return {k: math.exp(v - mx) / z for k, v in lp.items()}
COMBOS = {"S": "S", "N": "N", "G": "G", "C": "C", "all": "SNGC", "no S": "NGC", "no N": "SGC", "no G": "SNC", "no C": "SNG"}
def score(rows):
    """rows: (truth, posterior) -> accuracy, balanced accuracy, mean log2 probability of the truth"""
    acc = sum(max(p, key=p.get) == t for t, p in rows) / len(rows)
    rec = [sum(max(p, key=p.get) == t for t, p in rows if t == k) / sum(t == k for t, _ in rows) for k in KINDS if any(t == k for t, _ in rows)]
    ll = sum(math.log2(max(p[t], 1e-9)) for t, p in rows) / len(rows)
    return dict(acc=round(acc, 3), bal=round(sum(rec) / len(rec), 3), log2p=round(ll, 3))
def feats_of(c): return [f for ch in c for f in CH[ch]]
# --- Linear B
lb_docs = [d for d in aegean.load("damos") if d.id[:2] in LBXY]
FB, NBB = extract(lb_docs, lambda d: d.id[:2], lambda s: LBXY.get(s), lambda d: " Z" in d.id, lambda d: "palace")
gold = {w: MAP_LB[k] for w, k in {**SERIES_GOLD, **GOLD}.items() if k in MAP_LB and w in FB}
words = sorted(gold); random.Random(4).shuffle(words); folds = [words[i::5] for i in range(5)]
res_lb = {}
for name, c in COMBOS.items():
    fe = feats_of(c); rows = []
    for k in range(5):
        test = set(folds[k]); train = {w: gold[w] for w in gold if w not in test}
        add_listnb(FB, NBB, train); vals = {f: sorted({FB[w][f] for w in FB}) for f in fe}
        T, n = tables(FB, train, fe); P = probs(T, n, None, None, 0, vals, fe)
        prior = {kk: (n[kk] + 1) / (sum(n.values()) + 5) for kk in KINDS}
        for w in test:
            rows.append((gold[w], post(FB[w], P, prior, fe)))
    res_lb[name] = score(rows)
res_lb["majority"] = round(max(collections.Counter(gold.values()).values()) / len(gold), 3); res_lb["words"] = len(gold)
print("Linear B", res_lb)
# --- Linear A (literature-free anchors), Linear B tables as prior
add_listnb(FB, NBB, gold)
la_docs = list(aegean.load("lineara"))
def site_la(d): return d.meta.site
def xy_la(s): return (SITES[s]["lat"], SITES[s]["lon"]) if s in SITES and SITES[s].get("lat") is not None else None
FA, NBA = extract(la_docs, site_la, xy_la, lambda d: re.search(r"[A-Z]Z[a-g]", d.id) is not None, lambda d: ctype(SITES.get(d.meta.site, {}).get("site_type")))
for w in FB: FB[w]["context"] = "palace"
ANC = {w: k for w, k in json.load(open(ROOT + "/data/litfree.json"))["literature_free_anchors"]["words"].items() if w in FA}
res_la = {}
for name, c in COMBOS.items():
    fe = feats_of(c); rows = []
    for w, k in ANC.items():
        rest = {x: y for x, y in ANC.items() if x != w}; add_listnb(FA, NBA, rest)
        vals = {f: sorted({F[x][f] for F in (FA, FB) for x in F}) for f in fe}
        Tb, nb_ = tables(FB, gold, fe); Ta, na = tables(FA, rest, fe); P = probs(Tb, nb_, Ta, na, 10, vals, fe)
        nn = collections.Counter(rest.values()); prior = {kk: (nn[kk] + 1) / (len(rest) + 5) for kk in KINDS}
        rows.append((k, post(FA[w], P, prior, fe)))
    res_la[name] = score(rows)
res_la["majority"] = round(max(collections.Counter(ANC.values()).values()) / len(ANC), 3); res_la["anchors"] = len(ANC)
print("Linear A", res_la)
json.dump(dict(channels=CH, linear_b_5fold=res_lb, linear_a_loo_literature_free=res_la), open(ROOT + "/data/channel_ablation.json", "w"), indent=1)
