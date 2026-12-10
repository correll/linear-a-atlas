"""Z95 (pre-registered 19:1xZ): CYP signs whose nearest preceding word belongs to the KU-PA family, vs random 5-word
sets matched on each word's token count (10,000). Writes data/z95_cyp_adjacency.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, collections, aegean
FAM = ["KU-PA", "KU-PA-JA", "KU-PA-ZU", "KA-KU-PA", "*304+PA-KU-PA"]
prev = []; cnt = collections.Counter()
for d in aegean.load("lineara"):
    last = None
    for t in d.tokens:
        if "CYP" in t.text and (t.kind.value == "logogram" or t.text.startswith("*304+PA-CYP")): prev.append((d.id, last))
        if t.kind.value == "word": cnt[t.text] += 1; last = t.text   # fix: look back before updating (a CYP ligature tokenised as a word was its own predecessor)
fs = set(FAM); obs = sum(1 for _, w in prev if w in fs)
by = collections.defaultdict(list)
for w, c in cnt.items(): by[min(c, 8)].append(w)
rng = random.Random(95); null = []
for _ in range(10000):
    S = {rng.choice(by[min(cnt[w], 8)]) for w in FAM}; null.append(sum(1 for _, w in prev if w in S))
p = (1 + sum(x >= obs for x in null)) / 10001
out = dict(cyp_signs=len(prev), preceded_by_family=obs, hits=[(i, w) for i, w in prev if w in fs], family_tokens={w: cnt[w] for w in FAM},
           null_mean=sum(null) / len(null), null_p99=sorted(null)[9900], p=round(p, 4))
json.dump(out, open(ROOT + "/data/z95_cyp_adjacency_fixed.json", "w"), indent=1, ensure_ascii=False); print(out)
