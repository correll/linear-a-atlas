"""Z147 Q5 part 3 (pre-registered in CLAUDE.md before any model run): compile the lore into score terms for the
lore-prior corpus model. Reads data/_scratch/z147_data.json, data/z147_bindings.json, data/lore_statements.json,
data/sites.json; writes data/_scratch/z147_factors.json. No model is fitted here. All weights fixed here, in log-units.
Term types:
  unary   (word, concepts, weight, source): + weight if the word's reading is in concepts
  pair    (w1, w2, kind, weight, source):  + weight if both readings are goods concepts and equal ('same_goods')
  switch  (name, state, terms): unary terms active only in that switch state
Concept domain: a word whose occurrences are all in one register may only take that register's concepts (L56)."""
import os, re, json, math, itertools, collections
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
D = json.load(open(ROOT + os.environ.get("Z147_DATA", "/data/_scratch/z147_data.json")))
B = json.load(open(ROOT + "/data/z147_bindings.json"))
LS = json.load(open(ROOT + "/data/lore_statements.json")); CON = LS["concepts"]
SITES = {s["site"]: (s["lat"], s["lon"]) for s in json.load(open(ROOT + "/data/sites.json")) if s.get("lat") is not None}
ACC, REL = CON["accounts"], CON["religious"]
GOODS = [c for c in ACC if c.startswith("food:")] + ["animal", "cloth/wool", "vessel", "metal", "aromatic"]
PARTY = ["person", "official", "workers", "place", "townsfolk"]
TX = ["received", "delivered", "allotted", "owed", "of which", "contributed", "total", "assessment", "balance"]
W = sorted(D["types_info"]); OCC = collections.defaultdict(list)
for o in D["occ"]: OCC[o["w"]].append(o)
# ---- domains (L56: two registers only)
domain = {}
for w in W:
    regs = {o["reg"] for o in OCC[w]}
    domain[w] = (ACC if "admin" in regs else []) + (REL if "relig" in regs else [])
unary, pair, switches = [], [], collections.defaultdict(list)
# ---- T1 units (weight 1 per bound word; held out whole in T1)
DU = {u["unit"]: u for u in D["units"]}
for u in B["units"]:
    for w, S in DU[u["unit"]]["bound"].items():
        unary.append(dict(w=w, concepts=S, weight=1.0, source=u["unit"], statements=u["statements"], t1=True))
# ---- G02: personal names local, offices and transaction terms travel (0.5)
for w in W:
    ns = len([s for s in D["types_info"][w]["sites"] if s])
    if ns >= 2:
        unary.append(dict(w=w, concepts=["official"] + TX, weight=0.5, source="G02 travels", statements=["G02"], t1=False))
    else:
        unary.append(dict(w=w, concepts=["person", "place", "townsfolk"], weight=0.5, source="G02 local", statements=["G02"], t1=False))
# ---- G01/G04: a place name read in several sites should be near them: -0.5 per 50 km of the largest distance (cap 1.5),
#      expressed as a bonus for 'place' only when the sites are close (within 50 km) or single-site
def km(a, b):
    (la1, lo1), (la2, lo2) = SITES[a], SITES[b]
    x = math.radians(lo2 - lo1) * math.cos(math.radians((la1 + la2) / 2)); y = math.radians(la2 - la1)
    return 6371 * math.hypot(x, y)
for w in W:
    ss = [s for s in D["types_info"][w]["sites"] if s in SITES]
    if len(ss) >= 2:
        dmax = max(km(a, b) for a, b in itertools.combinations(ss, 2))
        pen = min(1.5, 0.5 * dmax / 50)
        if pen > 0: unary.append(dict(w=w, concepts=[c for c in domain[w] if c not in ("place", "origin:place")], weight=pen,
                                      source="G01/G04 distance", statements=["G01", "G04"], t1=False, dmax_km=round(dmax)))
# ---- G03: the word right after a dedication verb (root I-*301) is the dedicating party or place (0.5)
for w in W:
    if any(o["pos"] > 0 for o in OCC[w]): pass
for d, ws in itertools.groupby(sorted(D["occ"], key=lambda o: (o["doc"], o["pos"])), key=lambda o: o["doc"]):
    ws = list(ws)
    for a, b in zip(ws, ws[1:]):
        if "I-*301" in a["w"] and b["w"] in OCC:
            unary.append(dict(w=b["w"], concepts=["offerer", "origin:place", "origin:sanctuary"], weight=0.5, source="G03 after verb",
                              statements=["G03", "L50"], t1=False, doc=d))
# ---- L47: heading words on Haghia Triada tablets are headings or transaction terms (0.5)
for w in W:
    O = [o for o in OCC[w] if o["cls"] == "tablet" and o["site"] == "Haghia Triada"]
    if O and sum(o["slot"] == "heading" for o in O) / len(O) >= 0.5:
        unary.append(dict(w=w, concepts=TX, weight=0.5, source="L47 heading", statements=["L47"], t1=False))
