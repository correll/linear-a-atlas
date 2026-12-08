"""Kober-style minimal pairs by position in the word (initial / medial / final), Linear A and Knossos tablets drawn to
Linear A's vocabulary size; then the final-sign pairs that keep their consonant. Numbers quoted in the 'kober' finding."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys,io,contextlib,random,collections,re
sys.path.insert(0,ROOT + '/analysis'); sys.path.insert(0,ROOT + '/analysis/robust')
exec(open(ROOT + '/analysis/robust/rb_kober.py').read().split('A = run(')[0])
import aegean
def run_pos(V,pos,n=10000):
    V={w for w in V if all(cv(s) for s in w)}
    by=collections.defaultdict(list)
    for w in V:
        for i in range(len(w)):
            p='initial' if i==0 else 'final' if i==len(w)-1 else 'medial'
            if p==pos: by[(len(w),i,w[:i]+w[i+1:])].append(w[i])
    P=[]
    for L in by.values():
        L=sorted(set(L)); P+=[(L[a],L[b]) for a in range(len(L)) for b in range(a+1,len(L))]
    signs=sorted({s for w in V for s in w}); freq=collections.Counter(s for w in V for s in w)
    order=sorted(signs,key=lambda s:-freq[s]); bins=[order[i:i+6] for i in range(0,len(order),6)]; val={s:cv(s) for s in signs}
    sc=lambda m:(sum(m[a][0]==m[b][0] for a,b in P),sum(m[a][1]==m[b][1] for a,b in P))
    c0,v0=sc(val); cs=[];vs=[]
    for _ in range(n):
        m={}
        for b in bins:
            vv=[val[s] for s in b]; rng.shuffle(vv); m.update(zip(b,vv))
        x,y=sc(m); cs.append(x); vs.append(y)
    return len(P),c0,round(np.mean(cs),1),(sum(x>=c0 for x in cs)+1)/(n+1),v0,round(np.mean(vs),1),(sum(y>=v0 for y in vs)+1)/(n+1)
VA=vocab('lineara')
for pos in ('initial','medial','final'): print('LA',pos,run_pos(VA,pos))
# Knossos whole-tablet subsets of LA vocab size
docs=[d for d in aegean.load('damos') if d.id.startswith('KN')]
def dv(d):
    S=set()
    for w in d.words:
        raw=list(w.signs or w.text.split('-'))
        if any(ch in w.text+''.join(raw) for ch in '[]?⸤⸥'): continue
        s=tuple(x.upper() for x in raw)
        if len(s)>=2 and all(re.match(r'^[A-Z]+[₂₃]?$',x) for x in s): S.add(s)
    return S
DV=[dv(d) for d in docs]
for rep in range(3):
    idx=list(range(len(docs))); random.Random(rep).shuffle(idx); V=set()
    for i in idx:
        if len(V)>=len(VA): break
        V|=DV[i]
    print('KN tablets',len(V),[run_pos(V,pos,1000) for pos in ('initial','medial','final')])

V={w for w in VA if all(cv(s) for s in w)}
by=collections.defaultdict(set)
for w in V: by[w[:-1]].add(w)
ex=collections.Counter(); exw=collections.defaultdict(list)
for st,L in by.items():
    L=sorted(L)
    for a in range(len(L)):
        for b in range(a+1,len(L)):
            x,y=L[a][-1],L[b][-1]
            if cv(x)[0]==cv(y)[0]:
                k=cv(x)[0]+': -'+'/'.join(sorted([cv(x)[1],cv(y)[1]])); ex[k]+=1; exw[k].append('-'.join(L[a])+' / '+'-'.join(L[b]))
for k,n in ex.most_common(12): print(k,n,exw[k][:4])
