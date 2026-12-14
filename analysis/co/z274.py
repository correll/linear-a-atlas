"""Z274 (data/z274_key.json): entry-slot share of Linear A -RU/-RE words vs other words."""
import os, json, re, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
SY = re.compile(r"^[A-Z]*[AEIOU]$"); SEVEN = {"A-RA-NA-RE", "A-TI-RU", "DI-DE-RU", "KA-SA-RU", "KA-TA-RE", "PA-JA-RE", "QA-QA-RU"}
occ = [o for o in json.load(open(ROOT + "/data/_scratch/z217_data.json"))["occ"] if o["reg"] == "admin"]
by = collections.defaultdict(list)
for o in occ:
    s = o["w"].split("-")
    if len(s) >= 3 and all(SY.match(x) for x in s): by[o["w"]].append(o)
isR = lambda w: w.split("-")[-1] in ("RU", "RE")
def run(types):
    val = {w: np.mean([o["slot"] == "entry" for o in by[w]]) for w in types}; R = [w for w in types if isR(w)]; O = [w for w in types if not isR(w)]
    obs = np.mean([val[w] for w in R]) - np.mean([val[w] for w in O]); v = np.array([val[w] for w in types]); rng = np.random.default_rng(274); n = len(R); c = 0
    for _ in range(10000):
        idx = rng.permutation(len(v)); c += (v[idx[:n]].mean() - v[idx[n:]].mean()) >= obs
    return dict(n_R=len(R), n_O=len(O), entry_R=round(float(np.mean([val[w] for w in R])), 3), entry_O=round(float(np.mean([val[w] for w in O])), 3), p=(c + 1) / 10001)
T = sorted(by); main = run([w for w in T if w not in SEVEN]); withseven = run(T)
site = lambda ws: dict(collections.Counter(o["site"] for w in ws for o in by[w]).most_common(4))
one = lambda ws: round(float(np.mean([o["nb"] == "1" for w in ws for o in by[w] if o["slot"] == "entry"])), 3)
R = [w for w in T if isR(w)]; O = [w for w in T if not isR(w)]
res = dict(main=main, with_seven=withseven, sites_R=site(R), sites_O=site(O), entries_with_1_R=one(R), entries_with_1_O=one(O), R_words=R, P1=dict(holds=bool(main["p"] < 0.05)))
json.dump(res, open(ROOT + "/data/z274_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
