"""Genre side-by-side: Linear B Knossos Fp oil-offering lists (to deities) vs Linear A commodity lists.
Signature of an offering list: a few recipients recur on most tablets, with small fractional amounts."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys; sys.path.insert(0, ROOT + '/analysis'); from support import support  # Zakros tablets fix
import json, collections, aegean, re
# KN Fp(1) 1, 5, 6, 7, 13, 14, 15, 16, 18, 48 and Fp(2) 354, 363 (LiBER); recipients only, month names removed
FP = {
 'Fp1':  ['di-ka-ta-jo di-we','da-da-re-jo-de','pa-de','pa-si-te-o-i','qe-ra-si-ja','a-mi-ni-so pa-si-te-o-i','e-ri-nu','*47-da-de','a-ne-mo i-je-re-ja'],
 'Fp5':  ['qe-ra-si-ja','pa-si-te-o-i'],
 'Fp6':  ['pa-si-te-o-i','qe-ra-si-ja'],
 'Fp7':  ['di-ka-ta-de'],
 'Fp13': ['*47-ku-to-de','pi-pi-tu-na','au-ri-mo-de','pa-si-te-o-i','qe-ra-si-ja','a-ne-mo i-je-re-ja','u-ta-no a-ne-mo-i-je-re-ja'],
 'Fp14': ['a-ma-ko-to jo-te-re-pa-to e-ke-se-si','qe-ra-si-ja','a-mi-ni-so-de pa-si-te-o-i','a-re'],
 'Fp15': ['*56-ti','pa-si-te-o-i'],
 'Fp16': ['pa-si-te-o-i','qe-ra-si-ja'],
 'Fp18': ['da-da-re-jo-de','pa-si-te-o-i'],
 'Fp48': ['si-ja-ma-to','pa-de','qe-ra-si-ja','pa-si-te-o-i','a-mi-ni-so-de pa-si-te-o-i'],
 'Fp354':['ka-ra-e-i-jo','pa-ja-ni-jo'],
 'Fp363':['da-*83-ja-de i-je-ro','ki-ri-te-wi-ja','di-wo-pu-ka-ta'],
}
def profile(lists):
    n=len(lists); c=collections.Counter()
    for recs in lists.values():
        for r in set(recs): c[r.split()[-1]]+=1   # head word (pa-si-te-o-i in 'a-mi-ni-so pa-si-te-o-i')
    top=c.most_common(3)
    share_top=top[0][1]/n
    recurring=sum(1 for r,k in c.items() if k>=2)/len(c)
    return dict(tablets=n, recipients=len(c), top=[(r,k) for r,k in top], top_share=round(share_top,2), share_recurring=round(recurring,2))
print('Linear B KN Fp offerings:', profile(FP))

# Linear A: recipients = word immediately before a numeral or a commodity sign, grouped by the commodity on the tablet
docs=[d for d in aegean.load('lineara') if support(d) in ('Tablet','Lames (short thin tablet)')]
COM=('OLE','VIN','GRA','CYP','NI','OLIV','VIR','FIC','CAP','OVIS')
by=collections.defaultdict(dict)
for d in docs:
    t=d.tokens; logos={x.text.split('+')[0] for x in t if x.kind.value=='logogram'}
    recs=[]
    for i,x in enumerate(t[:-1]):
        if x.kind.value=='word' and len(x.signs)>=2 and x.text not in ('KU-RO','PO-TO-KU-RO','KI-RO') and t[i+1].kind.value in ('numeral','logogram'):
            recs.append(x.text)
    if not recs: continue
    for c in COM:
        if c in logos: by[c][d.id]=recs
res={}
for c,l in by.items():
    if len(l)>=5:
        res[c]=profile(l); print('Linear A',c,res[c])
json.dump(dict(fp=profile(FP),la=res),open('out/genre.json','w'),ensure_ascii=False,indent=1)
