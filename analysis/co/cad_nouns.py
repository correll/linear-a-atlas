"""Noun headwords and glosses of the Chicago Assyrian Dictionary from the text layer at archive.org (item Assyrian_cad, open
access at ISAC). argv[1] = folder with cad_*_djvu.txt; writes cad_nouns.json there (kept outside the repository)."""
import re,glob,json,sys,collections
D=sys.argv[1]; out=[]; seen=set()
rx=re.compile(r"^\*?([a-zA-Zāēīūâêîûàèìùáéíóúšṣṭḫ§\$#’'‘^&éëïü]{3,22})(?: ([A-J]))?((?: ?\([^)]{1,160}\))?) ?,? ?(?:\(?or [^;]{1,40}\)? )?(s\.|subst\.)([^;]{0,45});(.*)$")
for f in sorted(glob.glob(D+"/cad_*_djvu.txt")):
    L=[l.strip() for l in open(f,encoding="utf-8",errors="replace")]
    vol=f.split("cad_")[1].split("_djvu")[0]
    for i,l in enumerate(L):
        if not l: continue
        j=" ".join(x for x in L[i:i+5] if x)
        m=rx.match(j)
        if not m or " s." not in " "+j[:230] : continue
        if not rx.match(" ".join(x for x in L[i:i+3] if x)): continue
        g=m.group(6).strip(); g=re.split(r"; ?(?:from |[OMNSL][AB]\b|Mari|Nuzi|EA\b|lex\.|OAkk|RS\b|Bogh|syn\. list)|\. ",g)[0][:140]
        k=(m.group(1).lower(),m.group(2))
        if k in seen: continue
        seen.add(k); out.append((vol,m.group(1),m.group(2) or "",m.group(3).strip(),g))
c=collections.Counter(o[0] for o in out); print(len(out),dict(c))
json.dump(out,open(D+"/cad_nouns.json","w"),ensure_ascii=False)
V=re.compile(r"\b(cups?|vessels?|pots?|jars?|jugs?|bowls?|goblets?|pitchers?|basins?|cauldrons?|kettles?|flasks?|vases?|containers?|chalices?|ewers?|buckets?|ladles?|vats?|beakers?)\b",re.I)
v=[o for o in out if V.search(o[4])]; print(len(v)); print(" | ".join(f"{o[1]}{o[3]}={o[4][:45]}" for o in v)[:9000])
import random; random.seed(1); print(random.sample(out,25))
