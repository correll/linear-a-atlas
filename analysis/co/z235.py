"""Z235 (data/z235_key.json): structure of the non-accounting texts (order, register, beginnings, boundary glide)."""
import os, sys, json, collections, random, math, re
import numpy as np
from scipy.stats import fisher_exact
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
import formula_template as T
D = json.load(open(ROOT + "/data/_scratch/z217_data.json"))
by = collections.defaultdict(list)
for o in D["occ"]: by[o["doc"]].append(o)
for d in by: by[d].sort(key=lambda o: o["pos"])
EXTRA = {"KNZc6", "KNZc7", "SKOZc1", "PEZc4", "HTZd155", "HTZd157+156", "ZAZg35"}
NONACC = sorted(d for d in by if by[d][0]["reg"] == "relig" or d in EXTRA)
FORM = set(T.INS); OTHER = [d for d in NONACC if d not in FORM]
rng = random.Random(235); res = dict(n_nonaccounting=len(NONACC), n_formula=len(FORM), n_other=len(OTHER), other_texts={d: [o["w"] for o in by[d]] for d in OTHER})
sg = lambda w: w.split("-")
# P1 order
def role(w):
    if "*301" in w and ("TA-I" in w or w.startswith("TA-NA-I") or w.startswith("A-NA-TI")): return 0
    if re.search(r"SA-SA-RA|SA-SA-\*802", w) or w in ("JA-SA-SA", "JA-SA-SA-RA", "A-SA-SA-RA"): return 2
    if re.search(r"U-NA-.*KA", w) or w.startswith("U-NA-KA"): return 3
    if w.startswith("I-PI-NA-M") or w == "I-PI": return 4
    if w.startswith("SI-RU"): return 5
    return None
def inversions(seq): return sum(1 for i in range(len(seq)) for j in range(i + 1, len(seq)) if seq[i] > seq[j])
texts = []
for d in FORM:
    ws = [o["w"] for o in by[d]]; seq = []
    for i, w in enumerate(ws):
        r = 1 if T.ROLES0.get((d, i)) == "PLACE" else role(w)
        if r is not None: seq.append(r)
    if len(seq) >= 2: texts.append((d, seq))
obs = sum(inversions(s) for _, s in texts); null = []
for _ in range(10000): null.append(sum(inversions(rng.sample(s, len(s))) for _, s in texts))
res["P1"] = dict(texts=len(texts), inversions=obs, with_inversion=[d for d, s in texts if inversions(s)], null_mean=float(np.mean(null)), p=float(np.mean([x <= obs for x in null])))
res["P1"]["holds"] = obs == 0 and res["P1"]["p"] < 0.01
# P2 register classifier
def toks(docs): return [o["w"] for d in docs for o in by[d]]
F = toks(FORM); A = [o["w"] for o in D["occ"] if o["reg"] == "admin" and o["doc"] not in EXTRA]; O = toks(OTHER)
def fit(pos, neg):
    m = {}
    for lab, ws in (("F", pos), ("A", neg)):
        c1 = collections.Counter(sg(w)[0] for w in ws); c2 = collections.Counter(sg(w)[-1] for w in ws)
        m[lab] = (c1, c2, len(ws))
    return m
def isF(m, w):
    s = 0
    for lab, sgn in (("F", 1), ("A", -1)):
        c1, c2, n = m[lab]; s += sgn * (math.log((c1[sg(w)[0]] + 1) / (n + 300)) + math.log((c2[sg(w)[-1]] + 1) / (n + 300)))   # code fix: equal class priors (the size prior made the sanity check fail, 0.008)
    return s > 0
