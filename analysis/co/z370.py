"""Z370 (key data/z370_key.json): the gain from document kinds for word classes inside an archive (Section 3.2), recomputed from the records
with own code: 95% intervals over words, kinds shuffled among the documents of the site, with and without word length among the slots.
Writes data/z370_result.json; 'dry': sizes and the known rates only."""
import os, json
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; os.chdir(ROOT); DRY = "dry" in __import__("sys").argv[1:]
import re,math,collections,aegean,sys
sys.path.insert(0,ROOT+"/analysis"); from lb_gold import GOLD as H; import lb_gold_series as SG
W={**SG.SERIES_GOLD,**SG.RARE_OTHER,**H}; C_=collections.Counter
tr=dict(A=0,V=0,C=1,D=1,E=2,F=3,G=4,J=5,K=6,L=7); O=[(5,"AES AUR"),(7,"TELA LANA *146"),(6,0),(1,"OVIS CAP SUS BOS"),(4,"AROM CYP PYC KO SA ME"),(3,"OLE NI VIN OLIV FAR"),(2,"GRA HORD"),(0,"VIR MUL")]
D=[]; ok=lambda w:"-" in w and not re.search(r"[\[\]?̣]",w)
for d in aegean.load("damos"):
    m=re.match(r"(KN|PY) ([A-Z][a-z]?)",d.id); T=[t for t in d.tokens if t.kind.value!="separator"]
    if not m or not any(t.kind.value in("logogram","word") for t in T): continue
    L={re.split(r"[+:;]",t.text.upper())[0] for t in T if t.kind.value=="logogram"}; run=best=0
    for a,b in zip(T,T[1:]):
        if a.kind.value=="word": run=run+1 if b.kind.value=="numeral" and b.text=="1" else 0; best=max(best,run)
    sg=next((k for k,v in O if (any(re.match(r"\*2\d\d",x) or x.endswith("VAS") for x in L) if v==0 else L&set(v.split()))),0 if best>=3 else 9)
    k=lambda t:{"numeral":"num","logogram":"logo","word":"word"}.get(t.kind.value,"other"); occ=[]; first=True
    for i,t in enumerate(T):
        if t.kind.value=="word" and ok(t.text): occ.append((t.text,("n",k(T[i+1]) if i+1<len(T) else "end"),("p",k(T[i-1]) if i else "start"),("f",first),("l",min(t.text.count("-")+1,4)))); first=False
    D.append((m[1],8 if m[2] in("Fp","Fr","Tn") else tr.get(m[2][0],9),sg,occ))
cal={s:collections.defaultdict(C_) for s in("KN","PY")}
for s,t,g,_ in D: cal["PY" if s=="KN" else "KN"][g][t]+=1
kind=[max(range(10),key=lambda k:(cal[s][g][k],-k)) for s,t,g,_ in D]; ng=10

KD = np.array(kind)
def prepare(G, s, length):
    """everything that does not depend on the kinds: the uses of the key words at the site, the folds, the slot scores"""
    o = "PY" if s == "KN" else "KN"; at = {z: {u[0] for x in D if x[0] == z for u in x[3] if u[0] in G} for z in (s, o)}; test = sorted(at[s] - at[o]); cl = sorted(set(G.values())); ci = {c: i for i, c in enumerate(cl)}; nc = len(cl)
    words = test + sorted(at[s] & at[o]); wi = {w: i for i, w in enumerate(words)}; y = np.array([ci[G[w]] for w in words]); US = [(wi[u[0]], di, u[1:] if length else u[1:4]) for di, x in enumerate(D) if x[0] == s for u in x[3] if u[0] in wi]
    uw, ud = np.array([u[0] for u in US]), np.array([u[1] for u in US]); fold = np.full(len(words), -1); fold[:len(test)] = np.arange(len(test)) % 5; FE = {f: i for i, f in enumerate(sorted({f for u in US for f in u[2]}, key=str))}; X = np.zeros((len(US), len(FE)))
    for r, u in enumerate(US): X[r, [FE[f] for f in u[2]]] = 1
    B = np.full((len(test), nc), np.nan)
    for f in range(5):
        tr = fold[uw] != f; N = np.array([X[tr & (y[uw] == c)].sum(0) for c in range(nc)]); V = N.sum(0) > 0; pr = np.bincount(y[uw[tr]], minlength=nc); L = np.where(V, np.log((N + 1) / (N.sum(1, keepdims=True) + V.sum())), 0); sc = np.log((pr + 1) / (pr.sum() + nc)) + np.array([np.bincount(uw, X @ L[c], len(words)) for c in range(nc)]).T; m = fold[:len(test)] == f; B[m] = sc[:len(test)][m]
    return dict(test=test, y=y, uw=uw, ud=ud, fold=fold, nc=nc, n=len(test), words=len(words), B=B)
