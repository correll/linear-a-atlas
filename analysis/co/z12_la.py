"""P30 Z12 on Linear A, weights frozen from the Linear B check (LAM 0.1, MU 0.3; rule: mean of exact + classes right -
wrong specific words over 3 draws, chosen 13:10Z). Reference = Knossos + Pylos.
MODE=check: every recurring Linear A word is unknown; score the known ones: exact for KU-RO = to-so, PA-I-TO = pa-i-to,
and KI-RO = o-pe-ro (the KI-RO 'deficit' reading is from the literature, so that one is reported separately); class for
known persons (PERSON) and known places (PLACE or a Linear B place word). SHUF=1: the words' uses are shuffled among them.
MODE=solve: known words filled in, the targets solved, with leap-of-faith margins.
Writes data/z12_la_<mode>.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, random, collections, time
sys.path.insert(0, ROOT + "/analysis/co"); sys.path.insert(0, ROOT + "/analysis")
from crossword_data import load; from crossword import model, solve; from lb_gold import GOLD
U = load(); M = model(U["Knossos"] + U["Pylos"])
LAM = float(_os.environ.get("LAM", 0.1)); MU = float(_os.environ.get("MU", 0.3)); MODE = _os.environ.get("MODE", "check")
docs = collections.defaultdict(set); uses = collections.defaultdict(list)
for w, d, f in U["Linear A"]: docs[w].add(d); uses[w].append((d, f))
rec = sorted(w for w in docs if len(docs[w]) >= 2)
LEX = {e["word"]: e for e in json.load(open(ROOT + "/data/lexicon.json"))}
known = {w: LEX[w]["kind"] for w in rec if LEX.get(w, {}).get("colour") in ("green", "lightgreen") and LEX[w].get("kind")}
EXACT = {"KU-RO": "to-so", "PA-I-TO": "pa-i-to"}; LIT = {"KI-RO": "o-pe-ro"}
LBPLACE = {m for m in M["spec"] if GOLD.get(m) == "place"}
def kl(w):
    if w in EXACT: return EXACT[w]
    k = known[w]; return "PERSON" if k == "person" else "PLACE" if k == "place" else "UNKNOWN"
rng = random.Random(int(_os.environ.get("SEED", 1))); out = dict(lam=LAM, mu=MU, mode=MODE, labels=M["labels"])
if MODE == "check":
    TU = {w: uses[w] for w in rec}
    if _os.environ.get("SHUF"):
        perm = rec[:]; rng.shuffle(perm); TU = {w: uses[p] for w, p in zip(rec, perm)}
    S = solve(TU, {}, M, lam=LAM, mu=MU, margins=False, prune=8, time_cap=float(_os.environ.get("TCAP", 60)))
    A = S["assign"]
    out["exact"] = {w: A[w]["label"] for w in EXACT}; out["literature"] = {w: A[w]["label"] for w in LIT}
    P = [w for w in known if known[w] == "person"]; PL = [w for w in known if known[w] == "place" and w not in EXACT]
    out["persons"] = dict(n=len(P), right=sum(A[w]["label"] == "PERSON" for w in P))
    out["places"] = dict(n=len(PL), right=sum(A[w]["label"] == "PLACE" or A[w]["label"] in LBPLACE for w in PL))
    out["other_known"] = {w: (known[w], A[w]["label"]) for w in known if known[w] not in ("person", "place")}
    out["exact_search"] = S["exact"]; out["comps"] = S["comps"][:4]
else:
    TG = [w for w in json.load(open(ROOT + "/data/recurring_unknown_targets.json")) if w in docs]
    fixed = {w: (kl(w), list(docs[w])) for w in known}
    S = solve({w: uses[w] for w in TG}, fixed, M, lam=LAM, mu=MU, margins=True, prune=8, time_cap=float(_os.environ.get("TCAP", 20)))
    out["assign"] = S["assign"]; out["exact_search"] = S["exact"]; out["comps"] = S["comps"]
    out["counts"] = dict(collections.Counter(v["label"] for v in S["assign"].values()))
tag = ("_null" + _os.environ.get("SEED", "1")) if _os.environ.get("SHUF") else ""
json.dump(out, open(ROOT + f"/data/{'_scratch/' if _os.environ.get('TUNE') else ''}z12_la_{MODE}{tag}.json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in out.items() if k not in ("labels", "assign")})
