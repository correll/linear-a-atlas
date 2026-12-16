"""An independent reader of the layout clues: unit lists, entry slots and list votes found from the transliterated texts of
data/objects.json by the definitions printed in paper/paper.tex (Materials and methods, "Clues from the layout"), without the
corpus library and the scripts that build the ledger; only the list of known words is taken from co/anchors.py. Texts whose
glosses cannot be matched with their list of words are skipped and named. Prints how many ledger rows are found again.
Run from the repository root: python analysis/artifact/clues_from_text.py"""
import json, re, collections
O=json.load(open("data/objects.json")); E=json.load(open("data/evidence.json"))
FR=re.compile(r"^(≈|[¹²³⁴⁵⁶⁷⁸⁹⁰]+⁄[₀-₉]+|[½¼¾⅓⅔⅛⅙⅕]|\d+/\d+)+$"); isn=lambda x: x.isdigit() or bool(FR.match(x))
wordlike=re.compile(r"^[A-Z*\d][A-Z₂₃₄\d*]*(-[A-Z*\d][A-Z₂₃₄\d*]*)+$")
LISTS=[]; unit=set(); slot=collections.Counter(); skipped=[]; used=0
for o in O:
    W=(o.get("words") or "").split(); raw=(o.get("reading") or "").replace("\n"," ")
    if not W or not raw: continue
    raw=re.sub(r'"[^"]*"\??',"@Q",raw); raw=re.sub(r"\b[A-Z][a-z]+(?: \([^)]*\))?","@Q",raw)   # glosses that stand for a word
    i=0; T=[]; ok=True
    for x in raw.split():
        x=x.rstrip("?") or x
        if x in("𐄁","≈"): continue
        if x=="@Q":
            if i<len(W): T.append(("w",W[i])); i+=1
            else: ok=False
        elif isn(x): T.append(("n",x))
        elif wordlike.match(x):
            if i<len(W) and W[i]==x: i+=1
            elif x not in W: T.append(("s",x)); continue
            else: ok=False
            T.append(("w",x))
        else: T.append(("s",x))
    if not ok or i!=len(W): skipped.append(o["id"]); continue
    used+=1; ent=[]
    for j,(k,x) in enumerate(T):
        if k!="w": continue
        q=j+1+(j+1<len(T) and T[j+1][0]=="s")
        if q<len(T) and T[q][0]=="n": ent.append((x,T[q][1] if not(q+1<len(T) and T[q+1][0]=="n" and not T[q+1][1].isdigit()) else "x"))
    if len(ent)>=2: LISTS.append([w for w,_ in ent])
    for w,_ in ent: slot[w]=max(slot[w],len(ent))
    run=[]
    for w,n in ent+[("",None)]:
        if n=="1": run.append(w)
        else:
            if len(run)>=3: unit|=set(run)
            run=[]
sk={w for o in O if o["id"] in skipped for w in (o["words"] or "").split()}
U={r["word"] for r in E["rows"] if r["factor"]=="unit list"}; L={r["word"] for r in E["rows"] if r["factor"]=="entry slot"}; has={r["word"] for r in E["rows"] if r["factor"] in("list","unit list","anchor","name match")}
s={w for w,c in slot.items() if c>=5 and "-" in w and w not in has}
print("texts read",used,"not aligned",len(skipped),skipped[:12])
for n,a,b in(("unit list",U,unit),("entry slot",L,s)): print(n,"ledger",len(a),"text",len(b),"both",len(a&b),"| only ledger, not on a skipped text:",sorted(a-b-sk),"| on a skipped text:",len((a-b)&sk),"| only text:",sorted(b-a))

import sys; sys.path.insert(0,"analysis"); sys.path.insert(0,"analysis/co"); from anchors import anchors
K={w:k for w,(k,_) in anchors().items() if k!="transaction"}; print("known words that vote",len(K))
V=collections.defaultdict(list)
for e in LISTS:
    for i,w in enumerate(e):
        for j,v in enumerate(e):
            if i!=j and v!=w and v in K: V[w].append(K[v])
def say(v):
    c=collections.Counter(v); k,n=c.most_common(1)[0]; return k,("1 vote" if n==1 else "2 votes" if n==2 else "3+ votes")+(", unanimous" if n==len(v) else ", mixed")
A={r["word"]:(r["kind"],r["value"]) for r in E["rows"] if r["factor"]=="list"}; B={w:say(v) for w,v in V.items()}
print("list rows",len(A),"from text",len(B),"same class and votes",sum(B.get(w)==a for w,a in A.items()),"| other",[(w,a,B.get(w)) for w,a in A.items() if B.get(w)!=a and w not in sk][:12],"| on skipped text",sum(B.get(w)!=a and w in sk for w,a in A.items()),"| only text",[(w,B[w]) for w in B if w not in A][:12])
