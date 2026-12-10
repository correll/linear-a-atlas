"""Plan P21 O2: did Minoan scribes work in more than one room? Share of hands (2+ documents with a findspot) whose
documents lie in 2+ findspots. Haghia Triada TABLETS only by default (TABLETS=0 adds the Portico nodules) (Villa magazines, Casa rooms 7 and 9, Casa del Lebete, Portico)
vs Linear B hands at Pylos and Knossos (room findspots), matched to Haghia Triada in number of hands and documents per
hand (1,000 draws). Writes data/hand_mobility.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
import aegean
rng = random.Random(71)
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
ht = collections.defaultdict(list)
for d in load_lineara():
    o = O.get(d.id, {})
    if o.get("site") == "Haghia Triada" and o.get("scribe") and o.get("findspot") and (o.get("object") == "Tablet" or _os.environ.get("TABLETS") == "0"): ht[str(o["scribe"])].append("Villa magazines" if o["findspot"].startswith("Villa") else o["findspot"])
ht = {h: r for h, r in ht.items() if len(r) >= 2}; sizes = sorted(len(r) for r in ht.values())
mob = lambda g: sum(len(set(r)) >= 2 for r in g.values()) / len(g)
out = dict(haghia_triada=dict(hands=len(ht), mobile_share=round(mob(ht), 3), rooms_per_hand={h: dict(collections.Counter(r)) for h, r in ht.items()}))
def room(f):
    m = re.match(r"(PY|KN),?\s*([^—\-]+)", f or ""); return m.group(2).strip().rstrip(",") if m else None
for site in ("PY", "KN"):
    lb = collections.defaultdict(list)
    for d in aegean.load("damos"):
        if d.id.startswith(site + " ") and getattr(d.meta, "scribe", None):
            r = room(getattr(d.meta, "findspot", None))
            if r: lb[str(d.meta.scribe)].append(r)
    hands = [h for h, r in lb.items() if len(r) >= 2]; vals = []
    for _ in range(1000):
        pick = rng.sample(hands, min(len(sizes), len(hands))); g = {}
        for h, n in zip(pick, sizes):
            r = lb[h][:]; rng.shuffle(r); g[h] = r[:max(2, min(n, len(r)))]
        vals.append(mob(g))
    vals.sort(); out[site] = dict(hands_available=len(hands), matched_mean=round(sum(vals) / len(vals), 3), interval_95=[round(vals[25], 3), round(vals[974], 3)], share_below_HT=round(sum(v < mob(ht) for v in vals) / len(vals), 3))
print(json.dumps({k: (v if k != "haghia_triada" else {kk: vv for kk, vv in v.items() if kk != "rooms_per_hand"}) for k, v in out.items()}, indent=1))
json.dump(out, open(ROOT + "/data/hand_mobility.json", "w"), indent=1)
