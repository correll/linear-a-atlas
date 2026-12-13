"""Z248 (data/z248_key.json): word-initial I-NA- by register."""
import os, json, collections
from scipy.stats import fisher_exact
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z235.py").read(); src = src[:src.index("# P1 order")]
g = {"__name__": "z235part"}; exec(compile(src, "z235_part", "exec"), g)
D, NONACC = g["D"], set(g["NONACC"]); sg = lambda w: w.split("-")
reg = collections.defaultdict(set); site = collections.defaultdict(set)
for o in D["occ"]: reg[o["w"]].add("N" if o["doc"] in NONACC else "A"); site[o["w"]].add(o["site"])
EX = {"I-NA-JA-PA-QA", "I-NA-JA-RE-TA"}
W = [w for w in reg if len(sg(w)) >= 3 and w not in EX]
N = [w for w in W if "N" in reg[w]]; A = [w for w in W if "N" not in reg[w]]
ina = lambda w: sg(w)[:2] == ["I", "NA"]; ii = lambda w: sg(w)[0] == "I"
t1 = [[sum(map(ina, N)), len(N) - sum(map(ina, N))], [sum(map(ina, A)), len(A) - sum(map(ina, A))]]
NI = [w for w in N if ii(w)]; AI = [w for w in A if ii(w)]
t2 = [[sum(map(ina, NI)), len(NI) - sum(map(ina, NI))], [sum(map(ina, AI)), len(AI) - sum(map(ina, AI))]]
res = dict(P1=dict(table=t1, p=float(fisher_exact(t1, alternative="greater")[1])), P2=dict(table=t2, I_share_nonacc=round(len(NI) / len(N), 3), I_share_acc=round(len(AI) / len(A), 3), p=float(fisher_exact(t2, alternative="greater")[1])),
           P3=dict(ina_words={w: [sorted(reg[w]), sorted(site[w])] for w in reg if ina(w)}, paqa_words={w: [sorted(reg[w]), sorted(site[w])] for w in reg if "PA-QA" in w}))
res["P1"]["holds"] = res["P1"]["p"] < 0.05; res["P2"]["holds"] = res["P2"]["p"] < 0.05
json.dump(res, open(ROOT + "/data/z248_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
