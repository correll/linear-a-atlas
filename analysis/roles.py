"""Assign Linear A words to roles from how they are used, seeded with known cases; leave-one-out validation
and a scrambled-feature control."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys; sys.path.insert(0, ROOT + '/analysis'); from support import support  # Zakros tablets fix
import aegean, collections, math, random, json, statistics
docs=list(aegean.load('lineara'))
REL=('Stone vessel','Metal object','Stone object'); SEAL=('Nodule','Roundel','Sealing')
F=collections.defaultdict(lambda: collections.Counter()); N=collections.Counter(); sites=collections.defaultdict(set)
for d in docs:
    t=d.tokens; words=[x for x in t if x.kind.value=='word']
    has_vir=any(x.text.startswith('VIR') for x in t)
    for i,x in enumerate(t):
        if x.kind.value!='word' or len(x.signs)<2: continue
        w=x.text; N[w]+=1; sites[w].add(d.meta.site); f=F[w]
        nx=t[i+1] if i+1<len(t) else None
        f['first']+= words[0] is x
        f['num']+= bool(nx and nx.kind.value=='numeral')
        f['num1']+= bool(nx and nx.text=='1')
        f['logo']+= bool(nx and nx.kind.value=='logogram')
        f['vir']+= has_vir
        f['rel']+= support(d) in REL
        f['seal']+= support(d) in SEAL
        f['big']+= bool(nx and nx.kind.value=='numeral' and nx.text.isdigit() and int(nx.text)>=10)
        f['sep']+= bool(nx and nx.kind.value=='separator')
KEYS=['first','num','num1','logo','vir','rel','seal','big','sep']
def vec(w): return [F[w][k]/N[w] for k in KEYS]+[math.log(1+len(sites[w]))/2, math.log(1+N[w])/4]
SEEDS={'place':['PA-I-TO','SU-KI-RI-TA','SE-TO-I-JA'],
       'person':['KU-PA₃-PA₃','KA-JU','KU-PA₃-NU','PA-JA-RE','SA-MA-RO','DA-TA-RE'],
       'transaction':['KU-RO','PO-TO-KU-RO','KI-RO','SA-RA₂'],
       'religious':['A-TA-I-*301-WA-JA','JA-SA-SA-RA-ME','U-NA-KA-NA-SI','I-PI-NA-MA','SI-RU-TE']}
def cent(vs): return [statistics.mean(c) for c in zip(*vs)]
def dist(a,b): return math.dist(a,b)
def classify(w, seeds, V):
    cs={r:cent([V[s] for s in ss if s!=w]) for r,ss in seeds.items() if [s for s in ss if s!=w]}
    return min(cs, key=lambda r: dist(V[w],cs[r]))
V={w:vec(w) for w in N}
lab=[(w,r) for r,ss in SEEDS.items() for w in ss if w in V]
acc=sum(classify(w,SEEDS,V)==r for w,r in lab)/len(lab)
# scrambled control: shuffle feature vectors among words
rnd=random.Random(1); accs=[]
words=list(V); vals=list(V.values())
for _ in range(2000):
    rnd.shuffle(vals); Vs=dict(zip(words,vals))
    accs.append(sum(classify(w,SEEDS,Vs)==r for w,r in lab)/len(lab))
p=(sum(a>=acc for a in accs)+1)/2001
print(f'leave-one-out accuracy {acc:.0%} on {len(lab)} seeds; scrambled {statistics.mean(accs):.0%}, p={p:.4f}')
for w,r in lab: print('  ',w,r,'->',classify(w,SEEDS,V))
# classify all words with 2+ occurrences
out=collections.defaultdict(list)
cs={r:cent([V[s] for s in ss]) for r,ss in SEEDS.items()}
for w in V:
    if N[w]<2 or any(w in ss for ss in SEEDS.values()): continue
    d={r:dist(V[w],c) for r,c in cs.items()}; r=min(d,key=d.get); conf=sorted(d.values())[1]-d[r]
    out[r].append((w,N[w],round(conf,3)))
for r in out: out[r].sort(key=lambda x:-x[2])
for r,v in out.items(): print(r, len(v), [x[0] for x in v[:15]])
json.dump(dict(accuracy=acc, scrambled=statistics.mean(accs), p=p, roles={r:v for r,v in out.items()}), open('out/roles.json','w'), ensure_ascii=False)