# ---- L15: same scribe -> same goods (pair, 0.5), for word pairs that both stand before goods signs under one scribe
by_scr = collections.defaultdict(set)
for o in D["occ"]:
    if o["scribe"] and o["fam"] != "none": by_scr[o["scribe"]].add(o["w"])
for s, ws in by_scr.items():
    for a, b in itertools.combinations(sorted(ws), 2):
        pair.append(dict(w1=a, w2=b, kind="same_goods", weight=0.5, source="L15 scribe", scribe=s))
# L36 (roundel seals) needs seal impressions per roundel, which data/objects.json does not hold: not compiled (reported).
# ---- switches
for w in W:
    if "offering:human" in domain[w]:
        switches["human_sacrifice:off"].append(dict(w=w, concepts=[c for c in domain[w] if c != "offering:human"], weight=50.0, source="L12 off (forbidden)"))
        switches["human_sacrifice:on"].append(dict(w=w, concepts=[c for c in domain[w] if c != "offering:human"], weight=math.log(10), source="L12 on (prior 0.10)"))
    if "deity:female" in domain[w]:
        switches["dominant_goddess:on"].append(dict(w=w, concepts=["deity:female"], weight=0.5, source="L13 on"))
ENTRY = {w for w in W if any(o["slot"] == "entry" and o["cls"] == "tablet" for o in OCC[w])}
for w in sorted(ENTRY):
    switches["palace_central:on"].append(dict(w=w, concepts=["place"], weight=0.5, source="L14 centralisation on"))
    switches["palace_central:off"].append(dict(w=w, concepts=["person", "townsfolk"], weight=0.5, source="L14 centralisation off"))
for w in W:
    if "received" in domain[w]:
        switches["palace_purpose:redistribution"].append(dict(w=w, concepts=["allotted", "delivered"], weight=0.5, source="L14 purpose: redistribution"))
        switches["palace_purpose:mobilisation"].append(dict(w=w, concepts=["contributed", "received"], weight=0.5, source="L14 purpose: mobilisation"))
# L35 quantity direction: heading/transaction-slot words on documents whose entries are mostly 10+ vs mostly under 10
doc_big = collections.defaultdict(list)
for o in D["occ"]:
    if o["slot"] == "entry": doc_big[o["doc"]].append(o["nb"] in ("10-99", "100+"))
for o in D["occ"]:
    if o["slot"] == "heading" and doc_big.get(o["doc"]):
        big = sum(doc_big[o["doc"]]) / len(doc_big[o["doc"]]) >= 0.5
        switches["quantity_direction:on"].append(dict(w=o["w"], concepts=["contributed", "received"] if big else ["allotted", "delivered"],
                                                      weight=0.5, source="L35 on", doc=o["doc"]))
# ---- Linear-B-based statements (off by default; switch lb:on)
for w in W:
    if all(o["cls"] == "tablet" and o["fam"] == "food" for o in OCC[w] if o["slot"] == "entry") and any(o["slot"] == "entry" and o["fam"] == "food" for o in OCC[w]):
        switches["lb:on"].append(dict(w=w, concepts=["place"], weight=0.5, source="L48 grain-tablet entries are places"))
for w in ["PA-I-TO", "SE-TO-I-JA", "SU-KI-RI-TA", "DI-KI-TE"]:
    if w in OCC: switches["lb:on"].append(dict(w=w, concepts=["place", "origin:place"], weight=1.0, source="L52 shared place name"))
WS = set(W)
for w in W:   # L53 affixes: X-TE/X-TI, I-X, X-JA share the stem's reading kind (pair same reading, 0.5)
    for stem in ([w[:-3]] if re.search(r"-(TE|TI)$", w) else []) + ([w[2:]] if w.startswith("I-") else []) + ([w[:-3]] if w.endswith("-JA") else []):
        if stem in WS: switches["lb:on"].append(dict(w1=w, w2=stem, kind="same_reading", weight=0.5, source="L53 affix pair"))
out = dict(weights_fixed="before any model run", domain=domain, unary=unary, pair=pair, switches=switches,
           defaults={"human_sacrifice": "off", "dominant_goddess": "off", "palace_central": "neither", "palace_purpose": "neither",
                     "quantity_direction": "off", "lb": "off"},
           not_compiled={"L36": "seal impressions per roundel not in our data", "L33": "acts on goods signs, not words",
                         "U10": "no recurring word stands before wool signs"},
           counts=dict(unary=len(unary), unary_t1=sum(u["t1"] for u in unary), pair=len(pair),
                       switches={k: len(v) for k, v in switches.items()}))
json.dump(out, open(ROOT + os.environ.get("Z147_FACTORS", "/data/_scratch/z147_factors.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(out["counts"], indent=1)); print(collections.Counter(u["source"] for u in unary))
