"""Can kinds spread along a list? If the entries of one list are the same kind of word (all persons, all places),
a word used once can take the kind of the known words beside it. Linear B test with gold kinds: for documents with
2+ gold-labelled entry words (followed by a quantity), the share of entry pairs of the same kind, against kinds
shuffled among all labelled entries (10,000). Then Linear A with the outside labels. Writes data/list_homogeneity.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, random, itertools, sys
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
def entries(corpus, keep, gold):
    D = []
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]
        E = []
        for i, t in enumerate(T[:-1]):
            if t.kind.value != "word": continue
            a = T[i + 1]; b = T[i + 2] if i + 2 < len(T) else None
            if a.kind.value == "numeral" or (a.kind.value == "logogram" and b is not None and b.kind.value == "numeral"):
                if t.text in gold: E.append(gold[t.text])
        if len(E) >= 2: D.append(E)
    return D
def test(D, n=10000, seed=1):
    pairs = [(a, b) for E in D for a, b in itertools.combinations(E, 2)]
    obs = float(np.mean([a == b for a, b in pairs])); flat = [k for E in D for k in E]; rng = random.Random(seed); nl = np.empty(n)
    for i in range(n):
        rng.shuffle(flat); it = iter(flat); S = [[next(it) for _ in E] for E in D]
        nl[i] = np.mean([a == b for E in S for a, b in itertools.combinations(E, 2)])
    return dict(documents=len(D), pairs=len(pairs), same_kind=round(obs, 3), shuffled=round(float(nl.mean()), 3), p=float(((nl >= obs).sum() + 1) / (n + 1)))
LAB = json.load(open(ROOT + "/data/roles3.json"))["labelled"]
out = {"Linear B (Knossos + Pylos), gold kinds": test(entries("damos", lambda i: i[:2] in ("KN", "PY"), GOLD)),
       "Linear A, outside labels": test(entries("lineara", lambda i: True, LAB))}
for k, v in out.items(): print(k, v)
json.dump(out, open(ROOT + "/data/list_homogeneity.json", "w"), indent=1)
# ---- propagation: a word takes the commonest kind of the labelled entry words on its documents
def propagate(corpus, keep, known):
    near = collections.defaultdict(collections.Counter)
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]
        E = []
        for i, t in enumerate(T[:-1]):
            if t.kind.value != "word" or "-" not in t.text: continue
            a = T[i + 1]; b = T[i + 2] if i + 2 < len(T) else None
            if a.kind.value == "numeral" or (a.kind.value == "logogram" and b is not None and b.kind.value == "numeral"): E.append(t.text)
        for w in E:
            for v in E:
                if v != w and v in known: near[w][known[v]] += 1
    return near
# blind Linear B: leave each gold entry word out
GM = {w: k for w, k in GOLD.items() if k != "transaction"}
near = propagate("damos", lambda i: i[:2] in ("KN", "PY"), GM)
S = [w for w in GM if near.get(w)]
acc = np.mean([near[w].most_common(1)[0][0] == GM[w] for w in S]); base = collections.Counter(GM[w] for w in S).most_common(1)[0][1] / len(S)
out["propagation, Linear B (leave-one-out)"] = dict(words=len(S), accuracy=round(float(acc), 3), majority_kind=round(base, 3)); print(out["propagation, Linear B (leave-one-out)"])
LABM = {w: k for w, k in LAB.items() if k != "transaction"}   # totals and debts close or head lists; they are not list members
nearA = propagate("lineara", lambda i: True, LABM)
SA = [w for w in LABM if nearA.get(w)]
accA = np.mean([nearA[w].most_common(1)[0][0] == LABM[w] for w in SA]) if SA else None
out["propagation, Linear A (leave-one-out)"] = dict(words=len(SA), accuracy=round(float(accA), 3) if SA else None); print(out["propagation, Linear A (leave-one-out)"])
# spread to every Linear A entry word with a labelled neighbour
cand = {w: c.most_common(1)[0][0] for w, c in nearA.items() if w not in LAB and w not in ("KU-RO", "PO-TO-KU-RO", "KI-RO")}
out["Linear A words given a kind by their list"] = dict(count=len(cand), kinds=dict(collections.Counter(cand.values())), words=cand)
print(len(cand), collections.Counter(cand.values()))
json.dump(out, open(ROOT + "/data/list_homogeneity.json", "w"), indent=1, ensure_ascii=False)
