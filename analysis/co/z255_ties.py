"""Second, separate computation of Z255 (hidden sign values from Linear B words), not registered: signs with equally many votes share the hit, where Z255
takes the first by the alphabet. 2,000 shuffles of the sign values, seed 7. Writes data/z255_ties.json."""
import os,json; ROOT=os.environ["ATLAS_ROOT"]
import aegean,re,random,collections,statistics as st
isp=lambda x:bool(re.fullmatch(r"[A-Z]*[AEIOU]",x)); ok=lambda x:bool(re.fullmatch(r"[A-Z0-9*]+",x)); tr=str.maketrans("₂₃","23")
A=set()
for d in aegean.load("lineara"):
    for w in d.words:
        s=tuple(x.upper().translate(tr) for x in (w.signs or w.text.split("-")))
        if len(s)>2 and all(map(ok,s)): A.add(s)
B={"KN":set(),"PY":set()}
for d in aegean.load("damos"):
    k=d.id.split()[0]
    if k in B:
        for w in d.words:
            s=tuple(x.upper() for x in w.text.split("-"))
            if len(s)>2 and all(map(ok,s)): B[k].add(s)
signs=sorted({x for s in A for x in s if isp(x)}); con=lambda x: x[:-1] if isp(x) else x
print("words",len(A),{k:len(v) for k,v in B.items()},"signs",len(signs))
def run(site):
    fill=collections.defaultdict(list)
    for s in B[site]:
        for i in range(len(s)): fill[(i,s[:i],s[i+1:])].append(s[i])
    return fill
def score(fill,m):
    V=collections.defaultdict(collections.Counter)
    for s in A:
        for i,x in enumerate(s):
            if not isp(x) or s.count(x)>1 or any(not isp(y) for y in s): continue
            f=fill.get((i,tuple(m[y] for y in s[:i]),tuple(m[y] for y in s[i+1:])))
            if f:
                for y in f: V[x][y]+=1/len(f)
    e=c=0
    for x,v in V.items():
        t=max(v.values()); T=[y for y in v if abs(v[y]-t)<1e-9]; e+=sum(y==x for y in T)/len(T); c+=sum(con(y)==con(x) for y in T)/len(T)
    return len(V),e,c
R=random.Random(7); out=dict(registered=False, shuffles=2000)
for site in B:
    fill=run(site); o=score(fill,{x:x for x in signs}); N=[]
    for _ in range(2000): q=signs[:]; R.shuffle(q); N.append(score(fill,dict(zip(signs,q))))
    k=lambda j:(1+sum(n[j]>=o[j]-1e-9 for n in N))/2001
    out[site]=dict(signs=o[0],exact=round(o[1],2),consonant=round(o[2],2),null_exact=round(st.mean(n[1] for n in N),2),null_consonant=round(st.mean(n[2] for n in N),2),p_exact=round(k(1),4),p_consonant=round(k(2),4)); print(site,out[site])
json.dump(out,open(ROOT+"/data/z255_ties.json","w"),indent=1)
