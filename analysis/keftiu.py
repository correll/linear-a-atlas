"""Do Egyptian renderings of Keftiu (Minoan) words match Linear A words more than chance?
Consonant skeletons are compared (Egyptian script writes consonants, Linear A syllables are read with
Linear B values). Classes merge sounds either script may not distinguish."""
import json, random, re, collections, statistics
CL = {'P':'P','B':'P','T':'T','D':'T','K':'K','Q':'K','G':'K','S':'S','Z':'S','R':'R','L':'R','N':'N','M':'M','W':'W','J':'J','Y':'J','H':''}
def la_skel(w):
    out=[]
    for s in w.split('-'):
        m=re.match(r'([A-Z]*?)([AEIOU]+)$', re.sub(r'[₂₃]','',s))
        if not m: return None
        c=m.group(1)
        if c: out.append(CL.get(c[0],''))
    return ''.join(x for x in out if x and x!='J')  # drop glides: Egyptian j/w also mark vowels
words=[w['word'] for w in json.load(open('out/words.json'))]
la={}
for w in words:
    s=la_skel(w)
    if s and len(s)>=2: la.setdefault(s,[]).append(w)
# Keftiu spell 1 (London Medical Papyrus, BM EA 10059), conventional vocalised segmentation
spell = {'sente':'SNT','kepe':'KP','ejmentere':'MNTR','kekere':'KKR'}
# Amenhotep III list toponyms with Linear B / Linear A counterparts are not independent of Linear B; not used
def hits(sk): return sorted(set(sum((la.get(s,[]) for s in [sk]),[])))
obs = {k: hits(v) for k,v in spell.items()}
n_obs = sum(1 for v in obs.values() if v)
print('matches:', obs)
cons=list('PTKSRNMW'); rnd=random.Random(2); null=[]
for _ in range(20000):
    n=0
    for v in spell.values():
        sk=''.join(rnd.choice(cons) for _ in v)
        n+= bool(la.get(sk))
    null.append(n)
p=(sum(x>=n_obs for x in null)+1)/20001
print('spell words with a Linear A match:', n_obs, 'of', len(spell), '| random skeletons:', round(statistics.mean(null),2), 'p=',round(p,4))
json.dump(dict(matches=obs, n=n_obs, random_mean=round(statistics.mean(null),2), p=round(p,4)), open('out/keftiu.json','w'))
