"""How well do three (or fifteen) known persons and as many known places tell the two classes apart inside one Linear B archive (Section 3.2)?
Own code on the records, 2,000 random draws of the known words (the earlier figures of co/fg_anchor_em_lb.py rest on 20 draws). Slots without word
length, equal starting odds, kinds of the documents from the commodity signs (reader of co/z370.py, no ties). Writes data/few_anchors_lb.json."""
import os, sys, json, collections, numpy as np
_r = os.environ["ATLAS_ROOT"]; src = open(_r + "/analysis/co/z370.py").read(); sys.argv = ["x"]; exec(src[:src.index("def prepare(")])
def setup(G,s,length):
    U=collections.defaultdict(list)
    for x,k in zip(D,kind):
        if x[0]==s:
            for u in x[3]:
                if G.get(u[0]) in("person","place"): U[u[0]].append((u[1:] if length else u[1:4],k))
    W_=sorted(U); fe={f:i for i,f in enumerate(sorted({f for v in U.values() for a,_ in v for f in a},key=str))}; X=np.zeros((len(W_),len(fe))); K=np.zeros((len(W_),10))
    for i,w in enumerate(W_):
        for a,k in U[w]: K[i,k]+=1; X[i,[fe[f] for f in a]]+=1
    return np.array([G[w]=="person" for w in W_]),X,K
def draw(y,X,K,n,g,withk):
    P,Q=np.where(y)[0],np.where(~y)[0]; a=g.permutation(P)[:n],g.permutation(Q)[:n]; te=np.ones(len(y),bool); te[np.r_[a]]=False; sc=[]
    N=[X[i].sum(0) for i in a]; V=(N[0]+N[1])>0; tot=[K[i].sum() for i in a]
    for j,i in enumerate(a):
        L=np.where(V,np.log((N[j]+1)/(N[j].sum()+V.sum())),0); s=X@L
        if withk: s=s+K@np.log((K[i].sum(0)+1)/(tot[j]+10))
        sc.append(s)
    r=sc[0]>sc[1]; return ((r[te&y]).mean()+(~r[te&~y]).mean())/2

out = dict(draws=2000, cells={})
for nm, G in (("wide key", W), ("hand-made key", H)):
    for s, site in (("PY", "Pylos"), ("KN", "Knossos")):
        y, X, K = setup(G, s, False)
        for n in (3, 15):
            if min(y.sum(), (~y).sum()) <= n + 3: continue
            for wk in (True, False):
                g = np.random.default_rng(1); v = np.array([draw(y, X, K, n, g, wk) for _ in range(2000)]); o = out["cells"][f"{nm} | {site} | {n} | " + ("with kinds" if wk else "slots alone")] = dict(persons=int(y.sum()), places=int((~y).sum()), balanced=round(float(v.mean()), 4), q10_90=[round(float(t), 4) for t in np.quantile(v, (.1, .9))], share_at_or_below_chance=round(float((v <= .5).mean()), 4)); print(nm, site, n, wk, o)
json.dump(out, open(ROOT + "/data/few_anchors_lb.json", "w"), indent=1)
