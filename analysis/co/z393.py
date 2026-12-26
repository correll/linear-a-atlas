"""Z393 (data/z393_key.json): Z388 with a graded, syllable-by-syllable likeness in place of consonant skeletons (tuned on
Linear B only): do the words written over vessels on HT 31 lie nearer to the vessel names of a known language than to its
other words? Writes data/z393_result.json."""
import sys,os,re,random,collections,json,unicodedata
import numpy as np
ROOT=os.environ['ATLAS_ROOT']; sys.path[:0]=[ROOT+'/analysis/co',ROOT+'/analysis/net']; import z388 as z
from lbspell import lbspell
import language_hyp as LH
def rom_entries():
    O={}
    G=[]
    GR={"α":"a","β":"b","γ":"g","δ":"d","ε":"e","ζ":"z","η":"e","θ":"th","ι":"i","κ":"k","λ":"l","μ":"m","ν":"n","ξ":"ks","ο":"o","π":"p","ρ":"r","σ":"s","ς":"s","τ":"t","υ":"u","φ":"ph","χ":"kh","ψ":"ps","ω":"o"}
    for l in open(z.LEX+"/kaikki/grc_slim.jsonl"):
        x=json.loads(l)
        if x["pos"]=="noun" and x["g"]: G.append(("".join(GR.get(c,"") for c in unicodedata.normalize("NFD",x["w"].lower())),x["g"]))
    O["Greek"]=G
    for k in z.E:
        if k!="Greek": O[k]=[(w,g) for w,_,g in z.E[k]]
    return O
C={"D":"T","Q":"K","Z":"S"}
def syl(t): 
    o=[]
    for s in t:
        s=s.upper().translate(str.maketrans("","","₂₃23"))
        o.append((C.get(s[:-1],s[:-1]),s[-1]))
    return o
def cost(a,b): 
    vv=0 if a[1]==b[1] else .15 if {a[1],b[1]} in ({"E","I"},{"O","U"}) else .3
    return vv+(0 if a[0]==b[0] else .7)
def dist(a,b):
    D=np.zeros((len(a)+1,len(b)+1)); D[:,0]=np.arange(len(a)+1)*.8; D[0,:]=np.arange(len(b)+1)*.8
    for i in range(1,len(a)+1):
        for j in range(1,len(b)+1):
            last=.4 if j==len(b) else .8
            D[i,j]=min(D[i-1,j-1]+cost(a[i-1],b[j-1]),D[i-1,j]+.8,D[i,j-1]+last)
    return D[-1,-1]/max(len(a),len(b))
O=rom_entries(); R={}
for k,L in O.items():
    seen={}
    for w,g in L:
        t=lbspell(w.split("&&")[0])
        if len(t)>=2: seen.setdefault(tuple(t),[]).append((w,g))
    R[k]=[(syl(t),any(z.VES.search(g) for _,g in v),v) for t,v in seen.items()]
def dm(words,k): return np.array([[dist(syl(w.split("-")),e[0]) for e in R[k]] for w in words])
def test(D, v, rows, rng, nd):
    d = D[rows]; o = d[:, v].min(1).mean(); n = int(v.sum()); w = np.array([d[:, rng.choice(d.shape[1], n, replace=False)].min(1).mean() for _ in range(nd)])
    return dict(obs=round(float(o), 3), exp=round(float(w.mean()), 3), p=round(float((1 + (w <= o + 1e-12).sum()) / (nd + 1)), 4))
if __name__ == "__main__":
    rng = np.random.default_rng(393); r = random.Random(393); res = {"test": "Z393", "vessel_words": {}, "known_answer": {}, "power_five_words": {}}; ALL = list(range(len(z.LB))); d5 = [r.sample(ALL, 5) for _ in range(200)]
    for k in R:
        v = np.array([e[1] for e in R[k]]); res["vessel_words"][k] = [int(v.sum()), len(v)]; D = dm(z.LB, k); res["known_answer"][k] = test(D, v, ALL, rng, 5000); res["power_five_words"][k] = float(np.mean([test(D, v, q, rng, 200)["p"] < .05 for q in d5]))
    w = max(p for k, p in res["power_five_words"].items() if k != "Greek"); g = res["power_five_words"]["Greek"]
    res["gate"] = dict(greek=g, worst_wrong=w, verdict="PASS" if g >= .5 and w <= .2 and res["known_answer"]["Greek"]["p"] < .01 else "FAIL"); print(res, flush=True)
    for nm, W in (("linear_a_HT31", z.LA), ("linear_a_with_DA-RO-PA", z.LA6)):
        res[nm] = {}
        for k in R:
            v = np.array([e[1] for e in R[k]]); D = dm(W, k); t = test(D, v, list(range(len(W))), rng, 10000); iv = np.flatnonzero(v)
            t["nearest"] = {W[i]: [round(float(D[i, iv].min()), 2)] + [a + ": " + b[:45] for a, b in R[k][iv[D[i, iv].argmin()]][2] if z.VES.search(b)][:2] for i in range(len(W))}; res[nm][k] = t; print(nm, k, t, flush=True)
        res[nm + "_supported"] = [k for k in R if res[nm][k]["p"] < .05 / len(R)]
    json.dump(res, open(ROOT + "/data/z393_result.json", "w"), indent=1, ensure_ascii=False)
