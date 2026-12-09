"""Control for lore_names.py: the cult and myth names are replaced by random Linear B words of the same lengths
(2,000 times), to ask whether lore names match Linear A words more than ordinary Linear B vocabulary does.
Run from the repository root after lore_names.py; adds the result to data/lore_names.json."""
import sys, json, collections, random, re, os
sys.path.insert(0,"analysis/co"); import lore_names as L, aegean
O={o["id"]:o for o in json.load(open("data/objects.json"))}
words=collections.defaultdict(lambda: dict(admin=0,other=0))
for d in aegean.load("lineara"):
    adm=O.get(d.id,{}).get("group","")=="Administrative clay"
    for w in d.words:
        s=tuple(L.norm(x) for x in w.signs)
        if len(s)>=2 and all(re.fullmatch(r"[a-z]+\d?",x) for x in s): words[s]["admin" if adm else "other"]+=1
lore=[tuple(x.partition(":")[0].split("-")) for x in L.CULT+L.MYTH]
LB=collections.defaultdict(set)
for d in aegean.load("damos"):
    for t in d.tokens:
        if t.kind.value=="word" and "-" in t.text and re.fullmatch(r"[a-z0-9-]+",t.text):
            w=tuple(t.text.split("-")); LB[len(w)].add(w)
loreset=set(lore)
for k in LB: LB[k]=sorted(LB[k]-loreset)
def count(names):
    hit=set(); strict=set(); oth=set()
    for w in words:
        for n in names:
            m=L.match(w,n)
            if m:
                hit.add(w)
                if words[w]["other"]>0: oth.add(w)
                if (m=="same" and len(w)>=3) or (m!="same" and len(n)>=3): strict.add(w)
    return len(hit),len(oth),len(strict)
obs=count(lore); rng=random.Random(3); N=2000; nl=[]
for i in range(N):
    nl.append(count([rng.choice(LB[len(n)] or LB[3]) for n in lore]))
res={}
for j,k in enumerate(("all","on_non_administrative","strict_3plus")):
    v=[x[j] for x in nl]; res[k]=dict(observed=obs[j], random_linear_b_words_mean=round(sum(v)/N,2), p=round((sum(x>=obs[j] for x in v)+1)/(N+1),4))
print(res)
o=json.load(open("data/lore_names.json")); o["control_random_linear_b_words"]=dict(note="lore names replaced by random Linear B words of the same lengths (2,000 times): asks whether cult and myth names match more than ordinary Linear B vocabulary does", **res)
json.dump(o,open("data/lore_names.json","w"),indent=1,ensure_ascii=False)
