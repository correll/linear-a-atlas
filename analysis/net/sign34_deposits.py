"""Pierini (2025) proposes that Linear B sign *34 is a Linear A leftover whose use at Knossos shrinks over time: it is
meagre outside the early Room of the Chariot Tablets (RCT) and the North Entrance Passage (NEP). Test on the DAMOS
Knossos tablets with known findspot: share of the tablets carrying a sign that come from RCT or NEP, for *34 and for
every other syllabic sign seen on a similar number of tablets (the Linear B control: is *34 more concentrated in the
early deposits than signs of its own frequency?). Exact binomial against the RCT+NEP share of all tablets, and the rank
of *34 among same-frequency signs. Writes data/sign34_deposits.json."""
import os, json, re, collections, math
import aegean
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
D = [d for d in aegean.load("damos") if d.id.startswith("KN") and d.meta.findspot]
early = lambda d: d.meta.findspot.startswith("KN, C") or "NEP" in d.meta.findspot
def signs(d):
    out = set()
    for t in d.tokens:
        if t.kind.value != "word": continue
        for x in t.text.split("-"):
            x = x.strip("[]?⸤⸥⌞⌟̣ ")
            if x: out.add(x)
    return out
S = collections.defaultdict(list)
for d in D:
    for x in signs(d): S[x].append(early(d))
p0 = sum(map(early, D)) / len(D)
def binom_upper(k, n, p): return sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))
k34 = sum(S["*34"]); n34 = len(S["*34"])
peers = {x: (sum(v), len(v)) for x, v in S.items() if x != "*34" and n34 / 2 <= len(v) <= n34 * 2 and re.fullmatch(r"[a-z]+\d?|\*\d+", x)}
share = lambda kv: kv[0] / kv[1]
rank = sum(share(v) >= k34 / n34 for v in peers.values())
res = dict(tablets_with_findspot=len(D), early_share_all=round(p0, 3), sign34=dict(tablets=n34, early=k34, share=round(k34 / n34, 3), p_binomial_upper=round(binom_upper(k34, n34, p0), 4)),
           peers=dict(n=len(peers), at_or_above_sign34=rank, shares=sorted(round(share(v), 2) for v in peers.values()), list={x: v for x, v in sorted(peers.items())}))
print(json.dumps({k: v for k, v in res.items() if k != "peers"}), "peers", len(peers), "at/above", rank)
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/sign34_deposits.json", "w"), indent=1)
