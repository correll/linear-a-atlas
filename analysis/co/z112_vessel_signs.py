"""Z112 (pre-registered 20:1xZ, lore v4 stream 2): do vessel signs for liquids sit on documents with VIN/OLE more than
other vessel signs? Shape names from Younger 2024 (local copy; facts only). Liquid = cups, buckets, basin, ewer, jugs,
pithoid jar, pithos, rhyton (*400-*407, *412-*416, *418); other = tripods (*408-*411) and basket (*417).
Statistic: share of liquid-sign documents with VIN or OLE minus that share for other-sign documents; null: class labels
permuted over vessel sign types (exact enumeration). Writes data/z112_vessel_signs.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, itertools, aegean
NAMES = {"*400": "handleless cup", "*401": "two-handled cup", "*402": "straight-sided handleless cup", "*403": "chalice", "*404": "one-handled cup",
         "*405": "two-handled bucket", "*406": "lidded bucket", "*407": "lekane or basin", "*408": "tripod", "*409": "handleless tripod", "*410": "tripod",
         "*411": "tripod (strap handles)", "*412": "ewer", "*413": "ovoid jug", "*414": "squat jug", "*415": "pithoid jar", "*416": "pithos", "*417": "wicker basket", "*418": "bull-head rhyton"}
LIQ = {s for s in NAMES if s not in ("*408", "*409", "*410", "*411", "*417")}
docs = collections.defaultdict(set); liq = {}
for d in aegean.load("lineara"):
    toks = [t.text for t in d.tokens]
    vin = any(re.match(r"(VIN|OLE)", x) or re.search(r"(^|[-+])(VIN|OLE)", x) for x in toks)
    for x in toks:
        m = re.match(r"\*(4\d\d)", x)
        if m and "*" + m.group(1) in NAMES: docs["*" + m.group(1)].add(d.id); liq[d.id] = vin
S = sorted(docs)
def stat(L):
    a = {i for s in S if s in L for i in docs[s]}; b = {i for s in S if s not in L for i in docs[s]} - a
    if not a or not b: return None
    return sum(liq[i] for i in a) / len(a) - sum(liq[i] for i in b) / len(b)
obs = stat(LIQ & set(S)); k = len(LIQ & set(S)); null = [x for c in itertools.combinations(S, k) if (x := stat(set(c))) is not None]
p = (1 + sum(x >= obs for x in null)) / (1 + len(null))
out = dict(signs={s: dict(name=NAMES[s], documents=len(docs[s]), with_VIN_OLE=sum(liq[i] for i in docs[s])) for s in S}, liquid_signs=sorted(LIQ & set(S)),
           diff=round(obs, 3), null_mean=round(sum(null) / len(null), 3), combinations=len(null), p=round(p, 4))
json.dump(out, open(ROOT + "/data/z112_vessel_signs.json", "w"), indent=1); print(json.dumps(out, indent=1))
