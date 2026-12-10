"""P30 Z12 check (a), Linear B evidence: reference = Knossos; solve Pylos. All Pylos recurring words that are among the
Knossos top-50 labels are hidden, plus random other recurring Pylos words up to 100 hidden; the rest are filled in with
their truth (itself if a label, PERSON/PLACE from the hand key, else UNKNOWN). Scores: exact recovery of the shared
words; class recovery of hidden hand-key persons and places; share of other hidden words wrongly given a specific word.
Writes data/z12_check_lb.json (or data/_scratch with TUNE)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, random, collections, time
sys.path.insert(0, ROOT + "/analysis/co"); sys.path.insert(0, ROOT + "/analysis")
from crossword_data import load; from crossword import model, solve; from lb_gold import GOLD
U = load(); M = model(U["Knossos"])
docs = collections.defaultdict(set); uses = collections.defaultdict(list)
for w, d, f in U["Pylos"]: docs[w].add(d); uses[w].append((d, f))
rec = [w for w in docs if len(docs[w]) >= 2]
def truth(w): return w if w in M["spec"] else "PERSON" if GOLD.get(w) == "person" else "PLACE" if GOLD.get(w) == "place" else "UNKNOWN"
shared = [w for w in rec if w in M["spec"]]
LAM = float(_os.environ.get("LAM", 1)); MU = float(_os.environ.get("MU", 1)); DRAWS = int(_os.environ.get("DRAWS", 5)); SHUF = _os.environ.get("SHUF")
rng = random.Random(int(_os.environ.get("SEED", 1))); res = []
for r in range(DRAWS):
    others = [w for w in rec if w not in shared]; hid = shared + rng.sample(others, 100 - len(shared))
    TU = {w: uses[w] for w in hid}
    if SHUF:   # null: hidden words get each other's uses (document ids kept with the uses)
        perm = hid[:]; rng.shuffle(perm); TU = {w: uses[p] for w, p in zip(hid, perm)}
    fixed = {w: (truth(w), list(docs[w])) for w in rec if w not in hid}
    t0 = time.time(); S = solve(TU, fixed, M, lam=LAM, mu=MU, margins=False, prune=float(_os.environ.get('PRUNE', 8)), time_cap=float(_os.environ.get('TCAP', 60)))
    A = S["assign"]
    ex = sum(A[w]["label"] == w for w in shared); cls = [w for w in hid if truth(w) in ("PERSON", "PLACE")]
    ok_cls = sum(A[w]["label"] == truth(w) for w in cls); oth = [w for w in hid if truth(w) == "UNKNOWN"]
    false_spec = sum(A[w]["label"] in M["spec"] for w in oth)
    res.append(dict(shared=len(shared), exact=ex, cls=len(cls), cls_ok=ok_cls, others=len(oth), false_specific=false_spec, exact_all=S["exact"], secs=round(time.time() - t0, 1), comps=S["comps"][:5]))
    print(res[-1], flush=True)
out = dict(lam=LAM, mu=MU, shuffled=bool(SHUF), draws=res, shared_words=shared)
json.dump(out, open(ROOT + ("/data/_scratch/" if _os.environ.get("TUNE") else "/data/") + f"z12_check_lb{'_null' if SHUF else ''}{_os.environ.get('TAG','')}.json", "w"), indent=1)
