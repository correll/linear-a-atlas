"""Z373 (key data/z373_key.json): do the recurring words of the offering formula keep one order when no role is defined by its place? Z235 counted
the word after the opening word as a role ('place'), which cannot be out of order. Here only the five word families, told by their signs, read
from data/objects.json. Writes data/z373_result.json. 'dry': numbers of texts only."""
import os, sys, re, json, itertools, random, collections
ROOT = os.environ["ATLAS_ROOT"]; ONLY_SIZES = "dry" in sys.argv[1:]
FAM = [("opener", r"(?=.*\*301)(.*TA-I|TA-NA-I|A-NA-TI)"), ("sasara", r"SA-SA-(RA|\*802)|^JA-SA-SA$"), ("unakana", r"U-NA-(.*-)?KA"), ("ipinama", r"^I-PI-NA-M|^I-PI$"), ("sirute", r"^SI-RU")]   # the families of Z235, by their signs
def fam(w): return next((k for k, p in FAM if re.search(p, w)), None)
T = {}
for o in json.load(open(ROOT + "/data/objects.json")):
    if o.get("group") == "Administrative clay": continue
    s = [(w, fam(w)) for w in (o.get("words") or "").split()]; s = [(w, f) for w, f in s if f]
    if len({f for _, f in s}) >= 2: T[o["id"]] = s
pairs = {i: [(a[1], b[1]) for a, b in itertools.combinations(s, 2) if a[1] != b[1]] for i, s in T.items()}; G = {i: re.match(r"[A-Z]+", i.replace(" ", "")).group(0) for i in T}
if ONLY_SIZES: print("texts with two or more families", len(T), "| pairs", sum(map(len, pairs.values())), "| sites", collections.Counter(re.match(r"[A-Z]{2,3}?(?=[A-Z]?Z|\d| )", i).group(0) if re.match(r"[A-Z]{2,3}?(?=[A-Z]?Z|\d| )", i) else i for i in T), "| families", collections.Counter(f for s in T.values() for _, f in s)); print(sorted({(f, w) for s in T.values() for w, f in s})); sys.exit()
N = [k for k, _ in FAM]; ORD = [dict(zip(p, range(5))) for p in itertools.permutations(N)]
def best(P):
    c = collections.Counter(P); return min((sum(n for (a, b), n in c.items() if o[a] > o[b]), tuple(sorted(o, key=o.get))) for o in ORD)
obs, order = best([p for v in pairs.values() for p in v]); fixed = {k: i for i, k in enumerate(N)}; obs_fixed = sum(fixed[a] > fixed[b] for v in pairs.values() for a, b in v); R = random.Random(373); nb, nf = [], []
for _ in range(10000):
    P = []
    for i, s in T.items(): q = [f for _, f in s]; R.shuffle(q); P += [(a, b) for a, b in itertools.combinations(q, 2) if a != b]
    nb.append(best(P)[0]); nf.append(sum(fixed[a] > fixed[b] for a, b in P))
out = dict(test="Z373", texts=len(T), pairs=sum(map(len, pairs.values())), inversions=obs_fixed, inversions_best_order=obs, best_order=list(order), shuffled_mean=round(sum(nf) / 1e4, 2), shuffled_best_mean=round(sum(nb) / 1e4, 2), p=round((sum(x <= obs for x in nb) + 1) / 10001, 5), with_inversion=[i for i, v in pairs.items() if any(fixed[a] > fixed[b] for a, b in v)], list={i: [w for w, _ in s] for i, s in sorted(T.items())})
out["verdict"] = "ONE ORDER" if obs == 0 and out["p"] < .01 else "MOSTLY ONE ORDER" if out["p"] < .01 else "NOT SHOWN"; out["predictions"] = dict(P1=obs == 0, P2=out["p"] < .01, P3=obs_fixed == obs)
json.dump(out, open(ROOT + "/data/z373_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