def right(p, K=None):
    """which test words get their class, from the slots alone (K None) or with the kind of each document"""
    n = p["n"]; R = np.array(p["B"])
    if K is not None:
        k = K[p["ud"]]; yu = p["y"][p["uw"]]
        for f in range(5):
            tr = p["fold"][p["uw"]] != f; N = np.bincount(yu[tr] * 10 + k[tr], minlength=10 * p["nc"]).reshape(p["nc"], 10); L = np.log((N + 1) / (N.sum(1, keepdims=True) + 10)); m = np.where(p["fold"][:n] == f)[0]; use = np.isin(p["uw"], m)
            R[m] += np.array([np.bincount(p["uw"][use], L[c][k[use]], p["words"]) for c in range(p["nc"])]).T[m]
    return R.argmax(1) == p["y"][:n]
Z = json.load(open(ROOT + "/data/z354_result.json")); out = dict(test="Z370", shuffles=10000, sites={}); g = np.random.default_rng(370)
for nm, G in (("wide key", W), ("hand-made key", H)):
    for s, site in (("PY", "Pylos"), ("KN", "Knossos")):
        idx = np.array([i for i, x in enumerate(D) if x[0] == s])
        for length in (True, False):
            p = prepare(G, s, length); a, b = right(p), right(p, KD); n = p["n"]; z = Z["wide_key" if nm[0] == "w" else "hand_key"]["without_ties"][site]; com = np.bincount(p["y"][:n]).max() / n
            if length: assert [round(float(a.mean()), 3), round(float(b.mean()), 3), n] == [z["slots"], z["with_kinds"], z["words"]], (a.mean(), b.mean(), z)
            if DRY: print(nm, site, length, n, round(a.mean(), 3), round(b.mean(), 3), round(com, 3)); continue
            d = b.astype(float) - a; J = g.integers(0, n, (10000, n)); nul = []
            for _ in range(10000): K = KD.copy(); K[idx] = KD[g.permutation(idx)]; nul.append(right(p, K).mean() - a.mean())
            e = b.astype(float) - com; q = lambda v: [round(float(t), 4) for t in np.quantile(v, (.025, .975))]
            lab = p["y"][:n]; bal = lambda r: round(float(np.mean([r[lab == c].mean() for c in np.unique(lab)])), 3)
            o = dict(words=n, classes=int(len(np.unique(lab))), commonest=round(float(com), 4), slots=round(float(a.mean()), 4), with_kinds=round(float(b.mean()), 4), gain=round(float(d.mean()), 4), gain_95=q(d[J].mean(1)), shuffled_gain=round(float(np.mean(nul)), 4), p=(sum(v >= d.mean() - 1e-12 for v in nul) + 1) / 10001, over_commonest=round(float(e.mean()), 4), over_commonest_95=q(e[J].mean(1)), balanced_slots=bal(a), balanced_with_kinds=bal(b))
            o["verdict"] = "HOLDS" if o["gain_95"][0] > 0 and o["p"] < .05 else "NOT SHOWN"; out["sites"][f"{nm} | {site} | " + ("with length" if length else "without length")] = o; print(nm, site, length, o, flush=True)
if DRY: sys.exit()
v = {k: x["verdict"] == "HOLDS" for k, x in out["sites"].items()}; t = lambda nm, l: [v[f"{nm} | {s} | {l}"] for s in ("Pylos", "Knossos")]
out["verdict"] = "HOLDS AT BOTH SITES" if all(t("wide key", "with length")) else "HOLDS AT ONE SITE" if any(t("wide key", "with length")) else "NOT SHOWN"; out["predictions"] = dict(P1=v["wide key | Pylos | with length"], P2=v["wide key | Knossos | with length"], P3=not all(t("hand-made key", "with length")), P4=not v["wide key | Knossos | without length"])
json.dump(out, open(ROOT + "/data/z370_result.json", "w"), indent=1); print(out["verdict"], out["predictions"])
