"""P30 Z13 (pre-registered 10 Dec 2026 13:14Z): the crossword tuned on Linear A's own known recurring words.
Split the 56 known recurring words at random in half (SPLIT seed); grid-search LAM x MU x UNKNOWN-prior shift x
name-prior shift on half A (the held-out words of half A solved with half B filled in... no: tune = solve half A with
half B fixed, score half A), then score the chosen setting on half B (solved with half A fixed). Truth: person ->
PERSON; place -> PLACE or a Linear B place word; KU-RO -> to-so exactly; any other known kind -> right if not given a
name class. NULL=1: the known kinds are shuffled among the known words before everything (same tuning inside).
Writes data/_scratch/z13_<split>[_null].json; z13_collect gathers them."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, random, collections, itertools, copy
sys.path.insert(0, ROOT + "/analysis/co"); sys.path.insert(0, ROOT + "/analysis")
from crossword_data import load; from crossword import model, solve; from lb_gold import GOLD
U = load(); M0 = model(U["Knossos"] + U["Pylos"])
docs = collections.defaultdict(set); uses = collections.defaultdict(list)
for w, d, f in U["Linear A"]: docs[w].add(d); uses[w].append((d, f))
rec = sorted(w for w in docs if len(docs[w]) >= 2)
LEX = {e["word"]: e for e in json.load(open(ROOT + "/data/lexicon.json"))}
known = {w: LEX[w]["kind"] for w in rec if LEX.get(w, {}).get("colour") in ("green", "lightgreen") and LEX[w].get("kind")}
SPLIT = int(_os.environ.get("SPLIT", 1)); rng = random.Random(SPLIT)
K = sorted(known)
if _os.environ.get("NULL"):
    kinds = [known[w] for w in K]; random.Random(1000 + SPLIT).shuffle(kinds); known = dict(zip(K, kinds))
LBPLACE = {m for m in M0["spec"] if GOLD.get(m) == "place"}
def truthlabel(w):
    if w == "KU-RO" and known[w] == "transaction": return "to-so"
    return {"person": "PERSON", "place": "PLACE"}.get(known[w], "UNKNOWN")
def right(w, lab):
    k = known[w]
    if w == "KU-RO" and k == "transaction": return lab == "to-so"
    if k == "person": return lab == "PERSON"
    if k == "place": return lab == "PLACE" or lab in LBPLACE
    return lab not in ("PERSON", "PLACE") and lab not in LBPLACE
def run(M, lam, mu, test, fixw):
    fixed = {w: (truthlabel(w), list(docs[w])) for w in fixw}
    S = solve({w: uses[w] for w in test}, fixed, M, lam=lam, mu=mu, margins=False, prune=8, time_cap=8)
    return sum(right(w, S["assign"][w]["label"]) for w in test) / len(test), S
sh = K[:]; rng.shuffle(sh); A, B = sh[:len(sh) // 2], sh[len(sh) // 2:]
grid = list(itertools.product((0.1, 0.3, 1.0), (0.0, 0.3, 1.0), (0.0, -3.0), (0.0, 2.0)))
best = (-1, None)
for lam, mu, ku, kc in grid:
    M = copy.copy(M0); M["prior"] = dict(M0["prior"]); M["prior"]["UNKNOWN"] += ku; M["prior"]["PERSON"] += kc; M["prior"]["PLACE"] += kc
    acc, _ = run(M, lam, mu, A, B)
    if acc > best[0]: best = (acc, (lam, mu, ku, kc))
lam, mu, ku, kc = best[1]; M = copy.copy(M0); M["prior"] = dict(M0["prior"]); M["prior"]["UNKNOWN"] += ku; M["prior"]["PERSON"] += kc; M["prior"]["PLACE"] += kc
acc, S = run(M, lam, mu, B, A)
base = max(collections.Counter(right(w, l) for w in B for l in []).values(), default=0)
out = dict(split=SPLIT, null=bool(_os.environ.get("NULL")), tune_acc=round(best[0], 3), setting=best[1], test_acc=round(acc, 3), n_test=len(B),
           kuro_held_out="KU-RO" in B, kuro_label=S["assign"].get("KU-RO", {}).get("label"),
           commonest_test=round(max(collections.Counter(known[w] for w in B).values()) / len(B), 3),
           test_labels={w: (known[w], S["assign"][w]["label"]) for w in B})
json.dump(out, open(ROOT + f"/data/_scratch/z13_{SPLIT}{'_null' if out['null'] else ''}.json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in out.items() if k != "test_labels"})
