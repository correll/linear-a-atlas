import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json,re
O=[o['id'] for o in json.load(open(ROOT + '/data/objects.json'))]
OU={o.upper() for o in O}
L={r['id']:r for r in json.load(open(ROOT + '/data/literature.json'))}
R=json.load(open('missing_candidates.json'))
def present(i):
    k=re.sub(r'\W','',i).upper()
    alts={k,k.replace('WE','WC',1),k.replace('WC','WE',1)}
    return any(a in OU or any(o.startswith(a) and re.fullmatch(re.escape(a)+r'[A-Z+0-9]*',o) for o in OU) for a in alts)
LBSER=('Wm','Ws','Wu','Wr','Wt','Wn','Wv')
OCR={'PK Za 8476','IO Za 274','KH Wc 2','KN We 48','KH We 48','HT Wc 3020','HT We 3020','HT Zd 156'}  # last three: joined IDs in the corpus
cands=[r for r in R if r['known_site'] and r['id'] not in OCR and not (len(r['id'].split())>1 and r['id'].split()[1] in LBSER) and not present(r['id'])]
DF=[("ARKH Zc 8",True),("KH Wc 2123",True),("KH Wc 2124",True),("KH Wc 2125",False),("KH 102",True),("KH 104",True),("KH 105",True),
 ("KKH Zb 1",True),("KN Zb 36a-d",False),("KN Zg 57",True),("KN Zg 58",True),("PE Zc 4",True),("PK Za 27",True),("PK Za 28",True),
 ("SKO Zc 1",True),("THE Zg 15",True),("THE Zg 16",True),("THE Zb 14",False),("VRY Zb 2",True),("VRY Zb 3",True),("VRY Za 4",False),
 ("PO Zg 1",False),("Kommos vase fragment (2019, unnumbered)",False)]
def ref(p):
    r=L.get(p); 
    return dict(id=p, ref=((r['authors'][0].split()[-1] if r and r['authors'] else '?')+' '+str(r.get('year','') if r else '')).strip(), url=r.get('url') if r else None)
out=dict(del_freo_2016_2021=dict(listed=len(DF),in_corpus=sum(x[1] for x in DF),missing=[x[0] for x in DF if not x[1]]),
 placeholders=[dict(id=k,note="in the corpus without a full reading. The overview by Kanta, Nakassis, Palaima & Perna (Ariadne Suppl. 5, 2024, 27-43; read 8 Dec) gives no transliteration; the readings await the final publication (Kanta ed., Anetaki II, forthcoming). From the overview: the ring (Zg 57, about 119 signs, no numerals) is mostly logograms in framed panels (12 animals, vases with a syllabogram in ligature, textiles, hides, grain/olive signs) with about 15 sign groups that have few parallels elsewhere; the handle (Zg 58) is an account with numerals and a run of six different fraction signs, ordered differently from the values proposed so far") for k in ('KNZg57a','KNZg57b','KNZg58')],
 cited_but_missing=[dict(id=r['id'],cited_by=[ref(p) for p in r['papers']],mentions=r['mentions']) for r in cands])
NOTES={'KH Wc 2126':'Hallager & Andreadaki-Vlazaki 2018 (Kadmos 57): possible wedge-shaped roundel from an LM IIIC floor, seal device unclear, no inscription.',
 'PS Za 1':'Libation-table fragment from the Psychro (Diktaian) cave, first published by Evans 1897; its text matters for the DI-KI-TE finding.',
 'THE Zb 14':"Del Freo's 2016-2021 survey says the Akrotiri lamp graffito was numbered Zb 15 by its editors (Tzachili & Karnava 2016) but is better classed Zb 14, with a doubtful reading AB 09-A 332. The corpus's THE Zb 15 reads RE-SA 2 on a clay vessel: check whether these are the same object."}
for c in out['cited_but_missing']:
    if c['id'] in NOTES: c['note']=NOTES[c['id']]
json.dump(out,open(ROOT + '/data/missing_docs.json','w'),ensure_ascii=False,indent=1)
print(len(cands),[c['id'] for c in cands])
