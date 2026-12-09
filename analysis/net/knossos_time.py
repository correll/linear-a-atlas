"""Change over time at Knossos (opportunity item 2): do Minoan writing habits fade between the early Linear B deposits
(Room of the Chariot Tablets, findspot C, LM II-IIIA1; North Entrance Passage) and the later ones? Priors: Firth and
Skelton (2016) on early/middle/late Knossian hand styles; Pierini (2025) on RCT idiosyncrasies (*34, Minoan names in
-u, u-du-ru-wo); our sign34 finding. Features of a group of tablets:
  la_word_share   share of its word types also attested as Linear A words (Minoan words and names kept)
  final_u_share   share of its word types ending in a u-syllable (non-Greek name ending, Pierini)
  rare_ab_signs   per 1,000 signs, signs shared with Linear A that Linear B uses rarely (*34, a2, *18, *47, *49, *56,
                  *63, *65, *79, *82, *83, *86, pu2, ra3, ta2, twe, dwe, dwo, nwa)
Null: random sets of other findspots holding about as many tablets as the early group (+-10%), NPERM draws; p = share
of random sets with a value as high as the early group's. Writes data/knossos_time.json."""
import os, re, json, random, collections
import numpy as np
import aegean
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
NPERM = int(os.environ.get("NPERM", 10000)); rng = random.Random(41)
D = [d for d in aegean.load("damos") if d.id.startswith("KN") and d.meta.findspot]
early = lambda d: d.meta.findspot.startswith("KN, C") or "NEP" in d.meta.findspot
grp = lambda d: d.meta.findspot.split(":")[0].strip()
LA = {t.text.lower().replace("₂", "2").replace("₃", "3") for d in aegean.load("lineara") for t in d.tokens if t.kind.value == "word"}
RARE = {"*34", "a2", "*18", "*47", "*49", "*56", "*63", "*65", "*79", "*82", "*83", "*86", "pu2", "ra3", "ta2", "twe", "dwe", "dwo", "nwa"}
def W(d): return [t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?⸤⸥]", t.text)]
def feats(S):
    ty = {w for d in S for w in W(d)}; signs = [x for d in S for w in W(d) for x in w.split("-")]
    return dict(la_word_share=sum(w in LA for w in ty) / len(ty), final_u_share=sum(re.search(r"(^|-)[a-z]*u$", w) is not None for w in ty) / len(ty),
                rare_ab_signs=1000 * sum(x in RARE for x in signs) / len(signs), word_types=len(ty), tablets=len(S))
E = [d for d in D if early(d)]; obs = feats(E)
G = collections.defaultdict(list)
for d in D:
    if not early(d): G[grp(d)].append(d)
keys = sorted(G); n0 = len(E); null = collections.defaultdict(list)
for _ in range(NPERM):
    rng.shuffle(keys); S, tot = [], 0
    for k in keys:
        if tot + len(G[k]) <= n0 * 1.1: S += G[k]; tot += len(G[k])
        if tot >= n0 * 0.9: break
    if tot < n0 * 0.9: continue
    for k, v in feats(S).items(): null[k].append(v)
res = dict(early_findspots="KN C (Room of the Chariot Tablets) and NEP", draws=len(null["tablets"]), early=obs,
           later_all=feats([d for d in D if not early(d)]),
           null={k: dict(mean=round(float(np.mean(v)), 4), p95=round(float(np.percentile(v, 95)), 4), p_as_high=round(float(np.mean(np.array(v) >= obs[k])), 4))
                 for k, v in null.items() if k in ("la_word_share", "final_u_share", "rare_ab_signs")})
print(json.dumps(res, indent=0, default=float))
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/knossos_time.json", "w"), indent=1, default=float)
