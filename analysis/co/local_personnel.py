"""Plan P14 I7: are people managed where they are listed? A personal name found on two or more documents of one site
should more often have all its documents in one findspot (room/deposit) than if findspots were shuffled among the
documents (10,000 shuffles, keeping each findspot's document count). Linear B gate: persons of the wide key at Pylos and
Knossos (findspot = room from DAMOS). Linear A: Haghia Triada documents with room-level findspots; 'names' = words the
evidence store labels name/person at 0.8+, tablets only (TABLETS=1; sealings are concentrated in Portico 11 / Room 13) (data/evidence.json), found on 2+ HT documents with findspots.
Statistic: share of such names whose documents all share one findspot. Writes data/local_personnel.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD as G0
import lb_gold_series as S
import aegean
from corpus_corrections import load_lineara
GOLD = {**S.SERIES_GOLD, **G0}; N = int(_os.environ.get("NPERM", 10000)); rng = random.Random(23)
def room(f):
    if not f: return None
    m = re.match(r"(PY|KN),?\s*([^—\-]+)", f); return m.group(2).strip().rstrip(",") if m else None
def test(doc_room, names_docs):
    docs = sorted(doc_room); R = [doc_room[d] for d in docs]; idx = {d: i for i, d in enumerate(docs)}
    items = [[idx[d] for d in ds] for ds in names_docs.values()]
    stat = lambda R: sum(len({R[i] for i in it}) == 1 for it in items) / len(items)
    obs = stat(R); ge = 0; tot = 0
    for _ in range(N):
        rng.shuffle(R); s = stat(R); tot += s; ge += s >= obs
    return dict(names=len(items), documents=len(docs), observed=round(obs, 3), null_mean=round(tot / N, 3), p=round((ge + 1) / (N + 1), 4))
out = {}
for site in ("PY", "KN"):
    dr = {}; nd = collections.defaultdict(set)
    for d in aegean.load("damos"):
        if not d.id.startswith(site + " "): continue
        r = room(getattr(d.meta, "findspot", None))
        if not r: continue
        dr[d.id] = r
        for t in d.tokens:
            if t.kind.value == "word" and GOLD.get(t.text) == "person": nd[t.text].add(d.id)
    nd = {w: v for w, v in nd.items() if len(v) >= 2}
    out[site] = test(dr, nd)
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
names = {w for w, r in L.items() if r.get("label") in ("name", "person") and r.get("label_p", 0) >= 0.8}
place = lambda f: "Villa magazines" if f.startswith("Villa") else "Casa" if f.startswith("Casa") else f
dr = {}; nd = collections.defaultdict(set)
for d in load_lineara():
    f = O.get(d.id, {}).get("findspot")
    if not f or O[d.id].get("site") != "Haghia Triada": continue
    if _os.environ.get("TABLETS", "1") == "1" and O[d.id].get("object") != "Tablet": continue   # tablets only (sealings sit in Portico 11 / Room 13)
    dr[d.id] = place(f)
    for t in d.tokens:
        if t.kind.value == "word" and t.text in names: nd[t.text].add(d.id)
nd = {w: v for w, v in nd.items() if len(v) >= 2}
out["HT"] = test(dr, nd) if nd else dict(names=0)
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/local_personnel.json", "w"), indent=1)
