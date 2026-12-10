"""Plan P9 R1: do the Linear A words that recur at Knossos (finding 'namecribs') come from particular parts of Crete?
Site mix of the matched words (Knossos, all rules) against random sets of the same number of Linear A name-class words
of 3+ signs (evidence store, name/person/place at 50%+), NPERM draws. Region: central (Haghia Triada, Phaistos,
Knossos, Kommos and the Mesara and north-central sites), east, west, as in data/objects.json 'region' where given.
Writes data/shared_names_sites.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections
import numpy as np, aegean
NPERM = int(_os.environ.get("NPERM", 10000)); rng = random.Random(53)
N = json.load(open(ROOT + "/data/name_cribs.json")); L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
M = sorted({p[0] for k, v in N.items() if k.startswith("KN |") for p in v["pairs"]})
SY = re.compile(r"^([A-Z]*?)([AEIOU])$")
sites = collections.defaultdict(set)
for d in aegean.load("lineara"):
    for t in d.tokens:
        if t.kind.value == "word": sites[t.text.replace("₂", "2").replace("₃", "3")].add(O.get(d.id, {}).get("site") or d.meta.site)
pool = [w for w, x in L.items() if x.get("label") in ("name", "person", "place") and x.get("label_p", 0) >= .5 and w.count("-") >= 2]
CENTRAL = {"Haghia Triada", "Phaistos", "Knossos", "Kommos", "Tylissos", "Archanes", "Arkhalkhori", "Iouktas", "Kamilari", "Apodoulou", "Gournia"}
def share(ws, f):
    s = [x for w in ws for x in sites.get(w.replace("₂", "2").replace("₃", "3"), set())]
    return sum(f(x) for x in s) / max(1, len(s))
res = {}
for name, f in (("Haghia Triada", lambda x: x == "Haghia Triada"), ("central Crete", lambda x: x in CENTRAL), ("east (Zakros, Palaikastro, Petras, Malia...)", lambda x: x not in CENTRAL and x not in ("Khania",)), ("Khania", lambda x: x == "Khania")):
    obs = share(M, f); null = np.array([share(rng.sample(pool, len(M)), f) for _ in range(NPERM)])
    res[name] = dict(matched=round(obs, 3), names_mean=round(float(null.mean()), 3), p_high=round(float(((null >= obs).sum() + 1) / (NPERM + 1)), 4), p_low=round(float(((null <= obs).sum() + 1) / (NPERM + 1)), 4))
res["matched_words"] = {w: sorted(sites.get(w.replace("₂", "2").replace("₃", "3"), set())) for w in M}
print(json.dumps(res, ensure_ascii=False, indent=0))
json.dump(res, open(ROOT + "/data/shared_names_sites.json", "w"), indent=1, ensure_ascii=False)
