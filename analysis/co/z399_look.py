"""Look at the wine candidate of Z399 after the run (not pre-registered): nearest entries, tablets, each language alone. Run from the repo root with ATLAS_ROOT set."""
import os,sys,re,json,random,collections; sys.path.insert(0,'analysis/co'); import numpy as np, z397 as z; m=z.m
T,A=z.tied("LA"); W=T["wine"]; D=m.load(); rx=re.compile(r"\b(wine|must|grapes?|vines?|vineyard|winepress)\b(?!.*(container|vat\b|vinegar))",re.I); full=re.compile(z.FIELD["wine"],re.I)
E=D["All Semitic"]; f1=np.flatnonzero(m.flags(E,full)); f2=np.flatnonzero(m.flags(E,rx))
for w in W:
    d=m.dists(m.signs(w),E)
    for f,p in((f1,full),(f2,rx)): print(w,[(round(float(d[i]),2),)+next((x[0],x[1][:60]) for x in E["ent"][i] if p.search(x[1])) for i in f[np.argsort(d[f])[:3]]])
for o in json.load(open('data/objects.json')):
    t=(o.get("reading") or "").replace("\n"," ")
    if any(re.search(re.escape(w)+r" (𐄁 )?(wine|vinegar|\S*VIN)",t) for w in W): print(o["id"],t[:330])
print({w:sum(w in (o.get("words")or"").split() for o in json.load(open('data/objects.json'))) for w in W})
nn=collections.Counter(len(w.split("-")) for w in W); C=[w for w in A if w not in W and len(w.split("-")) in nn]; print(nn,{n:sum(len(c.split("-"))==n for c in C) for n in nn})
for k in("All Semitic","Akkadian","Hebrew","Ugaritic","Aramaic","Greek"):
  for nm,p in(("full",full),("named",rx)):
    fl=m.flags(D[k],p)
    if fl.sum()<5: print(k,nm,"few",fl.sum()); continue
    U=m.uscore(W+C,D[k],fl,np.random.default_rng(7)); s=lambda X:m.setp(U,X,C,np.random.default_rng(1),10000)
    print(k,nm,int(fl.sum()),"all",s(W),"wine sign only",s([w for w in W if w not in("I-KU-PI","RA-KI-TA-NA-SI","PU-RA")]),"without two best",s(sorted(W,key=lambda w:U[w][1])[2:]),{w:round(U[w][1],2) for w in W})
