"""Gates G5 and G4 for the list factor on Linear A itself. The evidence store gives a word the commonest kind of the
labelled words in its account lists (hit rates from Linear B, co/list_calibration). Here, on Linear A's own anchors
(co/anchors.py; transaction anchors left out as in co/list_calibration), leave-one-out: each anchor that shares a list with 1+ other anchors is predicted by the majority kind
of those neighbours. Compared with the commonest anchor kind (G5) and with the same rule on lists whose words were
moved to random list slots across Linear A (G4, 1,000 scrambles). Writes data/list_vote_g5.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, sys, random, collections
sys.path.insert(0, ROOT + "/analysis/co"); sys.path.insert(0, ROOT + "/analysis")
from voi import lists
from anchors import anchors
D = lists("lineara", lambda i: True)
A = {w: k for w, (k, s) in anchors().items() if k != "transaction"}   # as in the store: transaction words neither vote nor are voted on (they are found by position)
def score(Ls):
    nb = collections.defaultdict(collections.Counter)
    for _, ws, _, _ in Ls:
        S = set(ws)
        for w in S:
            for v in S - {w}:
                if v in A: nb[w][A[v]] += 1
    rows = [(w, A[w], nb[w].most_common(1)[0][0], sum(nb[w].values())) for w in A if nb[w]]
    return rows
rows = score(D); acc = sum(a == b for _, a, b, _ in rows) / len(rows)
maj_k, maj_n = collections.Counter(A[w] for w, *_ in rows).most_common(1)[0]; maj = maj_n / len(rows)
two = [r for r in rows if r[3] >= 2]; acc2 = sum(a == b for _, a, b, _ in two) / max(len(two), 1)
slots = [w for _, ws, _, _ in D for w in ws]; rng = random.Random(1); null = []
for _ in range(1000):
    s = slots[:]; rng.shuffle(s); i = 0; SD = []
    for d, ws, u, f in D: SD.append((d, s[i:i + len(ws)], u, f)); i += len(ws)
    R = score(SD); null.append(sum(a == b for _, a, b, _ in R) / max(len(R), 1))
out = dict(anchors_with_labelled_neighbours=len(rows), accuracy=round(acc, 3), majority_kind=maj_k, majority_baseline=round(maj, 3),
           with_2plus_votes=dict(n=len(two), accuracy=round(acc2, 3)), scrambled_mean=round(sum(null) / len(null), 3), p=round(sum(x >= acc for x in null) / len(null), 4),
           errors=[r for r in rows if r[1] != r[2]][:20])
json.dump(out, open(ROOT + "/data/list_vote_g5.json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in out.items() if k != "errors"}); print(out["errors"])
