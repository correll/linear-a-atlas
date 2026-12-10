"""Z100 (pre-registered 19:3xZ): does the ending -JA mark the heading slot? Writes data/z100_ja_slot.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, random, collections, re
sys.path.insert(0, ROOT + "/analysis/co"); from sentences import tablets
D, rec = tablets(1)
KNOWN = {"PA-SE-JA", "SE-TO-I-JA"}
use = collections.defaultdict(lambda: [0, 0])   # word -> [heading uses, entry uses], once per tablet and slot
for t in D:
    seen = set()
    for p in t["phrases"]:
        for w in p["heads"]: seen.add((w, 0))
        if p["entry"]: seen.add((p["entry"], 1))
    for w, k in seen:
        if "-" in w and not re.search(r"[\[\]?]", w) and w not in KNOWN: use[w][k] += 1
W = list(use); END = _os.environ.get("END", "JA"); ja = {w for w in W if w.split("-")[-1] == END}   # Z101: END= any final sign
def stat(J):
    h = lambda S: sum(use[w][0] for w in S) / max(1, sum(sum(use[w]) for w in S))
    return h(J) - h(set(W) - J)
obs = stat(ja); by = collections.defaultdict(list)
for w in W: by[len(w.split("-"))].append(w)
k = collections.Counter(len(w.split("-")) for w in ja); rng = random.Random(100); null = []
for _ in range(10000):
    J = set()
    for n, c in k.items(): J |= set(rng.sample(by[n], c))
    null.append(stat(J))
mu = sum(null) / len(null); p = (1 + sum(abs(x - mu) >= abs(obs - mu) for x in null)) / 10001
out = dict(words=len(W), ja_words=len(ja), ja_heading_uses=sum(use[w][0] for w in ja), ja_entry_uses=sum(use[w][1] for w in ja),
           other_heading_share=round(sum(use[w][0] for w in set(W) - ja) / sum(sum(use[w]) for w in set(W) - ja), 3),
           diff=round(obs, 3), null_mean=round(mu, 3), p_two_sided=round(p, 4), ja_list=sorted(ja))
json.dump(out, open(ROOT + ("/data/z100_ja_slot.json" if END == "JA" else f"/data/_scratch/z101_end_{END}.json"), "w"), indent=1, ensure_ascii=False); print(out)