rng.shuffle(A); Atr, Ate = A[: len(A) // 2], A[len(A) // 2:]
# held-out formula words, 5-fold
Fs = F[:]; rng.shuffle(Fs); hit = 0
for k in range(5):
    te = Fs[k::5]; tr = [w for i, w in enumerate(Fs) if i % 5 != k]; m = fit(tr, Atr); hit += sum(isF(m, w) for w in te)
m = fit(F, Atr); oF = float(np.mean([isF(m, w) for w in O]))
nullF = [float(np.mean([isF(m, w) for w in rng.sample(Ate, len(O))])) for _ in range(10000)]
res["P2"] = dict(heldout_formula_as_formula=round(hit / len(F), 3), other_words=len(O), other_as_formula=round(oF, 3), account_as_formula_mean=round(float(np.mean(nullF)), 3), p=float(np.mean([x >= oF for x in nullF])),
                 per_text={d: f"{sum(isF(m, o['w']) for o in by[d])}/{len(by[d])}" for d in OTHER if len(by[d]) >= 2})
res["P2"]["holds"] = res["P2"]["p"] < 0.05 and res["P2"]["heldout_formula_as_formula"] > 0.7
# P3 detachable beginnings
vocab = {o["w"] for o in D["occ"]}
regs = collections.defaultdict(set)
for o in D["occ"]: regs[o["w"]].add("N" if o["doc"] in NONACC else "A")
cand = [w for w in vocab if len(sg(w)) >= 3 and sg(w)[0] in ("A", "JA", "I", "U")]
rows = [(w, len(sg(w)), "N" in regs[w], "-".join(sg(w)[1:]) in vocab) for w in cand]
def stat(rr): 
    n = [r for r in rr if r[2]]; a = [r for r in rr if not r[2]]
    return np.mean([r[3] for r in n]) - np.mean([r[3] for r in a])
obs3 = stat(rows); strata = collections.defaultdict(list)
for r in rows: strata[min(r[1], 5)].append(r)
null3 = []
for _ in range(10000):
    rr = []
    for k, xs in strata.items():
        labs = [x[2] for x in xs]; rng.shuffle(labs); rr += [(x[0], x[1], l, x[3]) for x, l in zip(xs, labs)]
    null3.append(stat(rr))
nN = [r for r in rows if r[2]]; nA = [r for r in rows if not r[2]]
res["P3"] = dict(nonacc=f"{sum(r[3] for r in nN)}/{len(nN)}", accounts=f"{sum(r[3] for r in nA)}/{len(nA)}", diff=round(float(obs3), 3), p=float(np.mean([x >= obs3 for x in null3])),
                 nonacc_detachable=sorted(r[0] for r in nN if r[3]))
res["P3"]["holds"] = res["P3"]["p"] < 0.05
# P4 glide
def vowel(s): 
    s = s.rstrip("₂₃"); return s[-1] if s and s[-1] in "AEIOU" else None
tab = collections.Counter(); ex = collections.defaultdict(list); start = collections.Counter()
for d in NONACC:
    ws = [o["w"] for o in by[d]]
    for i, w in enumerate(ws):
        f = sg(w)[0]
        if f not in ("A", "JA") or len(sg(w)) < 2: continue
        if i == 0: start[f] += 1; continue
        v = vowel(sg(ws[i - 1])[-1])
        if v is None: continue
        front = v in "IE"; tab[(f, front)] += 1; ex[(f, front)].append(f"{d}: {ws[i-1]} {w}")
t = [[tab[("JA", True)], tab[("JA", False)]], [tab[("A", True)], tab[("A", False)]]]
res["P4"] = dict(table={"JA after I/E": t[0][0], "JA after A/O/U": t[0][1], "A after I/E": t[1][0], "A after A/O/U": t[1][1]}, p=float(fisher_exact(t, alternative="greater")[1]),
                 at_text_start=dict(start), examples={f"{k[0]}-{'front' if k[1] else 'back'}": v for k, v in ex.items()})
res["P4"]["holds"] = res["P4"]["p"] < 0.05
json.dump(res, open(ROOT + "/data/z235_result.json", "w"), indent=1, ensure_ascii=False, default=lambda x: bool(x) if isinstance(x, np.bool_) else float(x))
for k in ("P1", "P2", "P3", "P4"): print(k, json.dumps(res[k], ensure_ascii=False, default=float)[:900])
